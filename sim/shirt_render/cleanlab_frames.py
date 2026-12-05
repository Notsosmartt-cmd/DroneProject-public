"""cleanlab label check for detector frames (step 2 data): labelled person boxes against the stock person detector.

    python cleanlab_frames.py SCENES_DIR DETECTOR OUT_DIR

SCENES_DIR has part*/images/*.jpg and part*/labels/*.txt (YOLO, 0 person, 1 target). The stock detector knows only
"person", so both classes are merged for this check: it finds people the labels missed (overlooked), boxes placed badly
(bad location) and boxes with no matching detection, per box and per image (cleanlab.object_detection, confident
learning). The detector is not trained on these frames, so its predictions are out of sample. Writes
OUT_DIR/frames_label_check.json (counts, worst images) and OUT_DIR/frames_worst.jpg (labels green, detections red).
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np


def main():
    scenes, detector_path, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    from ultralytics import YOLO
    from cleanlab.object_detection.filter import find_label_issues
    from cleanlab.object_detection.rank import (compute_badloc_box_scores, compute_overlooked_box_scores,
                                                get_label_quality_scores)
    det = YOLO(detector_path)
    files, labels, preds = [], [], []
    for part in sorted(p for p in scenes.iterdir() if (p / "images").is_dir() and not p.name.startswith("_")):
        for img in sorted((part / "images").glob("*.jpg")):
            lab = part / "labels" / f"{img.stem}.txt"
            if not lab.exists():
                continue
            files.append(img)
    W, H = 1280, 720
    for start in range(0, len(files), 32):
        batch = files[start:start + 32]
        for img, r in zip(batch, det.predict([str(f) for f in batch], imgsz=1280, conf=0.05, classes=[0], verbose=False)):
            boxes = []
            for line in (img.parent.parent / "labels" / f"{img.stem}.txt").read_text().split("\n"):
                if line.strip():
                    _, cx, cy, w, h = map(float, line.split())
                    boxes.append([(cx - w / 2) * W, (cy - h / 2) * H, (cx + w / 2) * W, (cy + h / 2) * H])
            labels.append({"bboxes": np.array(boxes, dtype=np.float32).reshape(-1, 4), "labels": np.zeros(len(boxes), dtype=int)})
            p = np.c_[r.boxes.xyxy.cpu().numpy(), r.boxes.conf.cpu().numpy()] if len(r.boxes) else np.zeros((0, 5), np.float32)
            preds.append([p.astype(np.float32)])
        print("DETECTED", min(start + 32, len(files)), "of", len(files), flush=True)
    scores = get_label_quality_scores(labels, preds)
    issues = find_label_issues(labels, preds)
    overlooked = compute_overlooked_box_scores(labels=labels, predictions=preds)
    badloc = compute_badloc_box_scores(labels=labels, predictions=preds)
    n_over = sum(int(np.sum(np.asarray(o) < 0.5)) for o in overlooked if o is not None and len(o))
    n_bad = sum(int(np.sum(np.asarray(b) < 0.5)) for b in badloc if b is not None and len(b))
    order = np.argsort(scores)
    res = {"frames": len(files), "frames flagged": int(issues.sum()), "share flagged": round(float(issues.mean()), 4),
           "image quality score median": round(float(np.median(scores)), 3),
           "possible missed people (detections with no label, score < 0.5)": n_over,
           "possible badly placed boxes (score < 0.5)": n_bad,
           "worst frames": [{"file": str(files[i].relative_to(scenes)), "score": round(float(scores[i]), 3),
                             "labels": len(labels[i]["bboxes"]), "detections >= 0.25": int((preds[i][0][:, 4] >= 0.25).sum())}
                            for i in order[:40]]}
    (out / "frames_label_check.json").write_text(json.dumps(res, indent=1))
    tiles = []
    for i in order[:12]:
        im = cv2.imread(str(files[i]))
        for b in labels[i]["bboxes"].astype(int):
            cv2.rectangle(im, (b[0], b[1]), (b[2], b[3]), (60, 220, 60), 2)
        for b in preds[i][0]:
            if b[4] >= 0.25:
                x0, y0, x1, y1 = b[:4].astype(int)
                cv2.rectangle(im, (x0, y0), (x1, y1), (60, 60, 230), 2)
        cv2.putText(im, f"{files[i].parent.parent.name}/{files[i].stem} score {scores[i]:.2f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
        tiles.append(cv2.resize(im, (640, 360)))
    cv2.imwrite(str(out / "frames_worst.jpg"), np.vstack([np.hstack(tiles[k:k + 4]) for k in range(0, 12, 4)]))
    print(json.dumps({k: v for k, v in res.items() if k != "worst frames"}, indent=1))


if __name__ == "__main__":
    main()
