"""The box shift (node/src/vision/box_shift.hpp, problem D20) on the real recordings.   python -I tools/audit/box_shift_check.py ["TABLE"]
1. how far the drone's logged boxes are from the stock detector's on the same pictures, as flown and moved by the table, by size;
2. boxes whose feet are below the picture: how many end at its lower edge, so that the program takes them for cut off;
3. the shirt answers on the labelled crops (drone_scores.py's crops and rule): as flown, moved, right boxes.
The table's middle and upper values come from the follow (2026-12-20, the first); the second flight (pole) and the night are the check."""
import os
import sys

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "2")
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import box_shift_fit as fit

TABLE = sys.argv[1] if len(sys.argv) > 1 else "100:17,130:36,200:39,285:41,325:71"
T = np.array([[float(x) for x in p.split(":")] for p in TABLE.split(",")])
down = lambda h: np.interp(h, T[:, 0], T[:, 1])  # noqa: E731


def put(b):
    """as BoxShift::put, for a picture 1280 px tall"""
    d = down(b[3] - b[1])
    return [b[0], b[1] if b[1] <= 1 else min(b[1] + d, 1280), b[2], 1280 if b[3] + d >= 1268 else b[3] + d]


if __name__ == "__main__":
    print("table", TABLE, "\n\n1. the box's middle against the right one, px (minus: too high); half of the boxes between the two figures in brackets")
    for clip in ("follow", "pole", "flew5", "flew6", "nolift"):
        P = fit.pairs(clip)
        for a, b in ((0, 290), (290, 320), (320, 2000)):
            q = P[(P[:, 0] >= a) & (P[:, 0] < b)]
            if len(q) > 9:
                r, m = q[:, 1], q[:, 1] + down(q[:, 0])
                f = lambda v: f"{np.median(v):+4.0f} ({np.percentile(v, 25):+.0f} to {np.percentile(v, 75):+.0f})"  # noqa: E731
                print(f"   {a:4d} to {b:4d} px tall {len(q):5d}   as flown {f(r):20s} moved {f(m)}")
    print("\n2. feet below the picture (the right box ends at the lower edge)")
    for clip in ("follow", "pole"):
        L, V = fit.logged(clip), fit.truth(clip)
        off = {"follow": 46.83, "pole": 80.16}[clip]
        n = r = m = 0
        wrong_r = wrong_m = inside = 0
        for t, cx, cy, w, h in V:
            j = np.where((np.abs(L[:, 0] - t - off) < .05) & (np.abs(L[:, 1] - cx) < .15 * h))[0]
            if not len(j):
                continue
            j = j[np.argmin(np.abs(L[j, 1] - cx))]
            b = [0, L[j, 2] - L[j, 4] / 2, 0, L[j, 2] + L[j, 4] / 2]
            at, mv = b[3] >= 1277, put(b)[3] >= 1277
            if cy + h / 2 >= 1277:
                n, r, m = n + 1, r + at, m + mv
            elif cy + h / 2 < 1250:
                inside, wrong_r, wrong_m = inside + 1, wrong_r + at, wrong_m + mv
        print(f"   {clip}: {n} pictures, at the edge as flown {r}, moved {m}; feet well inside: {inside}, wrongly at the edge as flown {wrong_r}, moved {wrong_m}")
