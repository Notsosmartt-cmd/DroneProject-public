"""The shirt classifiers on the drone camera's own pictures (pool real_drone_2026-12-19_20, test only).   python -I tools/audit/drone_scores.py
Top answers at the drone's 128 px, the node's rule: the torso classifier's "target" counts from 200 px where the main one says can't tell.
1. every model on every crop, by light, view and who, with the boxes of the stock detector (right to 1 px);
2. the two daylight flights again with the boxes the drone used (its log, 35 to 70 px too high, problem D20), on the same people and pictures,
   beside the answers it gave in flight. The flight's clock is fitted to the video by the boxes' place across."""
import csv
import os
import sys
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "2")
import cv2
import numpy as np
import torch

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "sim/shirt_render"))
from effects import square  # noqa: E402
from ultralytics import YOLO  # noqa: E402

torch.set_num_threads(2)
cv2.setNumThreads(2)
D = REPO / "sources/downloads/real_drone_2026-12-19_20"
S = REPO / "sim/shirt_render/runs/audit/scoreboard"
R = [r for r in csv.DictReader(open(D / "labels.csv", encoding="utf-8")) if r["label"] != "no_person"]
for r in R:
    r["box"] = [float(r[k]) for k in ("x1", "y1", "x2", "y2")]
LOGS = {"follow": "field_2026-12-20_follow/run_20261219_211732_vision.csv", "pole": "field_2026-12-20_pole/run_20261219_213742_vision.csv"}


def flown():
    """For the crops of the two flights: the drone's own box for that person at that moment, and its answer."""
    for clip, log in LOGS.items():
        seen = []
        for v in csv.DictReader(open(REPO / "sim/flights/real" / log, encoding="utf-8")):
            for tr in filter(None, v["tracks"].split("|")):
                f = tr.split(":")
                if f[5] == "1":
                    cx, cy, w, h = map(float, f[1:5])
                    seen.append((float(v["rx_s"]), cx, cy, w, h, f[7:10]))
        t = np.array([s[0] for s in seen])
        mine = [r for r in R if r["clip"] == clip and r["who"] == "wearer" and float(r["height"]) > 100]

        def match(r, off):
            k = np.where(np.abs(t - float(r["t_s"]) - off) < .08)[0]
            x0, y0, x1, y1 = r["box"]
            c = [(abs(seen[j][1] - (x0 + x1) / 2) + abs(seen[j][4] - (y1 - y0)) * .5, j) for j in k]
            return min(c) if c else (None, None)
        best = min((np.median([400 if (m := match(r, off))[0] is None else min(m[0], 400) for r in mine]), off) for off in np.arange(0, t[-1] - 60, .05))
        n = 0
        for r in (r for r in R if r["clip"] == clip):
            e, j = match(r, best[1])
            if j is None or e > .5 * (r["box"][3] - r["box"][1]):
                continue
            _, cx, cy, w, h, a = seen[j]
            r["flown_box"], r["flown_up"] = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], (r["box"][1] + r["box"][3]) / 2 - cy
            if a and a[0] != "":
                r["flown_answer"] = ("target", "not_target", "cant_tell")[int(np.argmax([float(x) for x in a]))]
            n += 1
        print(f"{clip}: the video starts at {best[1]:.2f} s of the flight's clock, boxes agree within {best[0]:.0f} px; {n} crops have a box of the drone, {sum('flown_answer' in r and r['clip'] == clip for r in R)} an answer")


def cut(r, box):
    f = D / "frames" / r["clip"] / f"{r['frame']}.jpg"
    if f not in FR:
        FR.clear()
        FR[f] = cv2.imread(str(f))
    im, (x0, y0, x1, y1) = FR[f], [int(round(v)) for v in box]
    p = im[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
    return square(p) if p.size else np.full((8, 8, 3), 114, np.uint8)


FR, NAMES = {}, ("target", "cant_tell", "not_target")


def ask(w, X):
    m = YOLO(str(w))
    return np.array([m.names[int(q.probs.top1)] for i in range(0, len(X), 128) for q in m.predict(X[i:i + 128], imgsz=128, device=0, verbose=False)])


def pair(main, torso, h):
    return np.where((main == "cant_tell") & (h >= 200) & (torso == "target"), "target", main)


flown()
MODELS = [("today's: 3.2 run 1", "cls_v3.2_a_128/seed1/weights/best.pt")] + [(f"3.2 run {s}", f"cls_v3.2_a_128/seed{s}/weights/best.pt") for s in (2, 3, 4, 5)]
MODELS += [(f"3.7 run {s}, last 4 epochs averaged", f"cls_q_all_epd_128/seed{s}/weights/mean_last4.pt") for s in (3, 4, 5)] + [("3.7, five runs averaged", "cls_q_all_soup5_128/seed1/weights/best.pt")]
col = lambda k: np.array([r[k] for r in R])  # noqa: E731
H = np.array([r["box"][3] - r["box"][1] for r in R])
who, lab, view, clip = col("who"), col("label"), col("view"), col("clip")
light = np.array([{"bench": "indoors", "follow": "daylight", "pole": "daylight"}.get(c, "night") for c in clip])
whole = [cut(r, r["box"]) for r in R]
up = lambda b: [b[0], b[1] + .10 * (b[3] - b[1]), b[2], b[1] + .58 * (b[3] - b[1])]  # noqa: E731
torso = ask(S / "cls_torso2_128/seed3/weights/best.pt", [cut(r, up(r["box"])) for r in R])
W, sees = who == "wearer", lab == "target"
pc = lambda a, m: " / ".join(f"{100 * (a[m] == c).mean():3.0f}" for c in NAMES) if m.any() else "-"  # noqa: E731
GR = [("daylight: front", W & sees & (light == "daylight") & (view == "F")), ("daylight: side", W & sees & (light == "daylight") & (view == "S")), ("daylight: BACK", W & sees & (light == "daylight") & (view == "B")),
      ("  back, follow", W & sees & (clip == "follow") & (view == "B")), ("  back, pole", W & sees & (clip == "pole") & (view == "B")), ("  back, 200 px and taller", W & sees & (light == "daylight") & (view == "B") & (H >= 200)),
      ("indoors: front and side", W & sees & (light == "indoors") & (view != "B")), ("indoors: back", W & sees & (light == "indoors") & (view == "B")), ("night (all front)", W & sees & (light == "night")),
      ("the wearer, nothing to be read", W & ~sees), ("other people, daylight", (who == "other") & (lab == "not_target") & (light == "daylight")), ("other people, night", (who == "other") & (lab == "not_target") & (light == "night")),
      ("same person, white shirt, indoors", (who == "other") & (lab == "not_target") & (light == "indoors")), ("the shirt held in the hand", lab == "held")]
print("\n1. target / can't tell / NOT TARGET, % (pair with the torso classifier; boxes of the stock detector)")
print(f"{'':36s}" + "".join(f"{n[:22]:>24s}" for n, _ in MODELS[:1] + MODELS[5:]))
A = {n: ask(S / w, whole) for n, w in MODELS}
P = {n: pair(a, torso, H) for n, a in A.items()}
for g, m in GR:
    print(f"{g:34s}{m.sum():4d}" + "".join(f"{pc(P[n], m):>24s}" for n, _ in MODELS[:1] + MODELS[5:]))
b = W & sees & (light == "daylight") & (view == "B")
o = (who == "other") & (lab == "not_target") & (light == "daylight")
print("\nevery run, daylight back views refused, all daylight views refused, others called target:")
for n, _ in MODELS:
    d = W & sees & (light == "daylight")
    print(f"  {n:36s} {100 * (P[n][b] == 'not_target').mean():3.0f}%  {100 * (P[n][d] == 'not_target').mean():3.0f}%  {100 * (P[n][o] == 'target').mean():3.0f}%")
F = np.array(["flown_box" in r for r in R])
idx = np.where(F & W & sees & (light == "daylight"))[0]
print(f"\n2. boxes: the same {len(idx)} crops of the wearer in the two flights; the drone's boxes sit {np.median([R[i]['flown_up'] for i in idx]):.0f} px too high in the middle")
X = [cut(R[i], R[i]["flown_box"]) for i in idx]
hf = np.array([R[i]["flown_box"][3] - R[i]["flown_box"][1] for i in idx])
tf = ask(S / "cls_torso2_128/seed3/weights/best.pt", [cut(R[i], up(R[i]["flown_box"])) for i in idx])
said = np.array([R[i].get("flown_answer", "") for i in idx])
for n, w in MODELS[:1] + MODELS[5:]:
    pf, ps = pair(ask(S / w, X), tf, hf), P[n][idx]
    print(f"  {n}")
    for g, m in (("all", view[idx] != "?"), ("front", view[idx] == "F"), ("side", view[idx] == "S"), ("BACK", view[idx] == "B")):
        print(f"    {g:6s}{m.sum():4d}   right boxes {pc(ps, m)}   the drone's boxes {pc(pf, m)}" + (f"   said in flight ({(m & (said != '')).sum()}) {pc(said, m & (said != ''))}" if n.startswith("today") else ""))
# 3. the shift taken out again by problem D20's figures, learned on half of the follow: 41 px for a box under 270 px tall, 71 over 310, a line between
down = [np.interp(h, [270, 310], [41, 71]) for h in hf]
fixed = [[b[0], b[1] + d, b[2], b[3] + d] for b, d in ((R[i]["flown_box"], d) for i, d in zip(idx, down))]
if "--as-built" in sys.argv:        # the program's own correction instead (node/src/vision/box_shift.hpp), as box_shift_check.py has it
    sys.argv = sys.argv[:1]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from box_shift_check import TABLE, put
    print("shifted: as built, table", TABLE)
    fixed = [put(R[i]["flown_box"]) for i in idx]
X3, t3 = [cut(R[i], b) for i, b in zip(idx, fixed)], ask(S / "cls_torso2_128/seed3/weights/best.pt", [cut(R[i], up(b)) for i, b in zip(idx, fixed)])
grp = np.unique([f"{R[i]['clip']}{int(float(R[i]['t_s'])) // 5}" for i in idx], return_inverse=True)[1]
rng = np.random.default_rng(5)


def rng_of(a, b, m):
    """Change in refusals from a to b in points, its 95% range; pieces of 5 s drawn again, since neighbouring pictures are alike."""
    d, g = ((b == "not_target").astype(float) - (a == "not_target"))[m], grp[m]
    u = np.unique(g)
    by = {k: d[g == k] for k in u}
    z = [np.concatenate([by[k] for k in rng.choice(u, len(u))]).mean() for _ in range(4000)]
    return f"{100 * d.mean():+.0f} points ({100 * np.percentile(z, 2.5):+.0f} to {100 * np.percentile(z, 97.5):+.0f}; {len(u)} pieces of 5 s)"


print("\n3. NOT TARGET, %: the drone's boxes, the same shifted down by problem D20's figures, right boxes; change from the drone's to the shifted ones")
for n, w in MODELS[:1] + MODELS[5:]:
    a = ask(S / w, X)
    pf, p3, ps = pair(a, tf, hf), pair(ask(S / w, X3), t3, hf), P[n][idx]
    for g, m in (("all views", view[idx] != "?"), ("BACK", view[idx] == "B"), ("BACK, pole only", (view[idx] == "B") & (clip[idx] == "pole"))):
        print(f"  {n:36s}{g:16s}{m.sum():4d}  " + "  ".join(f"{100 * (q[m] == 'not_target').mean():3.0f}%" for q in (pf, p3, ps)) + "   " + rng_of(pf, p3, m))
    if n.startswith("today"):
        print(f"    the drone's boxes here against its answers in flight: {100 * (pf == said)[said != ''].mean():.0f}% the same; right boxes against the drone's boxes, back views: {rng_of(ps, pf, view[idx] == 'B')}")
with open(D / "work" / "answers.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "torso", *A])
    w.writerows([r["id"], torso[i], *(A[n][i] for n in A)] for i, r in enumerate(R))
