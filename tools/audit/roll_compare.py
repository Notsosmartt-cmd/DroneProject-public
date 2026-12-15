"""The same clip through the node upright and as the rolled camera gives it (problem F10): are the answers the same?
    python -I tools/audit/roll_compare.py LOG_ROOT        (folders <clip>_up and <clip>_raw, each with a _vision.csv)"""
import csv
import sys
from pathlib import Path

import numpy as np

for up in sorted(Path(sys.argv[1]).glob("*_up")):
    raw = up.with_name(up.name[:-3] + "_raw")
    A, B = (list(csv.DictReader(open(next(d.glob("*_vision.csv")), newline=""))) for d in (up, raw))
    b = {r["seq"]: r for r in B}
    n = same_n = same_lock = 0
    off, score = [], []
    for r in A:
        q = b.get(r["seq"])
        if not q:
            continue
        n += 1
        same_n += r["n_det"] == q["n_det"]
        same_lock += (r["locked_seen"], int(r["locked_id"]) >= 0) == (q["locked_seen"], int(q["locked_id"]) >= 0)
        T, U = ([t.split(":") for t in x["tracks"].split("|") if t] for x in (r, q))
        for t in T:
            c = min(U, key=lambda u: abs(float(u[1]) - float(t[1])) + abs(float(u[2]) - float(t[2])), default=None)
            if c and t[5] == "1" and c[5] == "1":
                off.append(max(abs(float(c[k]) - float(t[k])) for k in (1, 2, 3, 4)))
                if t[7] and c[7]:
                    score.append(max(abs(float(c[k]) - float(t[k])) for k in (7, 8, 9)))
    print(f"{up.name[:-3]:20s} {n} pictures | same number found {100 * same_n / n:.0f}% | same lock {100 * same_lock / n:.0f}% | box off, px: median "
          f"{np.median(off):.1f}, 95% {np.percentile(off, 95):.1f} | shirt scores off: median {np.median(score):.3f}, 95% {np.percentile(score, 95):.3f}")
