"""How far the chip's boxes sit too high, by the height of the box (problem D20).   python -I tools/audit/box_shift_fit.py
The drone's own boxes in its flight logs against the stock detector on the same pictures (recordings of 2026-12-19 and 2026-12-20). The time
between log and video is fitted per recording by the boxes' place across. Boxes touching the picture's top or bottom are left out."""
import csv
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
F = REPO / "sim/flights/real"
D = REPO / "sources/downloads/real_drone_2026-12-19_20/work"
LOG = {"follow": "field_2026-12-20_follow/run_20261219_211732", "pole": "field_2026-12-20_pole/run_20261219_213742", "bench": "bench_2026-12-19_shirt/run_20261219_142215",
       "flew5": "field_2026-12-19_flew/run_20261219_175151", "flew6": "field_2026-12-19_flew/run_20261219_175151", "nolift": "field_2026-12-19_nolift/run_20261219_173443"}
BOX = list(csv.DictReader(open(D / "boxes.csv", encoding="utf-8")))


def logged(clip):
    out = []
    for v in csv.DictReader(open(F / (LOG[clip] + "_vision.csv"), encoding="utf-8")):
        for tr in filter(None, v["tracks"].split("|")):
            f = tr.split(":")
            if f[5] == "1":
                out.append((float(v["rx_s"]), *map(float, f[1:5])))
    return np.array(out)


def truth(clip):
    """time in the video, centre x, centre y, width, height of the stock detector"""
    z = F / {"follow": "field_2026-12-20_follow", "pole": "field_2026-12-20_pole"}.get(clip, "none") / "video_measured.npz"
    if z.exists():
        z = np.load(z)
        t, b = z["pts"] - z["pts"][0], z["box"]
        n = min(len(t), len(b))
        t, b = t[:n], b[:n]
        k = np.isfinite(b[:, 0])
        t, b = t[k], b[k]
    else:
        r = [r for r in BOX if r["clip"] == clip and float(r["conf"]) > .5]
        t, b = np.array([float(x["t_s"]) for x in r]), np.array([[float(x[k]) for k in ("x1", "y1", "x2", "y2")] for x in r])
    return np.c_[t, (b[:, 0] + b[:, 2]) / 2, (b[:, 1] + b[:, 3]) / 2, b[:, 2] - b[:, 0], b[:, 3] - b[:, 1]]


def pairs(clip):
    L, T = logged(clip), truth(clip)

    def at(off):
        j = np.searchsorted(L[:, 0], T[:, 0] + off)
        best, e = np.full(len(T), -1), np.full(len(T), 1e9)
        for d in range(-4, 5):
            k = np.clip(j + d, 0, len(L) - 1)
            c = np.abs(L[k, 1] - T[:, 1]) + .5 * np.abs(L[k, 4] - T[:, 4]) + 1e6 * (np.abs(L[k, 0] - T[:, 0] - off) > .05)
            m = c < e
            best[m], e[m] = k[m], c[m]
        return best, e
    score = lambda off: np.mean(np.minimum(at(off)[1], 200))  # noqa: E731
    lo, hi = L[0, 0] - 5, max(L[0, 0], L[-1, 0] - T[-1, 0]) + 60
    off = min(np.arange(lo, hi, .1), key=score)
    off = min(np.arange(off - .12, off + .12, .02), key=score)
    k, e = at(off)
    ok = (e < .2 * T[:, 4] + 10)
    P = np.c_[L[k, 4], L[k, 2] - T[:, 2], L[k, 1] - T[:, 1], L[k, 4] / T[:, 4], T[:, 2] - T[:, 4] / 2, T[:, 2] + T[:, 4] / 2, L[k, 2] - L[k, 4] / 2][ok]
    inside = (P[:, 4] > 4) & (P[:, 5] < 1276) & (P[:, 6] > 4)
    print(f"{clip}: offset {off:.2f} s, {ok.sum()} of {len(T)} pictures paired, {inside.sum()} with the whole person inside")
    return P[inside]


if __name__ == "__main__":
    edges = [0, 100, 150, 200, 230, 250, 270, 290, 310, 340, 380, 450, 600, 1300]
    for clip in sys.argv[1:] or LOG:
        P = pairs(clip)
        for a, b in zip(edges, edges[1:]):
            q = P[(P[:, 0] >= a) & (P[:, 0] < b)]
            if len(q) > 4:
                print(f"   box {a:4d} to {b:4d} px: {len(q):4d}  up {-np.median(q[:, 1]):5.0f} px (half {-np.percentile(q[:, 1], 75):.0f} to {-np.percentile(q[:, 1], 25):.0f})   across {np.median(q[:, 2]):+4.0f}   height x{np.median(q[:, 3]):.2f}")
