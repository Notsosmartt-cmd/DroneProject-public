"""What the autopilot believed against the truth in flights without GPS (problem F9), from when Follow took over to the way out.

    (in WSL) nice python3 -P tools/ground_flow/no_gps_check.py SET [SET ...]       sets under sim/flights/takeoff

A line a flight: was GPS really out of use and the ground speed in; readings a second; the ground speed's own error; the error of the
autopilot's speed, heading and place; the steepest tilt and when (s after Follow); then the marks of takeoff_case.py."""
import csv
import glob
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from pyulog import ULog

ROOT = Path(__file__).resolve().parents[2] / "sim/flights/takeoff"


def yaw(a):
    q = [a[f"q[{i}]"] for i in range(4)]
    return np.unwrap(np.arctan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2] ** 2 + q[3] ** 2)))


def flight(d):
    d = Path(d)
    res = json.loads((d / "result.json").read_text())
    if not (d / "flight.ulg").exists():
        return {"flight": d.name, "note": res.get("error", "no log")}
    u = ULog(str(d / "flight.ulg"), ["vehicle_local_position", "vehicle_local_position_groundtruth", "vehicle_attitude", "vehicle_attitude_groundtruth", "vehicle_status", "estimator_status_flags"])
    g = {x.name: x.data for x in reversed(u.data_list) if x.name != "estimator_status_flags" or x.multi_id == 0}
    p, t0, st = g["vehicle_local_position"], g["vehicle_local_position_groundtruth"], g["vehicle_status"]
    T = lambda x: x["timestamp"] / 1e6  # noqa: E731
    off = np.where(st["nav_state"] == 14)[0]
    if not len(off):
        return {"flight": d.name, "note": "Follow never taken"}
    a, b = T(st)[off[0]], T(st)[off[-1]]
    k = (T(p) > a + 4) & (T(p) < b)
    tp = T(p)[k]
    at = lambda n: np.interp(tp, T(t0), t0[n])  # noqa: E731
    ev = np.hypot(p["vx"][k] - at("vx"), p["vy"][k] - at("vy"))
    en, ee = p["x"][k] - at("x"), p["y"][k] - at("y")
    A, G = g["vehicle_attitude"], g["vehicle_attitude_groundtruth"]
    ka = (T(A) > a + 4) & (T(A) < b)
    ya, yg = yaw(A), yaw(G)
    h = np.degrees(np.angle(np.exp(1j * (ya[ka] - np.interp(T(A)[ka], T(G), yg)))))
    kg = (T(G) > a) & (T(G) < b)
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (G["q[1]"] ** 2 + G["q[2]"] ** 2), -1, 1)))
    i = int(np.argmax(tilt[kg]))
    r = {"flight": d.name, "speed_err": round(float(ev.mean()), 3), "speed_err95": round(float(np.percentile(ev, 95)), 3), "head_mean": round(float(h.mean()), 1),
         "head_max": round(float(np.abs(h).max()), 1), "place_drift": round(float(np.hypot(en - en[0], ee - ee[0]).max()), 2),
         "tilt": round(float(tilt[kg][i]), 1), "tilt_at": round(float(T(G)[kg][i] - a), 1)}
    if "estimator_status_flags" in g:
        f = g["estimator_status_flags"]
        kf = (T(f) > a + 5) & (T(f) < b)
        for n, c in (("gps", "cs_gnss_pos"), ("gps_vel", "cs_gnss_vel"), ("ev_vel", "cs_ev_vel"), ("blind", "cs_inertial_dead_reckoning")):
            c = c if c in f else c.replace("gnss_pos", "gps").replace("gnss_vel", "gps")
            if c in f:
                r[n] = round(float(f[c][kf].mean()), 2)
    csvs = glob.glob(str(d / "run_*_gf.csv"))
    if csvs:
        R = [q for q in csv.DictReader(open(csvs[0])) if q.get("px4_rel_alt_m")]
        r["gf_rows"] = len(R)
        if len(R) > 50:
            t = np.array([float(q["t_s"]) for q in R])
            gv = np.array([[float(q["vn"]), float(q["ve"])] for q in R])
            # the node's clock against PX4's: where the ground speed fits the true speed best
            tv = T(t0)
            s = (t > t[0] + 5)
            sp = np.hypot(gv[:, 0], gv[:, 1])
            best = min((float(np.median(np.abs(sp[s] - np.hypot(np.interp(t[s] + o, tv, t0["vx"]), np.interp(t[s] + o, tv, t0["vy"]))))), o) for o in np.arange(a - t[-1], tv[-1] - t[0], 0.05))
            o = best[1]
            j = (t + o > a + 4) & (t + o < b)
            e = np.hypot(gv[j, 0] - np.interp(t[j] + o, tv, t0["vx"]), gv[j, 1] - np.interp(t[j] + o, tv, t0["vy"]))
            tr, go = np.hypot(np.interp(t[j] + o, tv, t0["vx"]), np.interp(t[j] + o, tv, t0["vy"])), sp[j]
            m = tr > 0.4
            z = -(np.interp(t[j] + o, tv, t0["z"]) - t0["z"][:20].mean()) + 0.08
            r |= {"gf_per_s": round(float(j.sum() / (b - a - 4)), 1), "gf_longest_gap": round(float(np.diff(t[j]).max()), 2), "gf_err": round(float(e.mean()), 3),
                  "gf_scale": round(float((go[m] * tr[m]).sum() / (tr[m] ** 2).sum()), 3) if m.sum() > 20 else None,
                  "gf_height_off": round(float(np.mean([float(q["height_m"]) for q, y in zip(R, j) if y] - z)), 2)}
    s = res.get("score", {})
    H = s.get("handover", {})
    r |= {"ok": H.get("ok"), "in_band": H.get("in_band_pct"), "near_s": H.get("too_near_s"), "far_s": H.get("too_far_s"), "nearest": H.get("nearest_m"), "following": H.get("still_following"),
          "safe_missed": ",".join(s.get("safe_missed", []))}
    return r


if __name__ == "__main__":
    for s in sys.argv[1:] or sys.exit(__doc__):
        ds = sorted(str(q.parent) for q in (ROOT / s).glob("*/result.json"))
        with ProcessPoolExecutor(6) as ex:
            R = list(ex.map(flight, ds))
        (ROOT / s / "no_gps_check.json").write_text(json.dumps(R, indent=1))
        print("==", s)
        for r in R:
            print(" ".join(f"{k}={v}" for k, v in r.items() if v not in ("", None)))
