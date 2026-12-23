"""Score a trained checkpoint against the launch targets in PLAN.md §6.3.

Reports, for the chosen split (default: test):
  * COCO mAP@0.5:0.95 and mAP@0.5, overall and per class
  * precision / recall at IoU 0.5 and a confidence threshold, per class
  * the same precision / recall broken down by image field (source, country, ...)
    so we can see where the model fails. Once Ghana images are tagged with
    paved/unpaved, day/night and wet/dry, pass those fields to --group-by.
  * a pothole precision/recall table across thresholds, to pick the
    confidence threshold the ML worker should use

Writes eval_<split>.json and eval_<split>.md next to the checkpoint.

Usage:
    python ml/training/evaluate.py --checkpoint RUN/checkpoint_best_total.pth \
        --dataset /content/datasets/roadhazard_v1
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

TARGETS = {"pothole_recall": 0.85, "pothole_precision": 0.80}


def iou_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """IoU between boxes a (N,4) and b (M,4), both xyxy."""
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)))
    x1 = np.maximum(a[:, None, 0], b[None, :, 0])
    y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2])
    y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    area_a = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])
    area_b = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return inter / (area_a[:, None] + area_b[None, :] - inter + 1e-9)


def match_counts(gt: np.ndarray, pred: np.ndarray, iou_thr: float = 0.5) -> tuple[int, int, int]:
    """Greedy matching (highest score first). gt (N,4); pred (M,4) sorted by score. Returns tp, fp, fn."""
    if len(pred) == 0:
        return 0, 0, len(gt)
    if len(gt) == 0:
        return 0, len(pred), 0
    ious = iou_matrix(pred, gt)
    used = np.zeros(len(gt), bool)
    tp = 0
    for i in range(len(pred)):
        j = int(np.argmax(np.where(used, -1, ious[i])))
        if not used[j] and ious[i, j] >= iou_thr:
            used[j] = True
            tp += 1
    return tp, len(pred) - tp, len(gt) - tp


def pr(tp: int, fp: int, fn: int) -> dict:
    return {"precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None, "tp": tp, "fp": fp, "fn": fn}


def run_predictions(checkpoint: str, images: list[Path], batch: int) -> list[dict]:
    from rfdetr import from_checkpoint

    model = from_checkpoint(checkpoint, trust_checkpoint=True)
    out = []
    for start in range(0, len(images), batch):
        chunk = [str(p) for p in images[start:start + batch]]
        dets = model.predict(chunk, threshold=0.01)     # keep low scores: mAP needs the full curve
        if not isinstance(dets, list):
            dets = [dets]
        for d in dets:
            order = np.argsort(-d.confidence) if len(d) else np.array([], int)
            out.append({"xyxy": d.xyxy[order], "cls": d.class_id[order].astype(int), "conf": d.confidence[order]})
        print(f"\r[eval] {min(start + batch, len(images))}/{len(images)} images", end="")
    print()
    return out


def coco_map(gt_json: Path, coco: dict, preds: list[dict]) -> dict:
    from pycocotools.coco import COCO
    from pycocotools.cocoeval import COCOeval

    results = []
    for img, p in zip(coco["images"], preds):
        for (x1, y1, x2, y2), c, s in zip(p["xyxy"], p["cls"], p["conf"]):
            results.append({"image_id": img["id"], "category_id": int(c),
                            "bbox": [float(x1), float(y1), float(x2 - x1), float(y2 - y1)], "score": float(s)})
    with contextlib.redirect_stdout(io.StringIO()):
        gt = COCO(str(gt_json))
        if not results:
            return {"map_50_95": 0.0, "map_50": 0.0, "per_class": {}}
        dt = gt.loadRes(results)
        ev = COCOeval(gt, dt, "bbox")
        ev.evaluate(); ev.accumulate(); ev.summarize()
    per_class = {}
    for k, cat in enumerate(ev.params.catIds):
        prec = ev.eval["precision"][:, :, k, 0, -1]        # [iou, recall, class, area=all, maxDets=100]
        valid = prec[prec > -1]
        p50 = prec[0][prec[0] > -1]
        per_class[cat] = {"map_50_95": float(valid.mean()) if valid.size else None,
                          "map_50": float(p50.mean()) if p50.size else None}
    return {"map_50_95": float(ev.stats[0]), "map_50": float(ev.stats[1]), "per_class": per_class}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--split", default="test", choices=["train", "valid", "test"])
    ap.add_argument("--threshold", type=float, default=0.5, help="confidence threshold for precision/recall")
    ap.add_argument("--group-by", nargs="*", default=["source", "country"], help="image fields to break results down by")
    ap.add_argument("--batch", type=int, default=8)
    args = ap.parse_args()

    split_dir = Path(args.dataset) / args.split
    gt_json = split_dir / "_annotations.coco.json"
    coco = json.loads(gt_json.read_text(encoding="utf-8"))
    classes = {c["id"]: c["name"] for c in coco["categories"]}
    gt_by_img = defaultdict(list)
    for a in coco["annotations"]:
        x, y, w, h = a["bbox"]
        gt_by_img[a["image_id"]].append((a["category_id"], [x, y, x + w, y + h]))

    preds = run_predictions(args.checkpoint, [split_dir / im["file_name"] for im in coco["images"]], args.batch)

    def counts_at(thr: float, image_filter=lambda im: True) -> dict[int, list[int]]:
        totals = {c: [0, 0, 0] for c in classes}
        for im, p in zip(coco["images"], preds):
            if not image_filter(im):
                continue
            keep = p["conf"] >= thr
            for c in classes:
                g = np.array([b for k, b in gt_by_img[im["id"]] if k == c]).reshape(-1, 4)
                d = p["xyxy"][keep & (p["cls"] == c)].reshape(-1, 4)
                tp, fp, fn = match_counts(g, d)
                totals[c][0] += tp; totals[c][1] += fp; totals[c][2] += fn
        return totals

    report = {"checkpoint": args.checkpoint, "split": args.split, "images": len(coco["images"]),
              "threshold": args.threshold, "coco": coco_map(gt_json, coco, preds)}
    report["coco"]["per_class"] = {classes[k]: v for k, v in report["coco"]["per_class"].items()}
    report["per_class"] = {classes[c]: pr(*v) for c, v in counts_at(args.threshold).items()}

    report["breakdown"] = {}
    for field in args.group_by:
        values = sorted({im.get(field) for im in coco["images"] if im.get(field) is not None})
        for v in values:
            totals = counts_at(args.threshold, lambda im, f=field, v=v: im.get(f) == v)
            report["breakdown"][f"{field}={v}"] = {classes[c]: pr(*t) for c, t in totals.items()}

    pothole = next(c for c, n in classes.items() if n == "pothole")
    report["pothole_threshold_sweep"] = {f"{t:.2f}": pr(*counts_at(t)[pothole]) for t in np.round(np.arange(0.1, 0.95, 0.05), 2)}

    ph = report["per_class"]["pothole"]
    report["targets"] = {
        "pothole_recall": {"target": TARGETS["pothole_recall"], "actual": ph["recall"],
                           "met": (ph["recall"] or 0) >= TARGETS["pothole_recall"]},
        "pothole_precision": {"target": TARGETS["pothole_precision"], "actual": ph["precision"],
                              "met": (ph["precision"] or 0) >= TARGETS["pothole_precision"]},
    }

    out = Path(args.checkpoint).parent
    (out / f"eval_{args.split}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (out / f"eval_{args.split}.md").write_text(to_markdown(report), encoding="utf-8")
    print(to_markdown(report))


def fmt(v):
    return "—" if v is None else f"{v:.3f}"


def to_markdown(r: dict) -> str:
    lines = [f"# Evaluation: {r['split']} split ({r['images']} images, conf ≥ {r['threshold']})", "",
             f"mAP@0.5:0.95 **{fmt(r['coco']['map_50_95'])}** · mAP@0.5 **{fmt(r['coco']['map_50'])}**", "",
             "## Launch targets (PLAN.md §6.3)", "", "| Metric | Target | Actual | Met |", "|---|---|---|---|"]
    for k, t in r["targets"].items():
        lines.append(f"| {k} | {t['target']} | {fmt(t['actual'])} | {'yes' if t['met'] else 'no'} |")
    lines += ["", "> These numbers are on public data. The figure we report is the Ghana-only test set.", "",
              "## Per class", "", "| Class | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 |", "|---|---|---|---|---|"]
    for name, v in r["per_class"].items():
        m = r["coco"]["per_class"].get(name, {})
        lines.append(f"| {name} | {fmt(v['precision'])} | {fmt(v['recall'])} | {fmt(m.get('map_50'))} | {fmt(m.get('map_50_95'))} |")
    lines += ["", "## Pothole precision / recall by group", "", "| Group | Precision | Recall | Potholes |", "|---|---|---|---|"]
    for g, v in r["breakdown"].items():
        p = v["pothole"]
        lines.append(f"| {g} | {fmt(p['precision'])} | {fmt(p['recall'])} | {p['tp'] + p['fn']} |")
    lines += ["", "## Pothole threshold sweep", "", "| Threshold | Precision | Recall |", "|---|---|---|"]
    for t, v in r["pothole_threshold_sweep"].items():
        lines.append(f"| {t} | {fmt(v['precision'])} | {fmt(v['recall'])} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
