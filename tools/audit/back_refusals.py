"""Where the wearer's back is refused ("not target"): rendered against real, by size; the rendered ones also by camera angle, state and light (2026-12-20).   python -I tools/audit/back_refusals.py
Top answers at the drone's 128 px, the main classifier alone. Rendered: every crop of the wearer seen from behind (120 degrees and more) in the
test batches of versions 3.6.2 and 3.7, whatever its label. Real: the crops labelled back view in view_pose.csv. Test labels only."""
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
from ultralytics import YOLO  # noqa: E402

torch.set_num_threads(2)
cv2.setNumThreads(1)
S = str(cv.REPO / "sim/shirt_render/runs/audit/scoreboard") + "/"
M = [("today's: version 3.2 run 1", "cls_v3.2_a_128/seed1/weights/best.pt"), ("version 3.7 run 3, last 4 epochs averaged", "cls_q_all_epd_128/seed3/weights/mean_last4.pt"),
     ("version 3.7, five runs averaged", "cls_q_all_soup5_128/seed1/weights/best.pt")]
G, EXTRA = [], []      # (group, path, size, label); for the rendered ones: degrees the camera looks down on the chest, state, light
for k in ("module test", "module test 3.7"):
    d = cv.REPO / cv.RULES["module_tests"][k]
    for r in csv.DictReader(open(d / "index.csv", encoding="utf-8")):
        if r["file"] and r["split"] == "test" and r["target"] == "True" and abs(float(r["heading_to_camera_deg"])) >= 120:
            G.append(("rendered", d / "test" / r["label"] / r["file"], float(r["side_px"]), r["label"]))
            EXTRA.append((np.degrees(np.arcsin(np.clip((float(r["camera_height_m"]) - 1.0) / max(float(r["distance_m"]), .1), -1, 1))), r["state"], r["light"]))
f = "sources/downloads/real_2026-12-12/crops"
paths, kind, _ = cv.crops(f)
rows = [r for r in csv.DictReader(open(cv.REPO / f / "index.csv", encoding="utf-8")) if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell")]
L = {r["file"]: r for r in csv.DictReader(open(cv.REPO / "sources/downloads/real_2026-12-12/view_pose.csv", encoding="utf-8"))}
place = {"IMG_2642": "park", "IMG_2643": "playground", "IMG_2645": "parking lot at dusk"}
for i, r in enumerate(rows):
    if kind[i] == 1 and L[r["file"]]["view"] == "B":
        G.append(("real", paths[i], float(r["height"]), place.get(r["video"], "mall")))
grp, size, lab = np.array([g[0] for g in G]), np.array([g[2] for g in G]), np.array([g[3] for g in G])
ims = [cv2.imread(str(g[1])) for g in G]
for name, w in M:
    m = YOLO(S + w)
    a = np.array([m.names[int(r.probs.top1)] for i in range(0, len(ims), 128) for r in m.predict(ims[i:i + 128], imgsz=128, device=0, verbose=False)])
    print(f"\n{name}: the wearer from behind answered target / can't tell / NOT TARGET")

    def line(what, sel):
        print(f"  {what:44s} {int(sel.sum()):4d} crops  " + " / ".join(f"{100 * (a[sel] == c).mean():3.0f}%" for c in ("target", "cant_tell", "not_target")) if sel.any() else f"  {what}: none")
    for g in ("rendered", "real"):
        for lo, hi in ((0, 100), (100, 200), (200, 550), (550, 99999)):
            line(f"{g}, {lo} to {hi} px", (grp == g) & (size >= lo) & (size < hi))
    line("rendered, labelled target", (grp == "rendered") & (lab == "target"))
    line("rendered, labelled can't tell", (grp == "rendered") & (lab == "cant_tell"))
    for p in ("park", "playground", "parking lot at dusk", "mall"):
        line(f"real, {p}", (grp == "real") & (lab == p))
    n = len(EXTRA)
    down, state, light = (np.array([e[k] for e in EXTRA] + [None] * (len(G) - n), dtype=object) for k in range(3))
    big = (grp == "rendered") & (size >= 200)
    for lo, hi in ((-90, 10), (10, 25), (25, 90)):
        line(f"rendered 200 px+, camera {lo} to {hi} deg down", big & np.array([e is not None and lo <= e < hi for e in down]))
    for v in ("walk", "stand", "turn"):
        line(f"rendered 200 px+, {v}", big & (state == v))
    for v in ("sun", "low_sun", "overcast"):
        line(f"rendered 200 px+, {v}", big & (light == v))
