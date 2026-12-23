"""Export a checkpoint to ONNX and measure CPU latency against the < 300 ms target.

The ML worker (apps/ml-worker, PLAN.md §2) runs the .onnx file with ONNX Runtime
on CPU, so this is the speed that counts. Colab CPUs are slower than our VM's,
so treat the Colab number as a worst case and re-run --benchmark on the VM.

Usage:
    python ml/export/export_onnx.py --checkpoint RUN/checkpoint_best_total.pth --benchmark
    python ml/export/export_onnx.py --onnx RUN/onnx/inference_model.onnx --benchmark   # benchmark only
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import time
from pathlib import Path

TARGET_MS = 300


def export(checkpoint: str) -> Path:
    from rfdetr import from_checkpoint

    model = from_checkpoint(checkpoint, trust_checkpoint=True)
    out_dir = Path(checkpoint).parent / "onnx"
    path = model.export(output_dir=str(out_dir), format="onnx")
    print(f"[export] wrote {path}")
    return Path(path)


def benchmark(onnx_path: Path, runs: int, threads: int) -> dict:
    import numpy as np
    import onnxruntime as ort

    opts = ort.SessionOptions()
    opts.intra_op_num_threads = threads
    sess = ort.InferenceSession(str(onnx_path), opts, providers=["CPUExecutionProvider"])
    inp = sess.get_inputs()[0]
    shape = [d if isinstance(d, int) else 1 for d in inp.shape]
    x = np.random.rand(*shape).astype(np.float32)
    for _ in range(3):                                   # warm-up
        sess.run(None, {inp.name: x})
    times = []
    for _ in range(runs):
        t = time.perf_counter()
        sess.run(None, {inp.name: x})
        times.append((time.perf_counter() - t) * 1000)
    times.sort()
    result = {"onnx": str(onnx_path), "input_shape": shape, "threads": threads, "runs": runs,
              "cpu": os.cpu_count(), "median_ms": round(statistics.median(times), 1),
              "p95_ms": round(times[int(0.95 * (len(times) - 1))], 1), "target_ms": TARGET_MS}
    result["meets_target"] = result["p95_ms"] < TARGET_MS
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--checkpoint")
    src.add_argument("--onnx")
    ap.add_argument("--benchmark", action="store_true")
    ap.add_argument("--runs", type=int, default=30)
    ap.add_argument("--threads", type=int, default=4, help="the ML worker VM has 4 vCPUs (PLAN.md §7)")
    args = ap.parse_args()

    onnx_path = export(args.checkpoint) if args.checkpoint else Path(args.onnx)
    if args.benchmark:
        r = benchmark(onnx_path, args.runs, args.threads)
        (onnx_path.parent / "benchmark_cpu.json").write_text(json.dumps(r, indent=2), encoding="utf-8")
        print(json.dumps(r, indent=2))
        print("[benchmark] meets the < 300 ms target" if r["meets_target"] else
              "[benchmark] too slow: try a smaller model (--set model=nano) or a lower resolution")


if __name__ == "__main__":
    main()
