"""How often a main classifier refuses the wearer outright on the real crops, by view (finding 267).   python tools/audit/real_refusals.py
Top answers as the node takes them (128 px), the pair with the new torso classifier (it answers from 200 px where the main one says can't
tell), and how often a real stranger is called target. The other session's fast simulator showed that "can't tell" from behind costs the
follow nothing and "not target" does (their finding 266). Test labels only; nothing is picked or tuned here."""
import csv
import os
import sys

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "2")
import cv2
import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv  # noqa: E402
sys.path.insert(0, str(cv.REPO / "sim/shirt_render"))
from effects import square  # noqa: E402
from ultralytics import YOLO  # noqa: E402

torch.set_num_threads(2)
cv2.setNumThreads(1)
S = str(cv.REPO / "sim/shirt_render/runs/audit/scoreboard") + "/"
f = "sources/downloads/real_2026-12-12/crops"
paths, kind, _ = cv.crops(f)
rows = [r for r in csv.DictReader(open(cv.REPO / f / "index.csv", encoding="utf-8")) if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell")]
L = {r["file"]: r for r in csv.DictReader(open(cv.REPO / "sources/downloads/real_2026-12-12/view_pose.csv", encoding="utf-8"))}
use = np.where(kind >= 0)[0]
W = kind[use] == 1
view = np.array([L[rows[i]["file"]]["view"] if kind[i] == 1 else "" for i in use])
big = np.array([float(rows[i]["height"]) >= 200 for i in use])
ims = [cv2.imread(str(paths[i])) for i in use]
whole = [square(im) for im in ims]
torso = [square(im[int(round(.10 * im.shape[0])):int(round(.58 * im.shape[0]))]) for im in ims]


def ask(w, X):
    m = YOLO(str(w))
    o = []
    for i in range(0, len(X), 128):
        o += [m.names[int(r.probs.top1)] for r in m.predict(X[i:i + 128], imgsz=128, device=0, verbose=False)]
    return np.array(o)


t = ask(S + "cls_torso2_128/seed3/weights/best.pt", torso)
M = [("today's: version 3.2 run 1", "cls_v3.2_a_128/seed1/weights/best.pt")]
M += [(f"version 3.2 run {s}", f"cls_v3.2_a_128/seed{s}/weights/best.pt") for s in (2, 3, 4, 5)]
M += [(f"version 3.7 run {s}, kept by validation", f"cls_q_all_epd_128/seed{s}/weights/best.pt") for s in (1, 2, 3, 4, 5)]
M += [(f"version 3.7 run {s}, last 4 epochs averaged", f"cls_q_all_epd_128/seed{s}/weights/mean_last4.pt") for s in (3, 4, 5)]
M += [("version 3.7, five runs averaged", "cls_q_all_soup5_128/seed1/weights/best.pt")]
print(f"real crops: the wearer {W.sum()} (back views {(view == 'B').sum()}, {((view == 'B') & big).sum()} of them 200 px and taller), strangers {(~W).sum()}")
print(f"{'main classifier (128 px), with the new torso classifier':46s} | back views: target, can't tell, REFUSED | front and side refused | all the wearer's refused | strangers called target")
for name, w in M:
    if not os.path.exists(S + w):
        continue
    a = ask(S + w, whole)
    p = np.where((a == "cant_tell") & big & (t == "target"), "target", a)
    b = view == "B"
    fs = (view == "F") | (view == "S")
    print(f"{name:46s} | {100 * (p[b] == 'target').mean():3.0f}% {100 * (p[b] == 'cant_tell').mean():3.0f}% {100 * (p[b] == 'not_target').mean():3.0f}% | {100 * (p[fs] == 'not_target').mean():3.0f}% | {100 * (p[W] == 'not_target').mean():3.0f}% | {100 * (p[~W] == 'target').mean():4.1f}%", flush=True)
