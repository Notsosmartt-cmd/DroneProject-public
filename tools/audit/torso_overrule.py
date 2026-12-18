"""Does the node's torso model answer for a shirt model that can't tell (problem D18, finding 243)?   python tools/audit/torso_overrule.py
On the real clips of 2026-12-12 (a reference only: nothing is picked or tuned on it), processor only. Reads the node's logs in
sources/downloads/real_lock/models/NAME/x (tools/audit/real_chain_models.sh). Prints, one labelled frame a second:
 1. for each model, how often the node's answer is "target" on the wearer and on others, by height, and how much of the time locked on
    others falls in the stretches with one person in a patterned fleece (PLACES below, looked at by eye: the only other person there);
 2. the shirt models and the torso model asked by themselves on that person's crops and on the wearer's, 200 px and taller;
 3. the real photos, run by run: the wearer found when 2% of other people are let through (plain counts, no resampling)."""
import csv
import glob
import os
import sys
from collections import defaultdict
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
import cv2
import numpy as np
import torch

torch.set_num_threads(4)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_versions as cv  # noqa: E402
from ultralytics import YOLO  # noqa: E402

R = Path(__file__).resolve().parents[2]
RL, LAB, SB = R / "sources/downloads/real_lock", R / "sources/downloads/real_2026-12-12", R / "sim/shirt_render/runs/audit/scoreboard"
PLACES = {"IMG_2642": (200, 460), "IMG_2643": (90, 110)}
MIN_H, TOP, BOTTOM = 200, .10, .58          # node/config/sim.conf classifier_torso_min_h; pipeline.cpp torso_top_, torso_bottom_
TORSO = SB / "cls_torso1_128/seed1/weights/best.pt"
CHAIN = [n for n in ("now_v37", "v32_s2", "v32_s3", "v32_s4", "v32_s5", "v37_s1", "v37_s2", "v37_s3", "v37_s4", "v37_s5") if all((RL / "models" / n / "x" / c / "run.done").exists() for c in ("IMG_2575", "IMG_2642", "IMG_2643", "IMG_2645", "IMG_2646", "IMG_2647", "IMG_2648"))]

boxes = defaultdict(list)
for r in csv.DictReader(open(LAB / "labels.csv", newline="")):
    if r["label"] != "no_person":
        k = 1 / 3 if r["video"] == "IMG_2646" else 2 / 3
        ox, oy = (0, 120) if r["video"] in PLACES else (120, 0)          # as real_lock_score.py
        b = [float(r[q]) * k + o for q, o in (("x1", ox), ("y1", oy), ("x2", ox), ("y2", oy))]
        boxes[r["video"], int(r["second"])].append((r["who"], b))


def load(name):
    """{(clip, second, track): (who, (x, y, w, h), p(target), locked on it)} for every track in view in a labelled box"""
    out = {}
    for c in sorted({k[0] for k in boxes}):
        for r in csv.DictReader(open(glob.glob(str(RL / "models" / name / "x" / c / "*_vision.csv"))[0], newline="")):
            if not r.get("tracks") or int(r["seq"]) % 10 or (c == "IMG_2642" and int(r["seq"]) < 40):
                continue
            s = int(r["seq"]) // 10
            for t in (x.split(":") for x in r["tracks"].split("|")):
                if len(t) < 10 or t[5] != "1":
                    continue
                x, y, w, h = map(float, t[1:5])
                who = {a for a, q in boxes[c, s] if q[0] <= x <= q[2] and q[1] <= y <= q[3]}
                if who:
                    out[c, s, t[0]] = ("wearer" if who & {"wearer", "both"} else "other", (x, y, w, h), float(t[7]), t[0] == r["locked_id"])
    return out


def fleece(k, x):
    return x[0] == "other" and k[0] in PLACES and PLACES[k[0]][0] <= k[1] < PLACES[k[0]][1] and x[1][3] >= MIN_H


def cut(k, box, top=0., bottom=1.):
    c, s, _ = k
    v = VID.setdefault(c, cv2.VideoCapture(str(RL / "videos" / f"{c}.avi")))
    v.set(cv2.CAP_PROP_POS_FRAMES, s * 10)
    p, (x, y, w, h) = v.read()[1], box
    a = p[max(0, int(y - h / 2 + top * h)):int(y - h / 2 + bottom * h), max(0, int(x - w / 2)):int(x + w / 2)]
    n = max(a.shape[:2])
    q = np.full((n, n, 3), 114, np.uint8)
    j, i = (n - a.shape[0]) // 2, (n - a.shape[1]) // 2
    q[j:j + a.shape[0], i:i + a.shape[1]] = a
    return cv2.resize(q, (256, 256), interpolation=cv2.INTER_AREA)


def ask(weights, ims):
    m = YOLO(str(weights), task="classify")
    return np.array([m.names[int(x.probs.top1)] for x in m.predict(ims, imgsz=128, device="cpu", verbose=False)])


VID, D = {}, {n: load(n) for n in CHAIN}
print("1. the node's own answers, a labelled second each")
for n, d in D.items():
    o = [(k, x) for k, x in d.items() if x[0] == "other"]
    w = [x for x in d.values() if x[0] == "wearer"]
    big, small = [x[2] > .5 for _, x in o if x[1][3] >= MIN_H], [x[2] > .5 for _, x in o if x[1][3] < MIN_H]
    lock = [fleece(k, x) for k, x in o if x[3]]
    print(f"  {n:8s} target on the wearer {np.mean([x[2] > .5 for x in w]):4.0%} of {len(w)}; on others {np.mean([x[2] > .5 for _, x in o]):5.1%} of {len(o)} "
          f"(200 px and taller {np.mean(big):5.1%} of {len(big)}, smaller {np.mean(small):4.1%}); locked on others {len(lock)} s, {sum(lock)} of them the fleece")

d = D["now_v37"]
F, W = [(k, x[1]) for k, x in d.items() if fleece(k, x)], [(k, x[1]) for k, x in d.items() if x[0] == "wearer" and x[1][3] >= MIN_H]
whole = {n: [cut(k, b) for k, b in v] for n, v in (("fleece", F), ("wearer", W))}
torso = {n: ask(TORSO, [cut(k, b, TOP, BOTTOM) for k, b in v]) for n, v in (("fleece", F), ("wearer", W))}
print(f"2. asked by themselves, 200 px and taller: the fleece {len(F)} crops, the wearer {len(W)}")
print("  torso model alone: " + "; ".join(f"{n}: target {np.mean(a == 'target'):.0%}, can't tell {np.mean(a == 'cant_tell'):.0%}" for n, a in torso.items()))
for e in ("cls_v3.2_a_128", "cls_q_all_128"):
    for s in range(1, 6):
        t = []
        for n in whole:
            a = ask(SB / e / f"seed{s}/weights/best.pt", whole[n])
            t.append(f"{n}: target {np.mean(a == 'target'):.0%}, can't tell {np.mean(a == 'cant_tell'):.0%}, with the torso's word {np.mean((a == 'target') | ((a == 'cant_tell') & (torso[n] == 'target'))):.0%}")
        print(f"  {e} run {s}: " + " | ".join(t), flush=True)

print("3. real photos, each run by itself: the wearer found at 2% of others let through")
_, kind, _ = cv.crops("sources/downloads/real_2026-12-12/crops")
for e in ("cls_p_base_192", "cls_p_all_192", "cls_q_all_192", "cls_v3.2_a_128", "cls_q_all_128"):
    v = []
    for i in range(1, 6):
        z = np.load(SB / e / f"answers_seed{i}.npz")["real 12-12"]
        v.append(round(100 * np.mean(z[kind == 1] > np.sort(z[kind == 0])[::-1][int(.02 * (kind == 0).sum())])))
    print(f"  {e:16s} {v} mean {np.mean(v):.0f}, apart {max(v) - min(v)}")
