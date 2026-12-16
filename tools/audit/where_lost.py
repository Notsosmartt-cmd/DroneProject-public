"""Which crops one version loses against another, at the same wrong-accept rate (reads compare_versions.py's kept answers).

    python -P tools/audit/where_lost.py OLD NEW [NEW ...]      share of the wearer's crops found, by group, on the fixed tests;
                                                               then who takes up the 2% of wrong accepts
"""
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from compare_versions import RULES, REPO, answers, crops

names, rate = sys.argv[1:], RULES["wrong_accept_rate"]
rows, kind = [], []
for k, v in RULES["fixed_tests"].items():
    paths, kd, _ = crops(v)
    idx = {(r["split"], r["label"], r["file"]): r for r in csv.DictReader(open(REPO / v / "index.csv", encoding="utf-8")) if r["file"]}
    rows += [{**idx[(p.parts[-3], p.parts[-2], p.name)], "set": k} for p in paths]
    kind.append(kd)
kind = np.concatenate(kind)
A = {n: [np.concatenate([a[k] for k in RULES["fixed_tests"]]) for a in answers(n)] for n in names}
w, o = kind == 1, kind == 0
cut = {n: [np.sort(p[o])[::-1][int(rate * o.sum())] for p in A[n]] for n in names}
f = lambda r, k: float(r.get(k) or 0)  # noqa: E731
H, D, S, P = (np.array([g(r) for r in rows]) for g in (lambda r: abs(f(r, "heading_to_camera_deg")), lambda r: f(r, "distance_m"), lambda r: f(r, "side_px"), lambda r: f(r, "readable_128")))
weather = np.array([r.get("weather", "") for r in rows])
groups = {"all": w}
groups |= {f"view {n}": w & (H >= a) & (H < b) for n, a, b in (("front", 0, 60), ("side", 60, 120), ("back", 120, 181))}
groups |= {f"{a}-{b} m away": w & (D >= a) & (D < b) for a, b in ((0, 4), (4, 7), (7, 11), (11, 99))}
groups |= {f"crop {a}-{b} px": w & (S >= a) & (S < b) for a, b in ((0, 60), (60, 100), (100, 160), (160, 9999))}
groups |= {f"print {a}-{b} px": w & (P >= a) & (P < b) for a, b in ((0, 60), (60, 120), (120, 9999))}
groups |= {f"weather {x}": w & (weather == x) for x in sorted(set(weather)) if (w & (weather == x)).sum() >= 15}
print(f"{'group':22s} {'n':>4s} " + " ".join(f"{n[4:24]:>21s}" for n in names))
for g, m in groups.items():
    if m.sum() >= 10:
        print(f"{g:22s} {m.sum():4d} " + " ".join(f"{100 * np.mean([(p[m] > c).mean() for p, c in zip(A[n], cut[n])]):20.0f}%" for n in names))
print("\nwho takes up the wrong accepts (share of them):")
role = np.array([r["role"] for r in rows])
for n in names:
    c = Counter()
    for p, t in zip(A[n], cut[n]):
        c.update(role[o & (p > t)])
    s = sum(c.values())
    print(f"  {n[4:24]:21s}", ", ".join(f"{k} {100 * v / s:.0f}%" for k, v in c.most_common(6)))
print("  share of all others:  ", ", ".join(f"{k} {100 * v / o.sum():.0f}%" for k, v in Counter(role[o]).most_common(7)))
