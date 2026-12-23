# Model card: <RUN_NAME>

Copy this file to `ml/model-cards/<RUN_NAME>.md` for every model we consider shipping.

## Summary
| | |
|---|---|
| Model | RF-DETR <nano/small/medium> (Apache-2.0), rfdetr 1.14.0 |
| Classes | pothole, crack_longitudinal, crack_transverse, crack_alligator, patch |
| Trained by / date | |
| Run folder (Drive) | `roadhazard-ml/runs/<RUN_NAME>` |
| Started from | RF-DETR COCO weights / `<previous run>` |
| Status | experiment / candidate / approved / retired |

## Data
| | |
|---|---|
| Dataset version | `roadhazard_v1` |
| Dataset hash | from `manifest.json` |
| Sources | RDD2022 (countries: …), Roboflow potholes-y1qi8 v1, … |
| Images train / valid / test | |
| Licences checked | yes / no: list each source's licence |

## Results (test split)
Paste the tables from `eval_test.md`.

| Metric | Target | Actual |
|---|---|---|
| Pothole recall @ IoU 0.5 | ≥ 0.85 | |
| Pothole precision @ IoU 0.5 | ≥ 0.80 | |
| mAP@0.5:0.95 | track | |
| CPU p95 latency (ONNX, `benchmark_cpu.json`) | < 300 ms | |

Chosen confidence threshold for the ML worker: ____ (from the threshold sweep).

## Limits
- Not yet tested on Ghana roads: the public data is from Japan, India, Czechia, Norway, USA and China.
- Weak classes / countries from the breakdown table:
- Known failure cases:
