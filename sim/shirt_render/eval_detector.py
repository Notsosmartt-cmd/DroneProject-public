"""Run a stock detector over the rendered test set and compare with the renderer's labels.

    python eval_detector.py ../../sources/downloads/yolo/yolo11n.pt

Counts a person as found when a "person" box overlaps the label with IoU 0.5 or more.
Only people at least 45% visible and 30 pixels tall are scored; a detection that lands
on a smaller or hidden person is not counted as false.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")        # no update checks or usage reporting
import cv2
import numpy as np
from ultralytics import YOLO

from data_paths import FIRST

DATA = FIRST / "walking_demo_152"
meta = json.loads((DATA / "meta.json").read_text())
model = YOLO(sys.argv[1])
CONF, IOU = 0.25, 0.5


def iou(a, b):
    w = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = w * h
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union else 0.0


results, example = {}, None
for size in (320, 640):
    found, total, false, by_distance, by_kind = 0, 0, 0, {}, {}
    for item in meta["images"]:
        path = str(DATA / "images" / f"{item['file']}.jpg")
        out = model.predict(path, imgsz=size, conf=CONF, classes=[0], device=0, verbose=False)[0]
        boxes = [list(map(float, b)) for b in out.boxes.xyxy.cpu().numpy()]
        free = list(range(len(boxes)))
        people = sorted(item["people"], key=lambda p: -p["visible"])
        for p in people:
            scored = p["visible"] >= 0.45 and p["box"][3] - p["box"][1] >= 30
            best = max(free, key=lambda i: iou(boxes[i], p["box"]), default=None)
            hit = best is not None and iou(boxes[best], p["box"]) >= IOU
            if hit:
                free.remove(best)
            if scored:
                total += 1
                found += hit
                d = p["distance_m"]
                band = "under 6 m" if d < 6 else "6-10 m" if d < 10 else "10 m and over"
                for table, key in ((by_distance, band), (by_kind, "target" if p["target"] else "other")):
                    table.setdefault(key, [0, 0])
                    table[key][0] += hit
                    table[key][1] += 1
        false += len(free)
        if size == 640 and item["file"] == "still_0003":
            example = out.plot(line_width=2, font_size=12)
    results[size] = {"found": found, "people": total, "share": round(found / total, 3), "false_boxes": false,
                     "images": len(meta["images"]), "by_distance": by_distance, "target_vs_other": by_kind}
    print(size, json.dumps(results[size]))
(DATA / "detector_eval.json").write_text(json.dumps(results, indent=1))
if example is not None:
    cv2.imwrite(str(DATA / "detector_example.jpg"), example)
