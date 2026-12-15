"""Score the one-button flights from PX4's logs, with the drone's true position (the simulator's, not PX4's estimate).

In WSL (pyulog):   python3 tools/one_button/score.py sim/flights/one_button/NAME        writes NAME/scores.json and prints it
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from pyulog import ULog

NAV = {0: "Manual", 1: "Altitude", 2: "Position", 4: "Hold", 5: "Return", 12: "Descend", 14: "Offboard", 15: "Stabilized", 17: "Takeoff", 18: "Land"}


def one(d):
    u = ULog(str(d / "flight.ulg"), ["vehicle_status", "vehicle_local_position_groundtruth", "vehicle_land_detected"])
    g = u.get_dataset("vehicle_local_position_groundtruth").data
    s = u.get_dataset("vehicle_status").data
    t, z = g["timestamp"] / 1e6, -g["z"]
    ts, arm, nav = s["timestamp"] / 1e6, s["arming_state"] == 2, s["nav_state"]
    r = {"scenario": d.name, "armed": bool(arm.any())}
    z0 = float(np.median(z[:20]))
    z = z - z0
    r["highest_m"] = round(float(z.max()), 2)
    if not arm.any():
        return r
    a = ts[np.argmax(arm)]
    modes, last = [], None
    for i in range(len(ts)):
        k = (int(nav[i]), bool(arm[i]))
        if k != last:
            h = float(np.interp(ts[i], t, z))
            modes.append([round(ts[i] - a, 1), NAV.get(k[0], str(k[0])) + ("" if k[1] else " (motors off)"), round(h, 2)])
            last = k
    r["modes"] = modes
    off = np.where(~arm & (ts > a))[0]
    if len(off):
        h = float(np.interp(ts[off[0]], t, z))
        r["motors_off_at_m"] = round(h, 2)
        r["motors_off_s"] = round(ts[off[0]] - a, 1)
    up = np.where((t > a) & (z > 1.8))[0]
    if len(up):
        r["to_1_8m_s"] = round(float(t[up[0]] - a), 1)
    hold = [(m[0], modes[i + 1][0] if i + 1 < len(modes) else ts[-1] - a) for i, m in enumerate(modes) if m[1] == "Hold"]
    if hold:
        b, e = a + hold[0][0] + 5, a + hold[0][1]
        k = (t > b) & (t < e)
        if k.sum() > 20:
            x, y = g["x"][k], g["y"][k]
            r["hover"] = dict(secs=round(float(e - b), 1), height_m=round(float(z[k].mean()), 2), height_min_max=[round(float(z[k].min()), 2), round(float(z[k].max()), 2)],
                              moved_sideways_m=round(float(np.hypot(x - x[0], y - y[0]).max()), 2))
    ev = [row for row in csv.DictReader(open(d / "events.csv"))]
    r["pilot"] = [f"{e['t_s']} {e['what']}" for e in ev if not e["what"].startswith("PX4")]
    vz = np.gradient(z, t)
    k = (t > a) & (z > 0.3)
    if k.any():
        r["fastest_down_m_s"] = round(float(-vz[k].min()), 2)
    return r


root = Path(sys.argv[1])
rows = [one(d) for d in sorted(root.iterdir()) if (d / "flight.ulg").exists()]
(root / "scores.json").write_text(json.dumps(rows, indent=1))
for r in rows:
    print(json.dumps({k: v for k, v in r.items() if k != "pilot"}))
