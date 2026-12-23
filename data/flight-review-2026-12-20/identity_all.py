# The shirt check in every real follow: how often the locked wearer scored as not the shirt, how often another person scored as the shirt, how many people were in view.
import csv, numpy as np
R = "G:/DroneProject/sim/flights/real/"
FL = [("40", "field_2026-12-20_follow/run_20261219_211732", 62.85, 156.85), ("41", "field_2026-12-20_pole/run_20261219_213742", 95.34, 128.54),
      ("42", "field_2026-12-20_fix/run_20261219_235048", 20.2, 39.2), ("43", "field_2026-12-21_fix2/run_20261220_012735", 114.97, 195.97),
      ("44", "field_2026-12-21_far/run_20261220_084512", 45.4, 167.4), ("45", "field_2026-12-21_far/run_20261220_084813", 17.02, 100.02)]
def rows(p): return [r for r in csv.DictReader(l for l in open(p, encoding="utf-8", errors="replace") if "\0" not in l)]
print("flight | pictures | 2+ people detected | wearer (locked) scored not the shirt (<0.5) | other people scored the shirt (>0.5) | other people seen (pictures)")
for n, run, a, b in FL:
    V = [v for v in rows(R + run + "_vision.csv") if a <= float(v["t_s"]) < b]; mine, oth = [], []; many = 0
    for v in V:
        many += int(v["n_det"] or 0) >= 2
        for tr in filter(None, (v["tracks"] or "").split("|")):
            g = tr.split(":")
            if len(g) >= 10 and g[7]: (mine if g[0] == v["locked_id"] else oth).append(float(g[7]))
    mine, oth = np.array(mine), np.array(oth)
    print("%s | %5d | %3.0f%% | %3.0f%% of %d | %3.0f%% of %d | %d" % (n, len(V), 100 * many / len(V), 100 * np.mean(mine < .5) if len(mine) else 0, len(mine), 100 * np.mean(oth > .5) if len(oth) else 0, len(oth), len(oth)))
