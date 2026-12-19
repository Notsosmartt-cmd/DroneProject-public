"""Real misses of the wearer by view and pose (finding 262).   python tools/audit/real_view_pose.py
Labels: sources/downloads/real_2026-12-12/view_pose.csv (by eye, 2026-12-19, rules beside it; test labels only). Found: over the cut-off that
lets 2% of the real others through, averaged models of versions 3.2, 3.6 and 3.7 at 192 px, the main classifier alone. Then the drone's pair
(version 3.2 run 1 with each torso classifier, top answers, the node's rule), and what the training crops of version 3.7's set hold."""
import csv
import glob
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv  # noqa: E402

S = str(cv.REPO / "sim/shirt_render/runs/audit/scoreboard") + "/"
f = "sources/downloads/real_2026-12-12/crops"
paths, kind, _ = cv.crops(f)
rows = [r for r in csv.DictReader(open(cv.REPO / f / "index.csv", encoding="utf-8")) if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell")]
L = {r["file"]: r for r in csv.DictReader(open(cv.REPO / "sources/downloads/real_2026-12-12/view_pose.csv", encoding="utf-8"))}
W, O = kind == 1, kind == 0
iw = np.where(W)[0]
lab = [L[rows[i]["file"]] for i in iw]
view, pose, heart, part = (np.array([x[k] for x in lab]) for k in ("view", "pose", "heart", "part"))
ht = np.array([float(rows[i]["height"]) for i in iw])
over = np.array([float(rows[i]["overlap"] or 0) > .2 for i in iw])


def found(name):
    Z = [np.load(f"{S}{name}/answers_seed{i}.npz")["real 12-12"] for i in range(1, 6)]
    return np.mean([z > np.sort(z[O])[::-1][int(.02 * O.sum())] for z in Z], 0)[iw]


F = {"3.2": found("cls_p_base_soup4_192"), "3.6": found("cls_p_all_soup4_192"), "3.7": found("cls_q_all_soup4_192")}
miss37 = 1 - F["3.7"]


def line(name, m):
    return f"  {name:34s} {m.sum():4d} crops | found " + " ".join(f"{v} {100 * F[v][m].mean():3.0f}%" for v in F) + f" | of version 3.7's misses {100 * miss37[m].sum() / miss37.sum():3.0f}%"


print(f"{len(iw)} real crops of the wearer; version 3.7 misses {miss37.sum():.0f} of them")
VN, PN = {"F": "front", "S": "side", "B": "back", "U": "view not to be told"}, {"U": "upright", "B": "bent over", "L": "low (crouch, sit)", "C": "on or climbing something"}
print("by view:")
for k, n in VN.items():
    print(line(n, view == k))
print("by pose:")
for k, n in PN.items():
    print(line(n, pose == k))
print(line("not upright, all", pose != "U"))
print("by what is in the crop:")
print(line("the heart in view", heart == "y"))
print(line("the heart not in view", heart == "n"))
print(line("less than half the body", part == "y"))
print(line("somebody over 20% of the box", over))
print("the heart not in view, by view and size (px):")
for k in "SB":
    for a, b in ((0, 150), (150, 400), (400, 9999)):
        print(line(f"{VN[k]}, {a}-{b}", (heart == "n") & (view == k) & (ht >= a) & (ht < b)))
print("upright, whole body, nobody over the box, by view:")
plain = (pose == "U") & (part == "n") & ~over
for k in "FSB":
    print(line(VN[k], plain & (view == k)))
print(line("everything else", ~plain))

if "--pair" in sys.argv:
    import cv2
    from ultralytics import YOLO
    sys.path.insert(0, str(cv.REPO / "sim/shirt_render"))
    from effects import square

    def ask(w, ims):
        m = YOLO(str(w))
        o = []
        for i in range(0, len(ims), 128):
            o += [m.names[int(r.probs.top1)] for r in m.predict(ims[i:i + 128], imgsz=128, device=0, verbose=False)]
        return np.array(o)
    ims = [cv2.imread(str(paths[i])) for i in iw]
    whole = [square(im) for im in ims]
    torso = [square(im[int(round(.10 * im.shape[0])):int(round(.58 * im.shape[0]))]) for im in ims]
    a = ask(S + "cls_v3.2_a_128/seed1/weights/best.pt", whole)
    big = ht >= 200
    print("\nthe drone's pair, top answers (today's main classifier; the torso classifier answers from 200 px where the main one can't tell): called target")
    for t, name in (("cls_torso1_128/seed1", "old torso classifier"), ("cls_torso2_128/seed3", "new torso classifier")):
        b = ask(S + t + "/weights/best.pt", torso)
        P = (a == "target") | ((a == "cant_tell") & (b == "target") & big)
        print(f"  {name}: all {100 * P.mean():.0f}% | " + "; ".join(f"{VN[k]} {100 * P[view == k].mean():.0f}% ({100 * P[(view == k) & big].mean():.0f}% from 200 px, {100 * P[(view == k) & ~big].mean():.0f}% under)" for k in "FSB")
              + f" | not upright {100 * P[pose != 'U'].mean():.0f}% | main alone {100 * (a == 'target').mean():.0f}%, back {100 * (a == 'target')[view == 'B'].mean():.0f}%")

print("\nwhat version 3.7's training set holds (wearer's crops; view from the true heading: front under 60 degrees, back from 120):")
SR = cv.REPO / "sim/shirt_render/synthetic_data"
T = Counter()
for pool, batch in (("v3.2_2026-12-08_camera_grid", "a"), ("v3.6.2_2026-12-16_one_job_a_still", "first"), ("v3.7_2026-12-18_every_side_and_follow", "first")):
    for r in csv.DictReader(open(SR / pool / "batches" / batch / "crops/index.csv", encoding="utf-8")):
        if r["file"] and r["split"] == "train" and r["target"] == "True" and r["label"] in ("target", "cant_tell", "not_target"):
            h = abs(float(r["heading_to_camera_deg"]))
            v = "F" if h < 60 else "B" if h >= 120 else "S"
            low = r.get("state", "") not in ("", "walk", "stand", "idle")
            T[v, r["label"]] += 1
            T["pose", low, r["label"]] += 1
            T["states", r.get("state", "")] += 1
tot = sum(T[v, "target"] for v in "FSB")
for v in "FSB":
    n = T[v, "target"] + T[v, "cant_tell"] + T[v, "not_target"]
    print(f"  {VN[v]:6s} {n:5d} crops of the wearer: labelled target {T[v, 'target']:5d} ({100 * T[v, 'target'] / max(n, 1):.0f}%), can't tell {T[v, 'cant_tell']:5d} | share of all target crops {100 * T[v, 'target'] / tot:.0f}%; real crops: {100 * (view == v).mean():.0f}%")
print("  states of the wearer in training:", dict(Counter({k[1]: n for k, n in T.items() if k[0] == "states"}).most_common(12)))
