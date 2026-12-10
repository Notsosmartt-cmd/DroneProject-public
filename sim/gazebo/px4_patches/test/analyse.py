#!/usr/bin/env python3
"""Per-mode GPS error figures from a SITL ulog: reported sensor_gps against Gazebo truth.

usage: analyse.py LOG.ulg [zones.txt]
Segments start at each SIM_GPS_ZONE change recorded in the log; the first segment is the value at boot.
"""
import math
import sys

import numpy as np
from pyulog import ULog

R = 6371000.0
ulog = ULog(sys.argv[1])


def topic(name):
    for d in ulog.data_list:
        if d.name == name and d.multi_id == 0:
            return d.data
    raise KeyError(name)


gps = topic("sensor_gps")
truth = topic("vehicle_global_position_groundtruth")
lpos = topic("vehicle_local_position")
lgt = topic("vehicle_local_position_groundtruth")

t = gps["timestamp"]
lat_t = np.interp(t, truth["timestamp"], truth["lat"])
lon_t = np.interp(t, truth["timestamp"], truth["lon"])
alt_t = np.interp(t, truth["timestamp"], truth["alt"])
lat0 = math.radians(float(np.median(lat_t)))
err_n = np.radians(gps["latitude_deg"] - lat_t) * R
err_e = np.radians(gps["longitude_deg"] - lon_t) * R * math.cos(lat0)
err_d = -(gps["altitude_msl_m"] - alt_t)
eph, epv, sats, fix = gps["eph"], gps["epv"], gps["satellites_used"], gps["fix_type"]

# estimator position error (EKF local frame against Gazebo truth, offset removed using the first 20 s of data)
tl = lpos["timestamp"]
gx = np.interp(tl, lgt["timestamp"], lgt["x"])
gy = np.interp(tl, lgt["timestamp"], lgt["y"])
gz = np.interp(tl, lgt["timestamp"], lgt["z"])
first = tl < tl[0] + 20e6
ox = np.median(lpos["x"][first] - gx[first])
oy = np.median(lpos["y"][first] - gy[first])
oz = np.median(lpos["z"][first] - gz[first])
ekf_h = np.hypot(lpos["x"] - gx - ox, lpos["y"] - gy - oy)
ekf_v = np.abs(lpos["z"] - gz - oz)

# zone changes from the parameter log
changes = [(0, None)]
for ts, name, value in ulog.changed_parameters:
    if name == "SIM_GPS_ZONE":
        changes.append((ts, int(value)))
boot = ulog.initial_parameters.get("SIM_GPS_ZONE")
changes[0] = (0, boot)
# collapse repeats
seg = []
for ts, v in changes:
    if seg and seg[-1][1] == v:
        continue
    seg.append((ts, v))

print(f"log {sys.argv[1]}")
print(f"sensor_gps samples {len(t)}, {(t[-1] - t[0]) * 1e-6:.0f} s; latitude {math.degrees(lat0):.4f}")
print("SIM_GPS_ZONE changes:", [(round(ts * 1e-6, 1), v) for ts, v in seg])
names = {0: "stock", 1: "open", 2: "edge", 3: "trees", 4: "custom", 5: "map", 6: "trace", None: "?"}
hdr = ("mode", "from_s", "dur_s", "sd_N", "sd_E", "sd_D", "rmsH", "maxH", "eph", "epv", "sats", "nofix%",
       "ekfH_rms", "ekfH_max", "ekfV_rms")
print(" ".join(f"{h:>8}" for h in hdr))
for i, (ts, v) in enumerate(seg):
    te = seg[i + 1][0] if i + 1 < len(seg) else t[-1] + 1
    k = (t >= max(ts, t[0])) & (t < te)
    kl = (tl >= max(ts, tl[0])) & (tl < te)
    if k.sum() < 10:
        continue
    fixk = fix[k] >= 3
    h = np.hypot(err_n[k], err_e[k])
    row = (names.get(v, str(v)), (max(ts, t[0]) - t[0]) * 1e-6, (te - max(ts, t[0])) * 1e-6,
           np.std(err_n[k]), np.std(err_e[k]), np.std(err_d[k]), math.sqrt(np.mean(h ** 2)), h.max(),
           np.mean(eph[k][fixk]) if fixk.any() else float("nan"), np.mean(epv[k][fixk]) if fixk.any() else float("nan"),
           np.mean(sats[k]), 100 * (1 - fixk.mean()),
           math.sqrt(np.mean(ekf_h[kl] ** 2)) if kl.any() else float("nan"), ekf_h[kl].max() if kl.any() else float("nan"),
           math.sqrt(np.mean(ekf_v[kl] ** 2)) if kl.any() else float("nan"))
    print(f"{row[0]:>8} " + " ".join(f"{x:8.3f}" if isinstance(x, float) or isinstance(x, np.floating) else f"{x:>8}"
                                      for x in row[1:]))

# zone-map leg: reported eph by world position (world x east = truth local y)
if len(sys.argv) > 2:
    for i, (ts, v) in enumerate(seg):
        if v != 5:
            continue
        te = seg[i + 1][0] if i + 1 < len(seg) else t[-1] + 1
        k = (t >= ts) & (t < te)
        wx = np.interp(t[k], lgt["timestamp"], lgt["y"])  # world east
        print("zone-map leg: world east [m] -> reported eph [m], satellites (every 5 s)")
        tk = t[k]
        last = -1e18
        for j in range(len(tk)):
            if tk[j] - last >= 5e6:
                last = tk[j]
                print(f"  t={(tk[j] - t[0]) * 1e-6:7.1f}  east={wx[j]:6.1f}  eph={eph[k][j]:.2f}  sats={sats[k][j]}")
