"""What the pose model found in flown flights against the simulator's true shoulders (wiki finding 244).

In WSL, from the repo:  nice -n 19 python3 -P tools/one_button/shoulder_found.py SET [SET ...]
For standing, crouching and the wall's cases: how often it answered, how often the rule lets it through, the width found over the true one."""
import csv
import glob
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import height_replay as h  # noqa: E402
import shoulder_rows as sr  # noqa: E402

for s in sys.argv[1:]:
    for d in sorted(glob.glob(f"{h.REPO}/sim/flights/takeoff/{s}/*")):
        if not os.path.exists(d + "/flight.ulg"):
            continue
        case = json.load(open(d + "/result.json"))["case"]
        R = sr.rows(d)
        V = list(csv.DictReader(open(glob.glob(d + "/run_*_vision.csv")[0])))
        V = [v for v in V if v.get("stamp_s")]          # the last line may be cut short
        stamp = {v["seq"]: float(v["stamp_s"]) for v in V}
        run = [p for p in glob.glob(d + "/run_*.csv") if not p.endswith("_vision.csv")][0]
        src = [r["range_source"] for r in csv.DictReader(open(run)) if r["state"] == "tracking"]
        out = []
        for v in V:
            q = (v.get("shoulders") or "").split(":")
            if len(q) < 7 or q[0] not in stamp:
                continue
            i = int(np.argmin(np.abs(R[:, 0] - stamp[q[0]])))
            if abs(R[i, 0] - stamp[q[0]]) > 0.02:
                continue
            face = math.hypot(R[i, 14] - R[i, 12], R[i, 15] - R[i, 13]) / max(0.05, math.cos(math.radians(R[i, 16])))
            u1, v1, u2, v2, sure, wide = map(float, q[1:])
            out.append([R[i, 16], R[i, 18], math.hypot(u2 - u1, v2 - v1) / face, sure, wide, 0.5 * (v1 + v2) - 0.5 * (R[i, 13] + R[i, 15]), R[i, 7]])
        O = np.array(out)
        print(f"{s} {d.split('/')[-1]} {'wall' if case.get('wall') else 'crouch'}: {len(R)} pictures of them, shoulders {len(O)}; distance from the shoulders in {100 * np.mean([x == 'shoulders' for x in src]):.0f}% of the following")
        if not len(O):
            continue
        use = (O[:, 3] >= .5) & (O[:, 4] >= .65)
        for nm, m in (("standing, facing or back", (O[:, 1] < .05) & (O[:, 0] <= 30)), ("down, facing or back", (O[:, 1] > .3) & (O[:, 0] <= 30)), ("side-on, 45 and more", O[:, 0] >= 45)):
            if not m.any():
                continue
            k = m & use
            w = O[k, 2] if k.any() else np.array([np.nan])
            print(f"    {nm}: {m.sum()}, let through {100 * k.sum() / m.sum():.0f}% (wide over torso, middle {np.median(O[m, 4]):.2f}); width over the true facing one: all {np.median(O[m, 2]):.2f}, let through {np.median(w):.2f} (5-95% {np.percentile(w, 5):.2f}-{np.percentile(w, 95):.2f}); rows off by {np.median(O[m, 5]):+.0f} px of a box {np.median(O[m, 6]):.0f} tall")
