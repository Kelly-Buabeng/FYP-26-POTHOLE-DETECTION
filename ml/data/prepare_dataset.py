"""Build one training dataset (COCO format, RF-DETR layout) from several sources.

What it does, in order:
  1. Reads every source listed with --source, using the label map in
     ml/configs/classes.yaml to turn each source's labels into our 5 classes.
  2. Groups images that must never be split apart (frames from the same drive,
     Roboflow augmented copies of one photo) so nothing leaks between splits.
  3. Drops duplicate images across sources (same perceptual hash).
  4. Splits by group into train / valid / test, separately for each source,
     so every source is represented in every split.
  5. Resizes large images (longest side <= --max-side) and writes:
        OUT/train|valid|test/<images> + _annotations.coco.json
        OUT/manifest.json   (counts, settings and a content hash for the model card)

Usage (Colab):
    python ml/data/prepare_dataset.py \
        --source rdd2022=/content/raw/RDD2022 \
        --source roboflow_potholes_v1=/content/raw/roboflow_v1 \
        --out /content/datasets/roadhazard_v1
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from PIL import Image, ImageOps

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}
SPLITS = ("train", "valid", "test")


@dataclass
class Sample:
    source: str
    image_path: Path
    group: str                      # samples sharing a group always land in the same split
    boxes: list[tuple[str, float, float, float, float]] = field(default_factory=list)
    # boxes: (class_name, x_min, y_min, x_max, y_max) in original pixel coordinates
    extra: dict = field(default_factory=dict)


# --------------------------------------------------------------------------- readers

def _map_label(label: str, label_map: dict[str, str]) -> str | None:
    lowered = {k.lower(): v for k, v in label_map.items()}
    return lowered.get(label.strip().lower())


def read_voc_rdd2022(source: str, root: Path, cfg: dict, group_size: int) -> list[Sample]:
    """RDD2022 layout: <root>/<Country>/train/{images,annotations/xmls}.

    Only the train folders carry labels (the test folders were the hidden
    competition set), so we split them ourselves.
    """
    samples: list[Sample] = []
    dropped = Counter()
    for country in cfg["countries"]:
        country_dirs = [p for p in root.rglob(country) if p.is_dir() and (p / "train").exists()]
        if not country_dirs:
            print(f"[warn] {source}: no folder for country '{country}' under {root}", file=sys.stderr)
            continue
        cdir = country_dirs[0] / "train"
        xml_dir = cdir / "annotations" / "xmls"
        img_dir = cdir / "images"
        for img in sorted(img_dir.iterdir()):
            if img.suffix.lower() not in IMAGE_EXTS:
                continue
            # Images are numbered in capture order (e.g. Japan_004512.jpg); consecutive
            # numbers are usually frames of the same road, so we group them in blocks.
            m = re.search(r"(\d+)$", img.stem)
            block = int(m.group(1)) // group_size if m else img.stem
            s = Sample(source, img, group=f"{source}/{country}/{block}", extra={"country": country})
            xml_path = xml_dir / f"{img.stem}.xml"
            if xml_path.exists():
                tree = ET.parse(xml_path)
                for obj in tree.findall("object"):
                    name = obj.findtext("name", "")
                    cls = _map_label(name, cfg["label_map"])
                    if cls is None:
                        dropped[name] += 1
                        continue
                    bb = obj.find("bndbox")
                    x1, y1, x2, y2 = (float(bb.findtext(t)) for t in ("xmin", "ymin", "xmax", "ymax"))
                    s.boxes.append((cls, x1, y1, x2, y2))
            samples.append(s)
    if dropped:
        print(f"[info] {source}: dropped unmapped labels {dict(dropped)}")
    return samples


def read_yolo(source: str, root: Path, cfg: dict, group_size: int) -> list[Sample]:
    """Roboflow YOLO export: <root>/data.yaml + <split>/images + <split>/labels.

    The source's own splits are ignored: we re-split everything by group.
    """
    data_yaml = next(iter(root.rglob("data.yaml")), None)
    if data_yaml is not None:
        names = yaml.safe_load(data_yaml.read_text(encoding="utf-8"))["names"]
    elif "names" in cfg:
        names = cfg["names"]
    else:
        raise FileNotFoundError(f"{source}: no data.yaml under {root} and no 'names' in classes.yaml")
    if isinstance(names, dict):
        names = [names[k] for k in sorted(names)]
    samples: list[Sample] = []
    for img in sorted(root.rglob("*")):
        if img.suffix.lower() not in IMAGE_EXTS or img.parent.name != "images":
            continue
        # Roboflow names augmented copies "<original>.rf.<hash>.jpg": keep the copies together.
        group = img.name.split(".rf.")[0]
        s = Sample(source, img, group=f"{source}/{group}")
        label_file = img.parent.parent / "labels" / f"{img.stem}.txt"
        if label_file.exists():
            with Image.open(img) as im:
                w, h = ImageOps.exif_transpose(im).size
            for line in label_file.read_text(encoding="utf-8").splitlines():
                parts = line.split()
                if len(parts) != 5:     # skip polygon/segmentation rows
                    continue
                cls = _map_label(names[int(parts[0])], cfg["label_map"])
                if cls is None:
                    continue
                cx, cy, bw, bh = (float(v) for v in parts[1:])
                s.boxes.append((cls, (cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h))
        samples.append(s)
    return samples


READERS = {"voc": read_voc_rdd2022, "yolo": read_yolo}


# --------------------------------------------------------------------------- per-image work

def _phash(path: str) -> str:
    import imagehash
    with Image.open(path) as im:
        return str(imagehash.phash(ImageOps.exif_transpose(im).convert("RGB")))


def _write_image(args: tuple[str, str, int]) -> tuple[float, int, int, str]:
    """Resize + save one image. Returns (scale, width, height, sha1 of written bytes)."""
    src, dst, max_side = args
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        scale = min(1.0, max_side / max(im.size))
        if scale < 1.0:
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        im.save(dst, "JPEG", quality=92)
        w, h = im.size
    return scale, w, h, hashlib.sha1(Path(dst).read_bytes()).hexdigest()


# --------------------------------------------------------------------------- main steps

def dedupe(samples: list[Sample], workers: int) -> list[Sample]:
    with ProcessPoolExecutor(workers) as pool:
        hashes = list(pool.map(_phash, [str(s.image_path) for s in samples], chunksize=64))
    seen: set[str] = set()
    kept = []
    for s, h in zip(samples, hashes):
        if h in seen:
            continue
        seen.add(h)
        kept.append(s)
    print(f"[info] dedupe: {len(samples) - len(kept)} duplicate images removed")
    return kept


def split_by_group(samples: list[Sample], val_frac: float, test_frac: float, seed: int) -> dict[str, list[Sample]]:
    out: dict[str, list[Sample]] = {k: [] for k in SPLITS}
    by_source: dict[str, dict[str, list[Sample]]] = defaultdict(lambda: defaultdict(list))
    for s in samples:
        by_source[s.source][s.group].append(s)
    rng = random.Random(seed)
    for source, groups in sorted(by_source.items()):
        keys = sorted(groups)
        rng.shuffle(keys)
        total = sum(len(groups[k]) for k in keys)
        done = 0
        for k in keys:
            frac = done / total
            split = "test" if frac < test_frac else "valid" if frac < test_frac + val_frac else "train"
            out[split].extend(groups[k])
            done += len(groups[k])
    return out


def write_coco(split: str, samples: list[Sample], out_dir: Path, classes: list[str], max_side: int, workers: int):
    split_dir = out_dir / split
    split_dir.mkdir(parents=True, exist_ok=True)
    jobs, names = [], []
    for s in samples:
        name = f"{s.source}__{s.image_path.stem}.jpg"
        names.append(name)
        jobs.append((str(s.image_path), str(split_dir / name), max_side))
    with ProcessPoolExecutor(workers) as pool:
        results = list(pool.map(_write_image, jobs, chunksize=32))

    cat_id = {c: i for i, c in enumerate(classes)}
    coco = {
        "info": {"description": f"RoadHazard {split}"},
        "categories": [{"id": i, "name": c, "supercategory": "none"} for c, i in cat_id.items()],
        "images": [],
        "annotations": [],
    }
    ann_id = 1                      # COCO ids start at 1: pycocotools treats id 0 as "unmatched"
    image_hashes = []
    class_counts = Counter()
    for img_id, (s, name, (scale, w, h, sha)) in enumerate(zip(samples, names, results), start=1):
        coco["images"].append({"id": img_id, "file_name": name, "width": w, "height": h,
                               "source": s.source, "group": s.group, **s.extra})
        image_hashes.append(f"{name}:{sha}")
        for cls, x1, y1, x2, y2 in s.boxes:
            x1, y1 = max(0.0, x1 * scale), max(0.0, y1 * scale)
            x2, y2 = min(float(w), x2 * scale), min(float(h), y2 * scale)
            bw, bh = x2 - x1, y2 - y1
            if bw < 2 or bh < 2:        # degenerate after clipping/resizing
                continue
            coco["annotations"].append({"id": ann_id, "image_id": img_id, "category_id": cat_id[cls],
                                        "bbox": [round(x1, 2), round(y1, 2), round(bw, 2), round(bh, 2)],
                                        "area": round(bw * bh, 2), "iscrowd": 0})
            class_counts[cls] += 1
            ann_id += 1
    (split_dir / "_annotations.coco.json").write_text(json.dumps(coco), encoding="utf-8")
    return {
        "images": len(samples),
        "images_without_boxes": sum(1 for s in samples if not s.boxes),
        "boxes_per_class": dict(class_counts),
        "images_per_source": dict(Counter(s.source for s in samples)),
    }, image_hashes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(Path(__file__).resolve().parents[1] / "configs" / "classes.yaml"))
    ap.add_argument("--source", action="append", required=True, metavar="NAME=PATH",
                    help="a source from classes.yaml and the folder it was extracted to (repeatable)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--val-frac", type=float, default=0.10)
    ap.add_argument("--test-frac", type=float, default=0.10)
    ap.add_argument("--group-size", type=int, default=50, help="consecutive RDD frames kept together")
    ap.add_argument("--max-side", type=int, default=1280, help="longest image side after resizing")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    classes = cfg["classes"]
    out_dir = Path(args.out)
    if out_dir.exists() and any(out_dir.iterdir()):
        sys.exit(f"{out_dir} is not empty; choose a new --out so old and new versions never mix")

    samples: list[Sample] = []
    for spec in args.source:
        name, _, path = spec.partition("=")
        if name not in cfg["sources"]:
            sys.exit(f"unknown source '{name}'; add it to {args.config} first")
        scfg = cfg["sources"][name]
        found = READERS[scfg["format"]](name, Path(path), scfg, args.group_size)
        print(f"[info] {name}: {len(found)} images, {sum(len(s.boxes) for s in found)} boxes")
        samples.extend(found)

    samples = dedupe(samples, args.workers)
    splits = split_by_group(samples, args.val_frac, args.test_frac, args.seed)

    manifest = {"classes": classes, "settings": vars(args), "splits": {}}
    all_hashes = []
    for split in SPLITS:
        stats, hashes = write_coco(split, splits[split], out_dir, classes, args.max_side, args.workers)
        manifest["splits"][split] = stats
        all_hashes += [f"{split}/{h}" for h in hashes]
        all_hashes.append(hashlib.sha1((out_dir / split / "_annotations.coco.json").read_bytes()).hexdigest())
        print(f"[info] {split}: {stats}")
    manifest["dataset_hash"] = hashlib.sha256("\n".join(sorted(all_hashes)).encode()).hexdigest()
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[done] dataset_hash={manifest['dataset_hash']}\n       written to {out_dir}")


if __name__ == "__main__":
    main()
