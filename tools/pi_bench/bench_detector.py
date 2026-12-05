"""Pi 4 detector benchmark (SIM_PLAN phase 7): one NCNN model at one input size over recorded video.

Each frame is handled one at a time, as the camera loop would: read frame, then detect people (preprocess,
inference, postprocess timed together). Logs every frame, and once a second the CPU temperature, ARM clock and
vcgencmd get_throttled. Writes <out>/<tag>_frames.csv and <tag>_summary.json.

    python bench_detector.py --model yolo11n_320_ncnn_model --imgsz 320 --video clip.mp4 --frames 1000 --warmup 50 --out results/
"""
import argparse
import csv
import json
import os
import resource
import statistics
import subprocess
import threading
import time
from pathlib import Path

import cv2
from ultralytics import YOLO


def vc(*args):
    try:
        return subprocess.run(["vcgencmd", *args], capture_output=True, text=True, timeout=2).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


class Sensors(threading.Thread):
    """Once a second: temperature (C), ARM clock (MHz), throttled flags."""

    def __init__(self):
        super().__init__(daemon=True)
        self.rows, self.stop = [], threading.Event()

    def run(self):
        t0 = time.monotonic()
        while not self.stop.is_set():
            temp = vc("measure_temp").replace("temp=", "").replace("'C", "")
            clk = vc("measure_clock", "arm").split("=")[-1]
            thr = vc("get_throttled").split("=")[-1]
            try:
                self.rows.append((round(time.monotonic() - t0, 1), float(temp), int(clk) // 1_000_000, thr))
            except ValueError:
                pass
            self.stop.wait(1.0)


def pct(values, p):
    s = sorted(values)
    return s[min(len(s) - 1, int(round(p / 100 * (len(s) - 1))))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--imgsz", type=int, required=True)
    ap.add_argument("--video", required=True)
    ap.add_argument("--frames", type=int, default=1000)
    ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--conf", type=float, default=0.25)
    ap.add_argument("--out", default="results")
    ap.add_argument("--cooling", default="not recorded")
    ap.add_argument("--classes", default="0", help="comma list of class ids, or 'all' (default 0 = person)")
    ap.add_argument("--tag", default="", help="name for the output files (default: model folder name)")
    a = ap.parse_args()
    classes = None if a.classes == "all" else [int(c) for c in a.classes.split(",")]

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tag = a.tag or f"{Path(a.model).name.replace('_ncnn_model', '')}"
    model = YOLO(a.model, task="detect")
    src = Path(a.video)
    if src.is_dir():  # a folder of images, read in name order and looped
        images = sorted(p for p in src.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
        if not images:
            raise SystemExit(f"no images in {src}")
        state = {"i": 0}

        def read():
            img = cv2.imread(str(images[state["i"] % len(images)]))
            state["i"] += 1
            return img is not None, img
    else:
        cap = cv2.VideoCapture(a.video)
        if not cap.isOpened():
            raise SystemExit(f"cannot open {a.video}")

        def read():
            ok, img = cap.read()
            if not ok:  # loop the clip if it is shorter than warm-up + frames
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, img = cap.read()
            return ok, img

    sensors = Sensors()
    rows = []
    n = 0
    sensors.start()
    t_start = None
    cpu_start = None
    while len(rows) < a.frames:
        t0 = time.perf_counter()
        ok, frame = read()
        if not ok:
            raise SystemExit("could not read a frame")
        t1 = time.perf_counter()
        res = model.predict(frame, imgsz=a.imgsz, classes=classes, conf=a.conf, verbose=False)[0]
        t2 = time.perf_counter()
        n += 1
        if n <= a.warmup:
            continue
        if t_start is None:
            t_start = t1
            cpu_start = os.times()
        sp = res.speed  # ms: preprocess, inference, postprocess
        rows.append({
            "frame": n, "read_ms": round((t1 - t0) * 1000, 2), "detect_ms": round((t2 - t1) * 1000, 2),
            "pre_ms": round(sp["preprocess"], 2), "infer_ms": round(sp["inference"], 2),
            "post_ms": round(sp["postprocess"], 2), "persons": len(res.boxes),
            "best_conf": round(float(res.boxes.conf.max()), 3) if len(res.boxes) else 0.0,
        })
    wall = time.perf_counter() - t_start
    cpu_end = os.times()
    cpu_s = (cpu_end.user - cpu_start.user) + (cpu_end.system - cpu_start.system)
    max_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    sensors.stop.set()
    sensors.join()

    with open(out / f"{tag}_frames.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(out / f"{tag}_sensors.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "temp_c", "arm_mhz", "throttled"])
        w.writerows(sensors.rows)

    det = [r["detect_ms"] for r in rows]
    temps = [r[1] for r in sensors.rows]
    clocks = [r[2] for r in sensors.rows]
    summary = {
        "model": tag, "imgsz": a.imgsz, "video": Path(a.video).name, "frames": len(rows), "warmup": a.warmup,
        "threads": os.cpu_count(), "cooling": a.cooling,
        "fps_detect_only": round(1000 / statistics.mean(det), 2),
        "fps_with_video_read": round(len(rows) / wall, 2),
        "detect_ms_median": round(statistics.median(det), 1), "detect_ms_p95": round(pct(det, 95), 1),
        "detect_ms_max": round(max(det), 1),
        "infer_ms_median": round(statistics.median(r["infer_ms"] for r in rows), 1),
        "pre_ms_median": round(statistics.median(r["pre_ms"] for r in rows), 1),
        "post_ms_median": round(statistics.median(r["post_ms"] for r in rows), 1),
        "read_ms_median": round(statistics.median(r["read_ms"] for r in rows), 1),
        "frames_with_person": sum(1 for r in rows if r["persons"] > 0),
        "boxes_total": sum(r["persons"] for r in rows),
        "cpu_cores_busy": round(cpu_s / wall, 2),
        "cpu_pct_of_4_cores": round(100 * cpu_s / wall / (os.cpu_count() or 4), 1),
        "cpu_ms_per_frame": round(1000 * cpu_s / len(rows), 1),
        "max_rss_mb": round(max_rss_mb, 1),
        "model_files_mb": round(sum(f.stat().st_size for f in Path(a.model).glob("*") if f.is_file()) / 1e6, 2),
        "temp_c_start": temps[0] if temps else None, "temp_c_max": max(temps) if temps else None,
        "arm_mhz_min": min(clocks) if clocks else None,
        "throttled_flags_seen": sorted({r[3] for r in sensors.rows}),
        "gate_320": {"fps>=5": None, "median<=250": None, "p95<=400": None},
    }
    if a.imgsz == 320:
        summary["gate_320"] = {"fps>=5": summary["fps_detect_only"] >= 5,
                               "median<=250": summary["detect_ms_median"] <= 250,
                               "p95<=400": summary["detect_ms_p95"] <= 400}
    else:
        del summary["gate_320"]
    (out / f"{tag}_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
