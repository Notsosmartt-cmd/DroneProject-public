"""Compare light and shading in the real window footage with the window-twin renders.

    python light_check.py REAL_DATA_DIR TWIN_FOLDER EVAL_JSON [VIDEO]

REAL_DATA_DIR: the 2026-12-03 folder (frames/, labels/); TWIN_FOLDER: a window_twin.py output; EVAL_JSON: a
twin_score.py result holding that folder's fitted camera (so renders are compared as the phone would record them).
VIDEO: v2415 (clear glass, default). Frame measures (both 1080 x 1920 portrait):
  brightness p2 / p50 / p98 (8-bit luma);
  grass: median hue, saturation and value of green pixels, and the sun-to-shade spread (value p90 / p10);
  grass detail: mean absolute Laplacian over mean luma on green pixels (fine texture: blades, clumps);
Person-crop measures: shirt light spread (blue-cloth value p90 / p10: lit side against shaded side and folds) and
the share of the shirt that is in shade (value under half the p90).
"""
import csv
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np

from twin_score import jpeg, respond, to8


def frame_stats(im):
    y = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 2.55, hsv[..., 2] / 2.55
    green = (h > 60) & (h < 160) & (s > 25) & (v > 5)
    lap = np.abs(cv2.Laplacian(y, cv2.CV_32F))
    out = {"luma p2/p50/p98": [float(np.percentile(y, q)) for q in (2, 50, 98)], "green share": float(green.mean())}
    if green.sum() > 1000:
        out.update({"grass H/S/V": [float(np.median(x[green])) for x in (h, s, v)],
                    "grass sun/shade (V p90/p10)": float(np.percentile(v[green], 90) / max(1.0, np.percentile(v[green], 10))),
                    "grass detail": float(lap[green].mean() / max(1.0, y[green].mean()))})
    return out


def shirt_stats(crop):
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 2.55, hsv[..., 2] / 2.55
    blue = (h > 200) & (h < 250) & (s > 25) & (v > 4)
    if blue.sum() < 200:
        return None
    p90, p10 = np.percentile(v[blue], 90), np.percentile(v[blue], 10)
    return {"shirt light spread (V p90/p10)": float(p90 / max(1.0, p10)), "shirt in shade": float((v[blue] < p90 / 2).mean())}


def summarise(rows):
    keys = sorted({k for r in rows for k in r})
    out = {}
    for k in keys:
        vals = [r[k] for r in rows if k in r]
        out[k] = np.round(np.median(np.array(vals, float), 0), 2).tolist()
    out["n"] = len(rows)
    return out


def main():
    data, twin, ev = Path(sys.argv[1]), Path(sys.argv[2]), json.loads(Path(sys.argv[3]).read_text())
    video = sys.argv[4] if len(sys.argv) > 4 else "v2415"
    cal = ev[f"{twin.name} calibration"]
    cam = cal.get("camera gain, saturation, gamma") or cal["camera gain, saturation"]
    from ultralytics import YOLO
    det = YOLO(str(Path(__file__).resolve().parent.parent.parent / "sources" / "downloads" / "yolo" / "yolo11n.pt"))
    real_frames = sorted((data / "frames" / video).glob("*/*.jpg"))[::3][:60]
    real = summarise([frame_stats(cv2.imread(str(f))) for f in real_frames])
    crops = []
    for r in csv.DictReader(open(data / "labels" / "index.csv")):
        if r["video"] == video and r["status"] == "target" and r["crop"]:
            st = shirt_stats(cv2.imread(str(data / "labels" / "crops" / "target" / r["crop"])))
            if st:
                crops.append(st)
    real.update(summarise(crops))
    meta = json.loads((twin / "meta.json").read_text())["images"][:60]
    rend, rcrops = [], []
    for m in meta:
        im = jpeg(to8(respond(cv2.imread(str(twin / "raw" / f"{m['file']}.png")), *cam)))
        rend.append(frame_stats(im))
        b = det.predict(im, imgsz=1280, conf=0.25, classes=[0], verbose=False)[0].boxes
        if len(b):
            x0, y0, x1, y1 = b.xyxy[int(b.conf.argmax())].cpu().numpy().astype(int)
            st = shirt_stats(im[y0:y1, x0:x1])
            if st:
                rcrops.append(st)
    render = summarise(rend)
    render.update(summarise(rcrops))
    print(json.dumps({"real " + video: real, "render " + twin.name: render}, indent=1))


if __name__ == "__main__":
    main()
