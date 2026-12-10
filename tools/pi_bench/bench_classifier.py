"""Pi 4 shirt-classifier timing (vision track step 3): one NCNN classifier at one input size over a folder of crops.

Each crop is classified on its own, as the node does for each tracked person (preprocess, inference and postprocess
timed together, one call per crop). Logs the temperature and throttled flags before and after.

    python bench_classifier.py --model shirt_cls_ncnn_model --imgsz 192 --crops crops/ --n 600 --warmup 30 --out results/
"""
import argparse
import json
import statistics
import subprocess
import time
from pathlib import Path

import cv2
from ultralytics import YOLO


def vc(*args):
    try:
        return subprocess.run(["vcgencmd", *args], capture_output=True, text=True, timeout=2).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--imgsz", type=int, required=True)
    ap.add_argument("--crops", required=True)
    ap.add_argument("--n", type=int, default=600)
    ap.add_argument("--warmup", type=int, default=30)
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    files = sorted(Path(a.crops).glob("*.jpg"))
    images = [cv2.imread(str(p)) for p in files]
    model = YOLO(a.model, task="classify")
    before = {"temp": vc("measure_temp"), "throttled": vc("get_throttled"), "arm_mhz": vc("measure_clock", "arm")}
    for k in range(a.warmup):
        model.predict(images[k % len(images)], imgsz=a.imgsz, verbose=False)
    times = []
    for k in range(a.n):
        im = images[k % len(images)]
        t = time.perf_counter()
        model.predict(im, imgsz=a.imgsz, verbose=False)
        times.append((time.perf_counter() - t) * 1000)
    after = {"temp": vc("measure_temp"), "throttled": vc("get_throttled"), "arm_mhz": vc("measure_clock", "arm")}
    s = sorted(times)
    res = {"model": a.model, "imgsz": a.imgsz, "crops": len(images), "calls": a.n, "median_ms": round(statistics.median(times), 2),
           "p95_ms": round(s[int(0.95 * len(s)) - 1], 2), "mean_ms": round(statistics.mean(times), 2), "before": before, "after": after,
           "when": time.strftime("%Y-%m-%d %H:%M:%S")}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"cls_{Path(a.model).name}_{a.imgsz}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
