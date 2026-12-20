"""Do the waiting data candidates still show with the newest version? Saved answers only, no model is run.
    python -I tools/audit/open_candidates_check.py [NAME ...]      default: versions 3.2, 3.6 and 3.7, averaged models at 192 px
Rendered test crops of the fixed tests and the two module tests, pooled. One cut-off a model: the answer that lets 2% of all these
strangers through, so the versions stand at equal strictness. Then, slice by slice (the index's columns): the wearer's target crops found,
and strangers let in. A slice under 30 crops is marked with *."""
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv

S = cv.REPO / "sim/shirt_render/runs/audit/scoreboard"
NAMES = sys.argv[1:] or ["cls_p_base_soup4_192", "cls_p_all_soup4_192", "cls_q_all_soup4_192"]
SETS = {**cv.RULES["fixed_tests"], **cv.RULES["module_tests"]}
F = lambda r, k: float(r.get(k) or "nan")  # noqa: E731
rows = []
for k, folder in SETS.items():
    rr = [r for r in csv.DictReader(open(cv.REPO / folder / "index.csv", encoding="utf-8")) if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell")]
    assert len(rr) == len(cv.crops(folder)[0])
    rows += rr
wearer = np.array([r["target"] == "True" and r["label"] == "target" for r in rows])
other = np.array([r["target"] != "True" for r in rows])
A = {}
for n in NAMES:
    Z = [np.load(f) for f in sorted(S.glob(f"{n}/answers_seed*.npz"))]
    P = [np.concatenate([z[k] for k in SETS]) for z in Z]
    A[n] = np.mean([p > np.sort(p[other])[::-1][int(.02 * other.sum())] for p in P], 0)
print(f"{len(rows)} rendered test crops: the wearer labelled target {wearer.sum()}, strangers {other.sum()}; each model lets 2% of these strangers through")
print(f"{'':62s}" + "".join(f"{n.replace('cls_', '').replace('_soup4_192', ''):>12s}" for n in NAMES))


def line(what, sel, base):
    m = base & sel
    print(f"  {what:52s} {int(m.sum()):5d}{'*' if m.sum() < 30 else ' '}  " + "".join(f"{100 * A[n][m].mean() if m.any() else float('nan'):11.1f}%" for n in NAMES))


col = lambda k: np.array([r.get(k, "") for r in rows])  # noqa: E731
num = lambda k: np.array([F(r, k) for r in rows])  # noqa: E731
head, dist, vis, noise = np.abs(num("heading_to_camera_deg")), num("distance_m"), num("visible_raycast"), num("noise_255")
print("\nTHE WEARER FOUND (crops labelled target)")
line("all", wearer, wearer)
print(" C16 light")
for v in ("sun", "low_sun", "overcast"):
    line(v, col("light") == v, wearer)
line("weather high_sun", col("weather") == "high_sun", wearer)
print(" C17 among trees")
for v in ("winter_forest", "woodland_test"):
    line(v, col("scene") == v, wearer)
line("every other test place", ~np.isin(col("scene"), ["winter_forest", "woodland_test"]), wearer)
print(" C11 far front views")
line("front, over 15 m", (head < 60) & (dist > 15), wearer)
line("front, 8 to 15 m", (head < 60) & (dist > 8) & (dist <= 15), wearer)
line("front, to 8 m", (head < 60) & (dist <= 8), wearer)
print(" C19 half hidden")
line("under half visible", vis < .5, wearer)
line("half to 90% visible", (vis >= .5) & (vis < .9), wearer)
line("90% and more", vis >= .9, wearer)
print(" C12 camera noise")
q = np.nanpercentile(noise[wearer], [33, 67])
line(f"noise to {q[0]:.1f}", noise <= q[0], wearer)
line(f"noise over {q[1]:.1f}", noise > q[1], wearer)
print(" views")
for nme, m in (("front", head < 60), ("side", (head >= 60) & (head < 120)), ("back", head >= 120)):
    line(nme, m, wearer)
print("\nSTRANGERS LET IN")
line("all", other, other)
print(" C15, C22 by what they wear")
for v, nme in (("blue_long_exact", "the same cloth without the print (C15)"), ("print_long", "blue long sleeve, another print (C22)"), ("blue_long", "plain blue long sleeve"), ("navy_long", "navy"),
               ("blue_short", "blue short sleeve"), ("color", "another colour")):
    line(nme, col("role") == v, other)
print(" C18 weather")
for v in ("snow", "rain", "haze", "clear"):
    line(v, col("weather") == v, other)
print(" C31 the wearer in the box")
ts = num("target_share")
line("10% and more of the box is the wearer", ts >= .1, other)
line("none of it", ts == 0, other)
print("\nCROSS-CHECKS")
wf, snow, pl = col("scene") == "winter_forest", col("weather") == "snow", col("role") == "print_long"
line("strangers: Winter Forest, no snowfall", wf & ~snow, other)
line("strangers: snowfall, other places", snow & ~wf, other)
line("strangers: snowfall, without the other print", snow & ~pl, other)
line("strangers: no snowfall, without the other print", ~snow & ~pl, other)
line("wearer: snowfall, other places", snow & ~wf, wearer)
line("wearer: Winter Forest, back views", wf & (head >= 120), wearer)
line("wearer: Winter Forest, front and side", wf & (head < 120), wearer)
line("wearer: other places, back views", ~wf & (head >= 120), wearer)
line("other print: seen from the front", pl & (head < 60), other)
line("other print: from the side", pl & (head >= 60) & (head < 120), other)
line("other print: from behind", pl & (head >= 120), other)
side = num("side_px")
for a, b in ((0, 100), (100, 200), (200, 550), (550, 9999)):
    line(f"wearer's back views, {a} to {b} px", (head >= 120) & (side >= a) & (side < b), wearer)
print("\nTHE WEARER'S BACK VIEWS BY TEST AND SIZE (labelled target)")
which = np.concatenate([[k] * len(cv.crops(f)[0]) for k, f in SETS.items()])
for k in SETS:
    line(f"{k}: all sizes", (which == k) & (head >= 120), wearer)
    for a, b in ((0, 200), (200, 9999)):
        line(f"{k}: {a} to {b} px", (which == k) & (head >= 120) & (side >= a) & (side < b), wearer)
