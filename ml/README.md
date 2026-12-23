# ML: road-damage detector

Training pipeline for the model the ML worker runs (PLAN.md §6). Training runs on
**Google Colab**; datasets, checkpoints and logs live on **Google Drive**, never in git.

```
ml/
├── configs/classes.yaml       our 5 classes + how each source's labels map onto them
├── configs/train.yaml         model size, training and augmentation settings
├── data/prepare_dataset.py    sources → one deduplicated, group-split COCO dataset
├── training/train.py          train / resume / fine-tune
├── training/evaluate.py       launch-target check, per class and per country
├── export/export_onnx.py      ONNX export + CPU latency benchmark
├── notebooks/train_colab.ipynb   runs all of the above on Colab
└── model-cards/TEMPLATE.md    filled in for every candidate model
```

## Quick start
1. Push this branch, open `ml/notebooks/train_colab.ipynb` in Colab
   (File → Open notebook → GitHub), pick a GPU runtime.
2. Run the cells top to bottom. First run: smoke-test with `--set epochs=1` and a throwaway `RUN_NAME`.
3. Fill a model card from the run folder and commit it.

## Decisions and why

| Decision | Choice | Why |
|---|---|---|
| Model family | **RF-DETR** (Roboflow, Apache-2.0) | PLAN.md §6.2 flags Ultralytics YOLO's **AGPL-3.0** licence as a blocker for a government system. RF-DETR is Apache-2.0, is one of the plan's benchmark candidates, has a maintained pip package that trains in a few lines on Colab, exports to ONNX for the CPU worker, and fine-tunes well from small datasets, which matters for stage 2 with Ghana data. RT-DETR's maintained trainer is also Ultralytics (AGPL); D-FINE is Apache-2.0 but a research codebase that is harder to run on Colab. |
| Model size | **Small** (512 px) | Large enough for small potholes, small enough that the < 300 ms CPU target is realistic on the 4-vCPU worker. The benchmark step checks this; drop to Nano if it fails, try Medium if there is spare time. |
| Data | **RDD2022** + the V1 Roboflow set | RDD2022 is ~47k labelled road images from six countries with exactly the damage types in our class list (D40 pothole, D00/D10/D20 cracks). It moves us from 569 images to tens of thousands. |
| Countries | all but **China_Drone** | Drone images are top-down; our users send phone/dashcam photos. |
| Classes | pothole, 3 crack types, patch | PLAN.md §6.2. `patch` comes from RDD2022's `Repair` label (Japan only), so expect it to be the weakest class until we label Ghana patches. |
| Splits | by **road segment**, 80/10/10 | RDD images are numbered in capture order, so blocks of 50 consecutive frames stay together; Roboflow's augmented copies (`*.rf.*`) stay together. Random splits would leak near-identical frames into test and inflate the scores (PLAN.md §6.1). V1's split had this leak. |
| Duplicates | removed by perceptual hash | Public sets copy each other (PLAN.md §6.1). |
| Image size on disk | longest side ≤ 1280 px | Norway images are 3650 px wide; resizing cuts disk and loading time without hurting a 512 px model. |
| Augmentation | blur, rain, shadows, gamma, JPEG, sensor noise; no vertical flip | PLAN.md §6.2 recipe: conditions on Ghana roads and in compressed phone photos. |
| Tracking | TensorBoard + `run_info.json` + `eval_*.json` on Drive; dataset hash in `manifest.json` | PLAN.md §6.4. MLflow is off for now: MLflow 3 refuses folder storage and its SQLite store locks up on Google Drive; turn it on (`mlflow: true`) once there is a tracking server. A full DVC remote is deferred too: Google has blocked DVC's default Drive login, so it needs a service account first. The manifest hash already pins exactly which data a model saw. |
| Training plan | stage 1 public data → stage 2 fine-tune on Ghana (`--init-from`) | PLAN.md §6.2 recipe. |

## Before any model is used outside the team
- [ ] **Confirm RDD2022's licence** on its figshare page (article 21431547) and note it in the model card.
- [ ] The reported number must come from a **Ghana-only test set** (PLAN.md §6.1). Results on RDD2022's test split are for development only.
