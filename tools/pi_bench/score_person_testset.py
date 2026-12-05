"""On the Pi: score person-detector variants on the labelled test set from make_person_testset.py.

    python score_person_testset.py <testset_dir> <out.json> <imgsz> <model_dir> [<model_dir> ...]

For each model and confidence threshold (0.25 and 0.15):
- wearer found: a person box with IoU >= 0.5 against the labelled box, on frames with status 'target';
- in view, any box: 'target' plus 'missed' frames (wearer in view; the 1280 px scan missed them) with any person box;
- false frames: any person box on 'out_of_view' or 'background' frames (nobody in view).
"""
import json
import sys
from pathlib import Path

import cv2
from ultralytics import YOLO


def iou(a, b):  # x1, y1, x2, y2
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / u if u > 0 else 0.0


ts, outp, size, models = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4:]
gt = json.loads((ts / "gt.json").read_text())
images = {name: cv2.imread(str(ts / "images" / name)) for name in gt}
results = {}
for mdir in models:
    model = YOLO(mdir, task="detect")
    dets = {}
    for name, img in images.items():
        r = model.predict(img, imgsz=size, classes=[0], conf=0.10, verbose=False)[0]
        dets[name] = [(float(c), [float(v) for v in xy]) for c, xy in zip(r.boxes.conf, r.boxes.xyxy)]
    res = {}
    for thr in (0.25, 0.15):
        found = tgt = inview = inview_any = false = empty = 0
        ious = []
        for name, g in gt.items():
            boxes = [b for c, b in dets[name] if c >= thr]
            h, w = images[name].shape[:2]
            if g["status"] == "target" and g["boxes"]:
                tgt += 1
                inview += 1
                cx, cy, bw, bh = g["boxes"][0]
                gb = [(cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h]
                m = max((iou(gb, b) for b in boxes), default=0.0)
                ious.append(m)
                found += m >= 0.5
                inview_any += bool(boxes)
            elif g["status"] in ("target", "missed"):
                inview += 1
                inview_any += bool(boxes)
            else:
                empty += 1
                false += bool(boxes)
        res[str(thr)] = {"wearer_found_iou50": f"{found}/{tgt}", "found_pct": round(100 * found / max(tgt, 1), 1),
                         "in_view_any_box": f"{inview_any}/{inview}", "false_frames": f"{false}/{empty}",
                         "mean_best_iou": round(sum(ious) / max(len(ious), 1), 3)}
    results[Path(mdir).name] = res
    print(Path(mdir).name, json.dumps(res), flush=True)
Path(outp).write_text(json.dumps(results, indent=1))
