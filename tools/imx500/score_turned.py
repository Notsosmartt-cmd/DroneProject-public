"""Score a detector on sideways pictures, the way the mounted camera's chip is fed (test only).

    ~/venvs/imx/bin/python tools/imx500/score_turned.py OUT.json NAME=MODEL[:upright] [...] [--stride 5]      (in WSL)

MODEL is a .pt, or an export folder (..._imx_model: the 8-bit model, run on the PC's processor through Sony's quantizers,
2-3 s a picture). Video test set 2 (the close follow): each picture is cut to the mounted camera's tall 3:4 shape round the
wearer, turned 90 degrees clockwise as the sensor has it (":upright" leaves it) and squeezed to 640 by 640. Found: a person
box over the wearer's visible box (IoU 0.3). The clips' pictures are 1280 by 960, so the tall cut is enlarged by a third
to the camera's size; with --look they get a little less blur (0.7 px) for that reason. False: a box of score 0.25 or more over nobody (IoU under 0.2).
"""
import argparse
import json
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
V = ROOT / "sim/shirt_render/synthetic_data/videotest_v2_2026-12-10_goal_follow/clips"
ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("models", nargs="+")
ap.add_argument("--stride", type=int, default=5)
ap.add_argument("--look", type=float, help="pass each picture through the real camera's look first, at this gain (tools/camera_look.py)")
ap.add_argument("--frames", help="a JSON list of pictures instead: clip, img, box (the wearer), people (boxes)")
ap.add_argument("--real", action="store_true", help="the owner's real footage of 2026-12-03 instead (test only; phone pictures, reviewed boxes)")
a = ap.parse_args()
from ultralytics import YOLO  # noqa: E402

sys.path.insert(0, str(ROOT / "tools"))
from camera_look import look  # noqa: E402


def iou(p, q):
    i = max(0, min(p[2], q[2]) - max(p[0], q[0])) * max(0, min(p[3], q[3]) - max(p[1], q[1]))
    return i / ((p[2] - p[0]) * (p[3] - p[1]) + (q[2] - q[0]) * (q[3] - q[1]) - i + 1e-9)


frames = []
R = ROOT / "sources/downloads/target_shirt_2026-12-03"
for f in sorted(R.glob("labels/yolo/*.txt"))[:: max(1, a.stride)] if a.real else []:
    img = next(iter(R.glob(f"frames/*/*/{f.stem}.jpg")), None)
    if img is None:
        continue
    h, w = cv2.imread(str(img)).shape[:2]
    b = [[(float(v[1]) - float(v[3]) / 2) * w, (float(v[2]) - float(v[4]) / 2) * h, (float(v[1]) + float(v[3]) / 2) * w,
          (float(v[2]) + float(v[4]) / 2) * h] for v in (ln.split() for ln in f.read_text().splitlines())]
    frames.append(("real" if b else "real, nobody", img, b[0] if b else None, b))
for q in json.loads((ROOT / a.frames).read_text()) if a.frames else []:
    frames.append((q["clip"], ROOT / q["img"], q["box"], q["people"]))
for k in sorted(V.iterdir()) if not a.real and not a.frames else []:
    for i, f in enumerate(json.loads((k / "truth.json").read_text())["frames"]):
        t = next((p for p in f["people"] if p.get("target") and p.get("box_visible")), None)
        if i % a.stride == 0 and t:
            frames.append((k.name, k / "frames" / f"frame_{i:05d}.png", t["box_visible"], [p["box_visible"] for p in f["people"] if p.get("box_visible")]))
res = json.loads(Path(a.out).read_text()) if Path(a.out).exists() else {}
for spec in a.models:
    name, path = spec.split("=", 1)
    upright = path.endswith(":upright")
    path = path.removesuffix(":upright")
    y = YOLO(path, task="detect")
    hit, n, false, low, empty = {}, {}, 0, {}, 0
    for c, f, box, people in frames:
        x = cv2.imread(str(f))
        h, w = x.shape[:2]
        box = box or [w * 0.4, h * 0.4, w * 0.6, h * 0.6]
        # the mounted camera's tall 3:4 shape, round the wearer, at its own size (960 by 1280)
        cw, ch = (h * 3 // 4, h) if w * 4 > h * 3 else (w, w * 4 // 3)
        x0 = int(min(max(0, (box[0] + box[2]) / 2 - cw / 2), w - cw))
        y0 = int(min(max(0, (box[1] + box[3]) / 2 - ch / 2), h - ch))
        v = cv2.resize(x[y0:y0 + ch, x0:x0 + cw], (960, 1280), interpolation=cv2.INTER_AREA if cw > 960 else cv2.INTER_LINEAR)
        if a.look:
            v = look(v, a.look, soft=0.7 if cw < 960 else 0.88, seed=len(n) + sum(n.values()))
        if not upright:
            v = cv2.rotate(v, cv2.ROTATE_90_CLOCKWISE)
        r = y.predict(cv2.resize(v, (640, 640)), imgsz=640, conf=0.1, classes=[0], verbose=False)[0]
        d = []
        for (x1, y1, x2, y2), s in zip(r.boxes.xyxy.tolist(), r.boxes.conf.tolist()):
            if not upright:
                x1, y1, x2, y2 = y1, 640 - x2, y2, 640 - x1
            d.append(((x1 * cw / 640 + x0, y1 * ch / 640 + y0, x2 * cw / 640 + x0, y2 * ch / 640 + y0), s))
        if not people:
            empty += 1
            false += sum(1 for _, s in d if s >= 0.25)
            continue
        t = [max(box[0], x0), max(box[1], y0), min(box[2], x0 + cw), min(box[3], y0 + ch)]
        best = max((s for q, s in d if iou(q, t) >= 0.3), default=0)
        n[c] = n.get(c, 0) + 1
        hit[c] = hit.get(c, 0) + (best >= 0.25)
        low[c] = low.get(c, 0) + (best >= 0.1)
        false += sum(1 for q, s in d if s >= 0.25 and all(iou(q, p) < 0.2 for p in people))
    N = sum(n.values())
    res[name] = dict(model=path, picture=("upright" if upright else "sideways") + (f", camera look at gain {a.look:g}" if a.look else "") + (", real footage" if a.real else ""), frames=N, found=round(100 * sum(hit.values()) / N, 1),
                     found_at_01=round(100 * sum(low.values()) / N, 1), false_per_100=round(100 * false / (N + empty), 1), nobody_in=empty,
                     clips={c: round(100 * hit[c] / n[c]) for c in n})
    print(name, {k: v for k, v in res[name].items() if k != "model"}, flush=True)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1))
