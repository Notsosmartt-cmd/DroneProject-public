"""The turned detector as the chip has it (yolo11n_turned.pt, plain padding) against the stock one, for people of every size (problem D20).
    python -I tools/audit/box_shift_small.py
The flights hold few people under 200 px, so their pictures are shrunk onto a plain border as well. Pictures of the two follows and the night flight."""
import sys
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

cv2.setNumThreads(2)
REPO = Path(__file__).resolve().parents[2]
F = sorted((REPO / "sources/downloads/real_drone_2026-12-19_20/frames").glob("*/*.jpg"))
F = [f for f in F if f.parent.name in ("follow", "pole", "flew6")][::2]
A, B = YOLO(str(REPO / "sources/downloads/yolo/yolo11n.pt")), YOLO(str(REPO / "sources/downloads/yolo/yolo11n_turned.pt"))
out = []
for z in (1.0, .7, .5, .35, .25):
    for i in range(0, len(F), 16):
        P = []
        for f in F[i:i + 16]:
            im = cv2.imread(str(f))
            if z < 1:
                s = cv2.resize(im, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
                im = np.full_like(im, 114)
                y, x = (im.shape[0] - s.shape[0]) // 2, (im.shape[1] - s.shape[1]) // 2
                im[y:y + s.shape[0], x:x + s.shape[1]] = s
            P.append(im)
        k = dict(imgsz=640, conf=.3, classes=[0], verbose=False)
        ra = A.predict([cv2.resize(p, (640, 640)) for p in P], **k)
        rb = B.predict([cv2.resize(cv2.rotate(p, cv2.ROTATE_90_CLOCKWISE), (640, 640)) for p in P], **k)
        for a, b in zip(ra, rb):
            a, b = a.boxes.xyxy.cpu().numpy(), b.boxes.xyxy.cpu().numpy()
            if not len(a) or not len(b):
                continue
            a = a * [1.5, 2, 1.5, 2]
            b = np.c_[b[:, 1] * 1.5, 1280 - b[:, 2] * 2, b[:, 3] * 1.5, 1280 - b[:, 0] * 2]
            for q in a:
                c = np.abs(b[:, [0, 2]] - q[[0, 2]]).sum(1) + np.abs((b[:, 3] - b[:, 1]) - (q[3] - q[1]))
                j = c.argmin()
                h = b[j, 3] - b[j, 1]
                if c[j] < .35 * h and q[1] > 4 and q[3] < 1276 and b[j, 1] > 4:
                    out.append((h, (q[1] + q[3] - b[j, 1] - b[j, 3]) / 2, (b[j, 0] + b[j, 2] - q[0] - q[2]) / 2))
o = np.array(out)
print(len(o), "people; the turned detector's box against the stock one's, on the PC")
e = [0, 50, 70, 90, 110, 130, 150, 180, 220, 260, 290, 320, 380, 500, 1300]
for a, b in zip(e, e[1:]):
    q = o[(o[:, 0] >= a) & (o[:, 0] < b)]
    if len(q) > 5:
        print(f"   box {a:4d} to {b:4d} px: {len(q):4d}  up {np.median(q[:, 1]):4.0f} px (half {np.percentile(q[:, 1], 25):.0f} to {np.percentile(q[:, 1], 75):.0f})   across {np.median(q[:, 2]):+.0f}")
