"""How much the detector loses when its weights are stored in fewer bits (weights only; everything else stays float).

    python -I tools/imx500/weight_bits.py [--weights yolo11n.pt] [--out FILE]

Each convolution's weights are rounded per output channel to the given number of bits, with the scale that gives the least
squared error; no retraining, no calibration, activations left alone. So this is the loss from the weights alone and a
rough guide to a converter's result, not the camera's own arithmetic. Scored on video test set 2 (the close follow, test
only), every fifth frame, the camera's way (the whole picture squeezed to 640): the share of frames in which a person box
matches the wearer's visible box (IoU 0.3), and the boxes that match nobody.
"""
import argparse
import copy
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
SR = ROOT / "sim" / "shirt_render"
sys.path.insert(0, str(SR))
VSET = SR / "synthetic_data" / "videotest_v2_2026-12-10_goal_follow"
ap = argparse.ArgumentParser()
ap.add_argument("--weights", default=str(ROOT / "sources/downloads/yolo/yolo11n.pt"))
ap.add_argument("--out", default=str(ROOT / "tools/audit/results/2026-12-12/weight_bits.json"))
ap.add_argument("--stride", type=int, default=5)
a = ap.parse_args()
from ultralytics import YOLO  # noqa: E402


def round_weights(w, bits):
    q = 2 ** (bits - 1) - 1
    f = w.flatten(1)
    top = f.abs().amax(1, keepdim=True).clamp(min=1e-9)
    best, err = None, None
    for k in np.linspace(0.3, 1.0, 29):
        s = top * k / q
        r = (f / s).round().clamp(-q - 1, q) * s
        e = ((r - f) ** 2).sum(1, keepdim=True)
        if best is None:
            best, err = r, e
        else:
            m = e < err
            best, err = torch.where(m, r, best), torch.where(m, e, err)
    return best.view_as(w)


def iou(p, q):
    w, h = min(p[2], q[2]) - max(p[0], q[0]), min(p[3], q[3]) - max(p[1], q[1])
    i = max(0, w) * max(0, h)
    return i / ((p[2] - p[0]) * (p[3] - p[1]) + (q[2] - q[0]) * (q[3] - q[1]) - i + 1e-9)


frames = []
for clip in sorted((VSET / "clips").iterdir()):
    tf = next((clip / n for n in ("truth.jsonl", "truth.json") if (clip / n).exists()), None)
    if tf is None:
        continue
    T = [json.loads(x) for x in tf.read_text().splitlines()] if tf.suffix == ".jsonl" else json.loads(tf.read_text())
    T = T["frames"] if isinstance(T, dict) else T
    for k, fr in enumerate(T):
        if k % a.stride:
            continue
        P = fr.get("people", fr.get("figures", []))
        t = next((p for p in P if p.get("target") or p.get("role") == "target" or p.get("is_target")), None)
        f = sorted((clip / "frames").glob("frame_*.png"))[k]
        frames.append((clip.name, f, t and t["box_visible"], [p["box_visible"] for p in P if p.get("box_visible")]))
print(len(frames), "frames;", sum(1 for f in frames if f[2]), "with the wearer in view", flush=True)
base = YOLO(a.weights).model.fuse().eval()
res = {}
for name, bits, edge in (("float", 0, 0), ("8 bit", 8, 8), ("6 bit", 6, 6), ("4 bit, first and last layers 8", 4, 8), ("4 bit", 4, 4),
                         ("3 bit, first and last layers 8", 3, 8), ("2 bit, first and last layers 8", 2, 8)):
    y = YOLO(a.weights)
    y.model = copy.deepcopy(base)
    if bits:
        C = [(n, m) for n, m in y.model.named_modules() if isinstance(m, torch.nn.Conv2d)]
        last = max(int(n.split(".")[1]) for n, _ in C)
        for n, m in C:
            ends = n.startswith("model.0.") or int(n.split(".")[1]) == last
            m.weight.data = round_weights(m.weight.data, edge if ends else bits)
    hit = {0.1: 0, 0.25: 0, 0.5: 0}
    n = false = 0
    for i in range(0, len(frames), 32):
        B = frames[i:i + 32]
        im = [cv2.imread(str(f[1])) for f in B]
        R = y.predict([cv2.resize(x, (640, 640)) for x in im], imgsz=640, conf=0.1, classes=[0], verbose=False, device=0)
        for (c, f, t, every), x, r in zip(B, im, R):
            sx, sy = x.shape[1] / 640, x.shape[0] / 640
            D = [((b[0] * sx, b[1] * sy, b[2] * sx, b[3] * sy), s) for b, s in zip(r.boxes.xyxy.tolist(), r.boxes.conf.tolist())]
            false += sum(1 for b, s in D if s >= 0.25 and all(iou(b, p) < 0.3 for p in every))
            if t:
                n += 1
                best = max((s for b, s in D if iou(b, t) >= 0.3), default=0)
                for k in hit:
                    hit[k] += best >= k
    res[name] = dict(found_01=round(100 * hit[0.1] / n, 1), found_025=round(100 * hit[0.25] / n, 1), found_05=round(100 * hit[0.5] / n, 1),
                     false_per_100=round(100 * false / len(frames), 1), frames=n)
    print(name, res[name], flush=True)
Path(a.out).write_text(json.dumps(res, indent=1))
