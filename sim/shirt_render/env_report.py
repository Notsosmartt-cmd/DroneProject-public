"""Check the scene test renders: label sheets, the stock person detector and the first shirt classifier.

    python env_report.py ../../sources/downloads/yolo/yolo11n.pt

A handful of images per scene shows whether a scene works. It is far too few to score a model on.
"""
import json
import os
import sys
import zlib
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np
from ultralytics import YOLO

from data_paths import FIRST
from effects import camera_effects, square
from env_scenes import SCENES
from eval_classifier import classifier_scores

ENVIRONMENTS = Path(__file__).resolve().parent.parent / "environments"
detector = YOLO(str(Path(sys.argv[1]).resolve()))
classifier = YOLO(str(FIRST / "model" / "shirt_cls" / "weights" / "best.pt"))
threshold = json.loads((FIRST / "model" / "shirt_eval.json").read_text())["classifier"]["threshold"]


def iou(a, b):
    w = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = w * h
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union else 0.0


summary = {}
for name in SCENES:
    folder = ENVIRONMENTS / name / "test"
    if not (folder / "meta.json").exists():
        summary[name] = "no result"
        continue
    meta = json.loads((folder / "meta.json").read_text())
    run = json.loads((folder / "run.json").read_text())
    found = people = false = unseen = 0
    crops, truth, roles, tiles = [], [], [], []
    for item in meta["images"]:
        im = cv2.imread(str(folder / f"{item['file']}.png"))
        seen = camera_effects(im, np.random.default_rng([zlib.crc32(name.encode()), len(tiles)]))
        out = detector.predict(seen, imgsz=640, conf=0.25, classes=[0], device=0, verbose=False)[0]
        boxes = [list(map(float, b)) for b in out.boxes.xyxy.cpu().numpy()]
        free = list(range(len(boxes)))
        draw = im.copy()
        for p in sorted(item["people"], key=lambda p: -p["visible"]):
            x0, y0, x1, y1 = (int(v) for v in p["box"])
            scored = p["visible"] >= 0.45 and y1 - y0 >= 30
            best = max(free, key=lambda i: iou(boxes[i], p["box"]), default=None)
            hit = best is not None and iou(boxes[best], p["box"]) >= 0.5
            if hit:
                free.remove(best)
            if scored:
                people += 1
                found += hit
                crops.append(square(seen[y0:y1, x0:x1]))
                truth.append(p["target"])
                roles.append(p["person"])
                # labelled visible, yet the mask render shows almost nothing of a person there
                unseen += p.get("mask_share", 1.0) < 0.08
            colour = (0, 255, 255) if p["target"] else (255, 255, 255)
            cv2.rectangle(draw, (x0, y0), (x1, y1), colour if scored else (128, 128, 128), 3)
            cv2.putText(draw, f"{p['visible']:.2f}", (x0, max(18, y0 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, colour, 2)
        false += len(free)
        tiles.append(cv2.resize(draw, (640, 360), interpolation=cv2.INTER_AREA))
    while len(tiles) % 2:
        tiles.append(np.zeros((360, 640, 3), np.uint8))
    cv2.imwrite(str(folder / "sheet.jpg"), np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]))
    truth = np.array(truth, bool)
    accepted = classifier_scores(classifier, crops) >= threshold
    seconds = [i["seconds"] for i in meta["images"]]
    summary[name] = {
        "use": meta["use"], "images": len(meta["images"]), "failed_views": meta["failed_views"],
        "people_placed": sum(i["placed"] for i in meta["images"]), "people_scored": people,
        "labels_not_borne_out_by_mask": unseen, "detector_found": found, "detector_false_boxes": false,
        "classifier_same_cloth_no_print_accepted": f"{int(accepted[np.array(roles) == 'blue_long_exact'].sum())} of {roles.count('blue_long_exact')}",
        "classifier_target_accepted": f"{int(accepted[truth].sum())} of {int(truth.sum())}",
        "classifier_others_accepted": f"{int(accepted[~truth].sum())} of {int((~truth).sum())}",
        "render_s_median": round(float(np.median(seconds)), 1),
        "search_s_median": round(float(np.median([i["search_seconds"] for i in meta["images"]])), 1),
        "total_s": run["total_s"], "graphics_memory_rise_mb": run["graphics_memory_rise_mb"], "view_transform": meta["view_transform"],
    }
    print(name, json.dumps(summary[name]), flush=True)
(ENVIRONMENTS / "test_summary.json").write_text(json.dumps(summary, indent=1))
