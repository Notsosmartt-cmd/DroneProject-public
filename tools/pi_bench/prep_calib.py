"""Letterbox calibration images to SxS (pad 114, as Ultralytics does) so ncnn2table sees what the model sees.
usage: prep_calib.py <src: folder of images or a video> <out_dir> <count> <size> [<size> ...]"""
import sys
from pathlib import Path

import cv2


def letterbox(img, s):
    h, w = img.shape[:2]
    r = min(s / h, s / w)
    nh, nw = round(h * r), round(w * r)
    img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR)
    top, left = (s - nh) // 2, (s - nw) // 2
    return cv2.copyMakeBorder(img, top, s - nh - top, left, s - nw - left, cv2.BORDER_CONSTANT, value=(114, 114, 114))


src, out, count, sizes = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), [int(s) for s in sys.argv[4:]]
frames = []
if src.is_dir():
    files = sorted(p for p in src.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    step = max(1, len(files) // count)
    frames = [cv2.imread(str(p)) for p in files[::step][:count]]
else:
    cap = cv2.VideoCapture(str(src))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = max(1, n // count)
    for i in range(0, n, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, f = cap.read()
        if ok:
            frames.append(f)
        if len(frames) >= count:
            break
for s in sizes:
    d = out / str(s)
    d.mkdir(parents=True, exist_ok=True)
    lines = []
    for i, f in enumerate(frames):
        p = d / f"{i:04d}.jpg"
        cv2.imwrite(str(p), letterbox(f, s), [cv2.IMWRITE_JPEG_QUALITY, 95])
        lines.append(p.as_posix())
    print(f"{len(lines)} images at {s} px in {d}")
