"""Version 3.7's count before any training (mark 4 of its MANIFEST.md) and the new cloth's look (change 6). Read only.
    python -I tools/audit/mix_v37.py calib       yields for each 100 stills, and what they give in the first batch
    python -I tools/audit/mix_v37.py first       the marks on the rendered first batch and its test; exit 1 on a miss"""
import csv
import random
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

SD = Path(__file__).resolve().parents[2] / "sim/shirt_render/synthetic_data"
V37, V36, V32 = SD / "v3.7_2026-12-18_every_side_and_follow/batches", SD / "v3.6.2_2026-12-16_one_job_a_still/batches/first", SD / "v3.2_2026-12-08_camera_grid/batches/a"
TRAIN, TEST = {"plain": 700, "follow": 420, "close": 350, "beside": 280}, {"follow": 400, "plain": 350}


def rows(b, split):
    return [{**r, "path": b / "crops" / split / r["label"] / r["file"] if r["file"] else None} for r in csv.DictReader(open(b / "crops/index.csv", encoding="utf-8")) if r["split"] == split]


firm = lambda R: [r for r in R if r["label"] == "target"]                            # noqa: E731
back = lambda r: abs(float(r["heading_to_camera_deg"])) >= 120                       # noqa: E731
upright = lambda r: (r["state"] or "walk") in ("walk", "turn", "stand") and not r["worn"] and r.get("covered", "0") != "1" and r.get("beside") != "yes"     # noqa: E731


def top(p):
    """The colour of a top as finding 224 read it (tools/audit/version_mix.py)."""
    im = cv2.imread(str(p)); s = max(im.shape[:2]); sq = np.full((s, s, 3), 114, np.uint8); h, w = im.shape[:2]
    sq[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = im
    q = cv2.cvtColor(sq[int(.22 * s):int(.50 * s), int(.38 * s):int(.62 * s)], cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(float); H, S, V = q[:, 0] * 2, q[:, 1] / 2.55, q[:, 2] / 2.55
    dark = V < 25; pale = ~dark & (S < 18); blue = ~dark & ~pale & (H >= 190) & (H <= 260)
    return ("dark", "grey or white", "blue", "another colour")[int(np.argmax([dark.mean(), pale.mean(), blue.mean(), (~(dark | pale | blue)).mean()]))]


def tops(R, most=900):
    N = [r["path"] for r in R if r["label"] == "not_target"]
    F = random.Random(1).sample(N, min(most, len(N))); c = Counter(map(top, F))
    return len(N), {k: c[k] / max(1, len(F)) for k in ("dark", "grey or white", "blue", "another colour")}


def look(p):
    im = cv2.imread(str(p)); f = 192 / max(im.shape[:2]); im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    H, S, V = [x.astype(float) for x in cv2.split(cv2.cvtColor(im, cv2.COLOR_BGR2HSV))]; m = (H >= 95) & (H <= 130) & (S > 70) & (V > 35)
    return (np.median(S[m]) / 2.55, np.median(V[m]) / 2.55, (np.percentile(V[m], 90) - np.percentile(V[m], 10)) / 2.55) if m.sum() >= 150 else None


def cloth(R):
    A = np.array([x for x in (look(r["path"]) for r in firm(R)) if x])
    q = lambda a: "%.0f (%.0f-%.0f)" % (np.median(a), *np.percentile(a, [25, 75]))       # noqa: E731
    print(f"  cloth of the wearer, {len(A)} crops: saturation {q(A[:, 0])}%, brightness {q(A[:, 1])}%, shade {q(A[:, 2])}%   (real 56 (50-69), 44 (31-51), 28 (16-39))")
    return float(np.median(A[:, 1])), float(np.median(A[:, 2]))


def by_job(R):
    out = {}
    for j in sorted({r["job"] for r in R}):
        J = [r for r in R if r["job"] == j]; T = [r for r in J if r["target"] == "True"]; n = len({(r["scene"], r["still"]) for r in J}); f = firm(J)
        out[j] = (n, len(f)); why = Counter(r["label"] or r["reason"] for r in T)
        side = [float(r["side_px"]) for r in f] or [0]
        print(f"  {j:7s} {n:4d} stills, {len(f):4d} firm wearer crops ({100 * len(f) / max(1, n):.0f} for each 100), {sum(map(back, f))} from behind, size {np.median(side):.0f} px; the wearer's crops: {dict(why)}")
    return out


def main():
    if sys.argv[1:] == ["calib"]:
        R = rows(V37 / "calib", "train") + rows(V37 / "calib", "test"); print("calibration batch"); Y = by_job(R)
        print("  at these yields the first batch gives:", {j: round(n * Y[j][1] / Y[j][0]) for j, n in TRAIN.items()}, "in training,", {j: round(n * Y[j][1] / Y[j][0]) for j, n in TEST.items()}, "in the test")
        T = rows(V37 / "calib", "train"); T = T + rows(V37 / "calib", "test"); n, c = tops(T); old = [tops(rows(b, "train")) for b in (V36, V32)]
        more = n / max(1, len({(r["scene"], r["still"]) for r in T})) * 1750; total = more + sum(a for a, _ in old)
        print(f"  other people's tops: {({k: round(100 * v) for k, v in c.items()})}%; blue in the whole training set with {more:.0f} more: {100 * (more * c['blue'] + sum(a * d['blue'] for a, d in old)) / total:.1f}% (mark: under 25)")
        p = [r for r in R if r["job"] == "plain" and r["target"] == "True"]; print(f"  the wearer from behind in {100 * np.mean([back(r) for r in p]):.0f}% of {len(p)} plain stills"); cloth(R)
        return
    if sys.argv[1:] != ["first"]:
        sys.exit(__doc__)
    N, E = rows(V37 / "first", "train"), rows(V37 / "modtest", "test"); B = rows(V36, "train") + rows(V32, "train"); miss = []
    mark = lambda ok, text: (print(("  met     " if ok else "  MISSED  ") + text), None if ok else miss.append(text))       # noqa: E731
    print("first batch, training"); J = by_job(N); print("its test"); Q = by_job(E); print("mark 4")
    W = [r for r in N if r["job"] == "plain" and r["target"] == "True"]; s = np.mean([back(r) for r in W]); mark(0.30 <= s <= 0.40, f"the wearer from behind in {100 * s:.0f}% of the plain stills (30 to 40)")
    for j in TRAIN:
        mark(J[j][1] >= 100, f"{j}: {J[j][1]} firm training crops (100)")
    for j in TEST:
        mark(Q[j][1] >= 150, f"{j}: {Q[j][1]} firm test crops (150)")
    n, c = tops(N + B, 10 ** 9); mark(c["blue"] < 0.25, f"blue tops on {100 * c['blue']:.1f}% of {n} other people in the whole training set (under 25); dark {100 * c['dark']:.0f}%")
    f = firm(N + B); u = sum(map(upright, f)); mark(u >= len(f) / 2, f"plain from any side: {u} of {len(f)} firm wearer crops ({100 * u / len(f):.0f}%, at least 50)")
    b, d = cloth(N); print(f"change 6: brightness {'inside' if 31 <= b <= 51 else 'OUTSIDE'} and shade {'inside' if 16 <= d <= 39 else 'OUTSIDE'} the real middle half")
    print("ALL MET" if not miss else f"{len(miss)} MISSED: nothing is trained"); sys.exit(bool(miss))


if __name__ == "__main__":
    main()
