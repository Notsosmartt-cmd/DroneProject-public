"""How long the shirt answers last on the real clips (findings 262 and 266).   python -I tools/audit/real_answer_runs.py [NAME]
The node's replay of the clips (real_chain_models.sh; NAME now_torso2: today's pair) logs an answer for each track in each picture, ten a
second. At each labelled second the wearer's track is the one whose middle lies in their box; its pictures from half a second before to half
a second after belong to it. Printed: the shares by view, and how likely a refusal is still (or again) one some time later on the same
track. The clips only test: the numbers stress the follow in the fast simulator (FAST_REAL, FAST_STAY), nothing is tuned on them."""
import csv
import glob
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RL, LAB = ROOT / "sources/downloads/real_lock", ROOT / "sources/downloads/real_2026-12-12"


def to_video(b, clip):
    """a labelled box (source pixels, upright) in the padded video, as in real_lock_score.py (which cannot be imported: it runs)"""
    k = 1 / 3 if clip == "IMG_2646" else 2 / 3
    ox, oy = (0, 120) if clip in ("IMG_2642", "IMG_2643") else (120, 0)
    return b[0] * k + ox, b[1] * k + oy, b[2] * k + ox, b[3] * k + oy


NAME = sys.argv[1] if len(sys.argv) > 1 else "now_torso2"
view = {}
for r in csv.DictReader(open(LAB / "view_pose.csv", encoding="utf-8")):
    v, s, _ = r["file"].rsplit("_", 2)
    view[v, int(s)] = r["view"]
box = {(r["video"], int(r["second"])): [float(r[k]) for k in ("x1", "y1", "x2", "y2")] for r in csv.DictReader(open(LAB / "labels.csv")) if r["who"] == "wearer"}
S, secs = {}, defaultdict(int)                                       # (clip, track) -> {picture: (answer, view, height)}
for clip in sorted({c for c, _ in box}):
    f = glob.glob(str(RL / "models" / NAME / "x" / clip / "*_vision.csv"))
    if not f:
        continue
    rows = {int(r["seq"]): {x.split(":")[0]: x.split(":") for x in r["tracks"].split("|") if x} for r in csv.DictReader(open(f[0]))}
    for (c, s), q in box.items():
        if c != clip or s * 10 not in rows or (clip == "IMG_2642" and s < 4):
            continue
        X = to_video(q, clip)
        on = [i for i, t in rows[s * 10].items() if X[0] <= float(t[1]) <= X[2] and X[1] <= float(t[2]) <= X[3] and abs(float(t[4]) - (X[3] - X[1])) < .35 * (X[3] - X[1])]
        if len(on) != 1:
            continue
        secs[clip] += 1
        for p in range(s * 10 - 5, s * 10 + 5):
            t = rows.get(p, {}).get(on[0])
            if t and t[5] == "1" and len(t) > 9:
                a = [float(x) for x in t[7:10]]
                if sum(a) > .5:
                    S.setdefault((clip, on[0]), {})[p] = ("tnc"[a.index(max(a))], view.get((clip, s), "?"), float(t[4]))
print(NAME, "seconds with the wearer's own track:", dict(secs), "tracks:", len(S), "pictures:", sum(map(len, S.values())))
for v in "FSB?":
    for big in (True, False):
        A = [a for T in S.values() for a, w, h in T.values() if w == v and (h >= 200) == big]
        if A:
            print(f"  view {v} {'200 px and taller' if big else 'under 200 px     '} {len(A):5d} pictures: target {A.count('t') / len(A):4.0%}, can't tell {A.count('c') / len(A):4.0%}, not target {A.count('n') / len(A):4.0%}")
print("later by, s:   refused again when refused | refused when not | target again when target   (same track, the same view at both)")
for lag in (1, 2, 5, 10, 20, 30, 50, 100):
    P = [(T[p][0], T[p + lag][0]) for T in S.values() for p in T if p + lag in T and T[p][1] == T[p + lag][1]]
    n, o, t = [b for a, b in P if a == "n"], [b for a, b in P if a != "n"], [b for a, b in P if a == "t"]
    if n and o and t:
        print(f"  {lag / 10:4.1f}   {n.count('n') / len(n):4.0%} of {len(n):4d} | {o.count('n') / len(o):4.0%} of {len(o):4d} | {t.count('t') / len(t):4.0%}")
R = []                                                               # whole runs of refusals, a gap in the pictures ends one
for T in S.values():
    k, last = 0, None
    for p in sorted(T):
        if T[p][0] == "n" and (k == 0 or p == last + 1):
            k += 1
        else:
            R += [k] if k else []
            k = int(T[p][0] == "n")
        last = p
    R += [k] if k else []
R.sort()
if R:
    print(f"runs of refusals: {len(R)}, middle {R[len(R) // 2] / 10:.1f} s, mean {sum(R) / len(R) / 10:.1f} s, longest {R[-1] / 10:.1f} s; of the refused pictures, in runs of 1 s and more {sum(r for r in R if r >= 10) / sum(R):.0%}, 3 s and more {sum(r for r in R if r >= 30) / sum(R):.0%}")
