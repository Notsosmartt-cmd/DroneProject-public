"""Cut the people out of the drone camera's own recordings for labelling (pool real_drone_2026-12-19_20, test only, private).
    python -I tools/audit/drone_crops.py
Reads the sampled frames (frames/<clip>/NNNN.jpg), finds people with the stock detector as every real pool does (YOLO11n, 1280, 0.25) and
writes work/crops/<clip>_<frame>_<n>.jpg (the box as it is, unsquared) and work/boxes.csv."""
import csv
import sys
from pathlib import Path

import cv2
from ultralytics import YOLO

cv2.setNumThreads(2)
REPO = Path(__file__).resolve().parents[2]
D = REPO / "sources/downloads/real_drone_2026-12-19_20"
RATE = {"bench": 1}
out = D / "work" / "crops"
if out.exists():
    sys.exit(f"{out} is there already")
out.mkdir(parents=True)
det, rows = YOLO(str(REPO / "sources/downloads/yolo/yolo11n.pt")), []
for clip in sorted(p for p in (D / "frames").iterdir()):
    files = sorted(clip.glob("*.jpg"))
    for i in range(0, len(files), 8):
        for f, r in zip(files[i:i + 8], det.predict([str(p) for p in files[i:i + 8]], imgsz=1280, conf=.25, classes=[0], verbose=False)):
            im = r.orig_img
            H, W = im.shape[:2]
            bs = sorted(zip(r.boxes.xyxy.cpu().numpy().tolist(), r.boxes.conf.cpu().numpy().tolist()))
            for n, (b, c) in enumerate(bs):
                x0, y0, x1, y1 = max(0, int(b[0])), max(0, int(b[1])), min(W, int(b[2])), min(H, int(b[3]))
                name = f"{clip.name}_{f.stem}_{n}"
                cv2.imwrite(str(out / f"{name}.jpg"), im[y0:y1, x0:x1], [cv2.IMWRITE_JPEG_QUALITY, 95])
                cov = max([max(0, min(x1, o[2]) - max(x0, o[0])) * max(0, min(y1, o[3]) - max(y0, o[1])) for k, (o, _) in enumerate(bs) if k != n], default=0) / max(1, (x1 - x0) * (y1 - y0))
                rows.append(dict(id=name, clip=clip.name, frame=f.stem, t_s=round(int(f.stem) / RATE.get(clip.name, 2), 2), x1=x0, y1=y0, x2=x1, y2=y1, height=y1 - y0, conf=round(c, 3),
                                 edge=int(x0 <= 2 or y0 <= 2 or x1 >= W - 2 or y1 >= H - 2), overlap=round(cov, 3)))
with open(D / "work" / "boxes.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]))
    w.writeheader()
    w.writerows(rows)
from collections import Counter  # noqa: E402
print(len(rows), Counter(r["clip"] for r in rows))
