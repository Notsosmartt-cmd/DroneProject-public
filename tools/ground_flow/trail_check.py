"""Why a follow trails: the node's numbers of one run against Gazebo's true poses (problem F9, findings 130-133).

    python -I tools/ground_flow/trail_check.py RUN.csv FLIGHT.json

RUN.csv is the node's run log (its _vision.csv and, when ground-flow ran, _gf.csv lie beside it); FLIGHT.json is
tools/flight_log.py's true pose of the drone and the people. Node time is turned into simulation time with the vision
log's rx_s and stamp_s. Prints, over the tracking part: the true distance, the node's distance against it, the wearer's
speed as the node has it against the true one, the speed the drone was told to fly against the one it flew, PX4's
position drift, and the ground-flow velocity's scale.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

run, flight = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
rows = [r for r in csv.DictReader(open(run, newline="")) if r["state"] == "tracking"]
v = list(csv.DictReader(open(run.with_name(run.stem + "_vision.csv"), newline="")))
rx, st = (np.array([float(r[k]) for r in v]) for k in ("rx_s", "stamp_s"))
o = np.argsort(rx)
rx, st = rx[o], st[o]
ft = np.array([f["sim_s"] for f in flight["frames"]])
drone = np.array([f["drone"][:3] for f in flight["frames"]])
man = np.array([f["figures"]["target_blue"][:2] for f in flight["frames"]])


def at(series, s):
    return np.stack([np.interp(s, ft, series[:, k]) for k in range(series.shape[1])], axis=1)


def col(k):
    return np.array([float(r[k]) if r[k] not in ("", "nan") else np.nan for r in rows])


t = col("t_s")
s = np.interp(t, rx, st)
keep = (s > ft[0] + 0.5) & (s < ft[-1] - 0.5)
h = 0.5                                        # true speeds over +-0.5 s
d, m = at(drone, s)[:, :2], at(man, s)
vd = (at(drone, s + h)[:, :2] - at(drone, s - h)[:, :2]) / (2 * h)
vm = (at(man, s + h) - at(man, s - h)) / (2 * h)
yaw = np.radians(col("yaw_deg"))
fwd = np.stack([np.sin(yaw), np.cos(yaw)], axis=1)   # Gazebo x = east, y = north
dist = np.linalg.norm(m - d, axis=1)
near = np.argmax(dist < 3.2)                   # count from the first time in the band
keep &= np.arange(len(t)) >= near


def line(name, a, b=None):
    ok = keep & np.isfinite(a) & (np.isfinite(b) if b is not None else True)
    if b is None:
        print(f"{name}: mean {a[ok].mean():.2f}, 10-90% {np.percentile(a[ok], 10):.2f} to {np.percentile(a[ok], 90):.2f}")
        return
    e = a[ok] - b[ok]
    print(f"{name}: mean {a[ok].mean():.2f} against true {b[ok].mean():.2f}; error mean {e.mean():+.3f}, sd {e.std():.3f}")


print(f"{run.name}: {keep.sum()} rows over {t[keep][-1] - t[keep][0]:.0f} s; beyond 3.2 m {100 * np.mean(dist[keep] > 3.2):.0f}%, "
      f"under 1.8 m {100 * np.mean(dist[keep] < 1.8):.0f}%")
line("true distance, m", dist)
line("follow distance used, m", col("follow_range_m"), dist)
line("wearer's speed along the view, m/s", col("target_along_m_s"), (vm * fwd).sum(1))
line("drone's forward speed: told, against flown, m/s", col("forward_cmd_m_s"), (vd * fwd).sum(1))
p = np.stack([col("east_m"), col("north_m")], axis=1) - d
p = p[keep] - p[keep][0]
print(f"PX4's position drift: end {np.linalg.norm(p[-1]):.2f} m, most {np.linalg.norm(p, axis=1).max():.2f} m")
gfp = run.with_name(run.stem + "_gf.csv")
if gfp.exists():
    g = list(csv.DictReader(open(gfp, newline="")))
    gs = np.interp([float(r["t_s"]) for r in g], rx, st)
    sp = np.array([float(r["span_s"]) for r in g])
    ok = (gs - sp > ft[0]) & (gs < ft[-1]) & (sp > 0)
    tv = ((at(drone, gs) - at(drone, gs - sp))[:, :2] / np.maximum(sp, 1e-6)[:, None])[ok]
    ev = np.array([[float(r["ve"]), float(r["vn"])] for r in g])[ok]
    mv = np.linalg.norm(tv, axis=1) > 0.6
    scale = (ev[mv] * tv[mv]).sum() / (tv[mv] ** 2).sum()
    print(f"ground-flow velocity: scale {scale:.3f}, error mean {np.linalg.norm(ev[mv] - tv[mv], axis=1).mean():.3f} m/s "
          f"({mv.sum()} moving estimates)")
