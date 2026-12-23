"""Train an RF-DETR road-damage detector.

Stage 1 (now): start from RF-DETR's COCO-pretrained weights, train on the public
data built by ml/data/prepare_dataset.py.
Stage 2 (when Ghana data exists): --init-from the stage-1 checkpoint_best_total.pth
and train on the Ghana set with a lower learning rate (e.g. --set lr=5e-5).

Re-running the same command with the same --output resumes from last.ckpt, so a
Colab disconnect only costs the current epoch.

Usage:
    python ml/training/train.py --dataset /content/datasets/roadhazard_v1 \
        --output /content/drive/MyDrive/roadhazard-ml/runs/v1-small
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ML_DIR = Path(__file__).resolve().parents[1]


def parse_value(raw: str):
    """--set values are parsed as YAML so numbers, booleans and lists work."""
    return yaml.safe_load(raw)


def build_model(name: str, init_from: str | None):
    import rfdetr

    variants = {"nano": rfdetr.RFDETRNano, "small": rfdetr.RFDETRSmall,
                "medium": rfdetr.RFDETRMedium, "large": rfdetr.RFDETRLarge}
    if name not in variants:
        sys.exit(f"model must be one of {sorted(variants)}, got '{name}'")
    kwargs = {"pretrain_weights": init_from} if init_from else {}
    return variants[name](**kwargs)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", required=True, help="folder written by prepare_dataset.py")
    ap.add_argument("--output", required=True, help="run folder; put it on Google Drive so it survives disconnects")
    ap.add_argument("--config", default=str(ML_DIR / "configs" / "train.yaml"))
    ap.add_argument("--init-from", help="checkpoint to fine-tune from (stage 2)")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="override a train setting")
    ap.add_argument("--no-resume", action="store_true", help="start over even if last.ckpt exists")
    args = ap.parse_args()

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    train_kwargs = dict(cfg["train"])
    for item in args.set:
        key, _, value = item.partition("=")
        if key == "model":
            cfg["model"] = value
        else:
            train_kwargs[key] = parse_value(value)

    dataset = Path(args.dataset)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    classes = yaml.safe_load((ML_DIR / "configs" / "classes.yaml").read_text(encoding="utf-8"))["classes"]

    manifest_path = dataset / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    if manifest.get("classes") and manifest["classes"] != classes:
        sys.exit(f"dataset classes {manifest['classes']} differ from classes.yaml {classes}; rebuild the dataset")

    last = output / "last.ckpt"
    if last.exists() and not args.no_resume:
        print(f"[train] resuming from {last}")
        train_kwargs["resume"] = str(last)

    train_kwargs.setdefault("run", output.name)
    notes = {"dataset_hash": manifest.get("dataset_hash"), "dataset_dir": str(dataset),
             "model": cfg["model"], "init_from": args.init_from}

    run_info = {"started_utc": datetime.now(timezone.utc).isoformat(), "model": cfg["model"],
                "init_from": args.init_from, "dataset": str(dataset),
                "dataset_hash": manifest.get("dataset_hash"), "train_kwargs": train_kwargs}
    (output / "run_info.json").write_text(json.dumps(run_info, indent=2, default=str), encoding="utf-8")

    import torch
    if not torch.cuda.is_available():
        sys.exit("[train] no GPU found. In Colab: Runtime -> Change runtime type -> T4 GPU. "
                 "If no GPU is offered, the free GPU quota is used up for now; try again later.")

    model = build_model(cfg["model"], args.init_from)
    model.train(dataset_dir=str(dataset), output_dir=str(output), class_names=classes,
                notes=notes, **train_kwargs)

    run_info["finished_utc"] = datetime.now(timezone.utc).isoformat()
    (output / "run_info.json").write_text(json.dumps(run_info, indent=2, default=str), encoding="utf-8")
    best = output / "checkpoint_best_total.pth"
    print(f"[train] done. best checkpoint: {best if best.exists() else 'not written (see logs)'}")
    print(f"[train] next: python ml/training/evaluate.py --checkpoint {best} --dataset {dataset}")


if __name__ == "__main__":
    main()
