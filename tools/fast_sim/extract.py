"""What the models answered in recorded Gazebo flights, beside where everybody truly stood: the raw material of the fast simulator (wiki problem S36).

In WSL, from the repo:  nice -n 19 python3 -P tools/fast_sim/extract.py OUT_DIR WORKERS SET [SET ...]
One .npz a flight:
  pic   a row a picture and person (who 0 the wearer, 1 the other): see PIC
  sh    a row a look for the shoulders: see SH
  drone 50 Hz: time, believed and true place, speed, attitude and the speed asked for: see DRONE
"""
import csv
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO + "/tools/one_button")
import takeoff_case as tc  # noqa: E402
from pyulog import ULog  # noqa: E402

PIC = "t who n e up yaw pitch roll pn pe head down on_wall wn we wdir wh seen x1 y1 x2 y2 sure valid p_t p_n p_c locked".split()
SH = "t n e up yaw pitch roll pn pe head down wn we wdir wh found u1 v1 u2 v2 sure wide".split()
DRONE = "t n e d vn ve vd tn te td yaw pitch roll tyaw sn se sd syaw offboard".split()


def people(case, t):
    """north, east, heading (deg from north, clockwise) and metres sunk of both at these times"""
    out = []
    for who in (case["person"], case.get("other")):
        if not who:
            out.append(None)
            continue
        n, e = tc.where(who, t)
        if "path" in who:
            T = np.array(tc.walk(who))
            u = np.mod(t, T[-1, 0])
            a = np.interp(u, T[:, 0], np.unwrap(T[:, 3]))
            down = np.array([tc.sunk(who, x) for x in u])
        else:
            a = np.full(len(t), np.arctan2(-n[0], -e[0]) + np.radians(who.get("turned", 0)))     # the simulator's angle: from east towards north
            down = np.zeros(len(t))
        out.append((n, e, 90.0 - np.degrees(a), down))
    return out


def euler(a):
    q = [a[f"q[{i}]"] for i in range(4)]
    return (np.degrees(np.unwrap(np.arctan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2] ** 2 + q[3] ** 2)))),
            np.degrees(np.arcsin(np.clip(2 * (q[0] * q[2] - q[3] * q[1]), -1, 1))), np.degrees(np.arctan2(2 * (q[0] * q[1] + q[2] * q[3]), 1 - 2 * (q[1] ** 2 + q[2] ** 2))))


def guess(lens, yaw, pitch, n, e, down):
    """the box's middle and height, roughly: only to tell whose box it is"""
    dn, de = n - lens[0], e - lens[1]
    y, p = np.radians(yaw), np.radians(pitch - 11.62)
    f, r = dn * np.cos(y) + de * np.sin(y), de * np.cos(y) - dn * np.sin(y)
    row = []
    for up in (0.0, 1.72 - down):
        low = lens[2] - up
        z = f * np.cos(p) - low * np.sin(p)
        if z < 0.2:
            return None
        row.append(640 + 979.8 * (f * np.sin(p) + low * np.cos(p)) / z)
    return 480 + 979.8 * r / z, row[1], row[0]


def flight(a):
    d, out = a
    name = "_".join(d.split("/")[-2:])
    try:
        case = json.load(open(d + "/result.json"))["case"]
        if not case.get("person"):
            return name + " nobody"
        run = [p for p in glob.glob(d + "/run_*.csv") if not p.endswith(("_vision.csv", "_gf.csv"))][0]
        U = {(x.name, x.multi_id): x.data for x in ULog(d + "/flight.ulg", ["vehicle_local_position_groundtruth", "vehicle_local_position", "vehicle_attitude", "vehicle_attitude_groundtruth",
                                                                           "trajectory_setpoint", "vehicle_status"]).data_list}
        g, p, at, ag, sp, st = (U[k, 0] for k in ("vehicle_local_position_groundtruth", "vehicle_local_position", "vehicle_attitude", "vehicle_attitude_groundtruth", "trajectory_setpoint", "vehicle_status"))
        s = lambda x: x["timestamp"] / 1e6  # noqa: E731
        ye, pe, re = euler(at)
        yt, _, _ = euler(ag)
        ground = np.median(g["z"][:50])
        # the drone, 50 Hz
        T = np.arange(max(s(p)[0], s(g)[0]) + 0.1, min(s(p)[-1], s(g)[-1]), 0.02)
        i = lambda x, v: np.interp(T, s(x), v)  # noqa: E731
        hold = np.clip(np.searchsorted(s(sp), T, "right") - 1, 0, len(sp["yaw"]) - 1)
        nav = st["nav_state"][np.clip(np.searchsorted(s(st), T, "right") - 1, 0, len(st["nav_state"]) - 1)]
        drone = np.column_stack([T, i(p, p["x"]), i(p, p["y"]), i(p, p["z"]), i(p, p["vx"]), i(p, p["vy"]), i(p, p["vz"]), i(g, g["x"]) - g["x"][0], i(g, g["y"]) - g["y"][0], i(g, g["z"]) - ground,
                                 i(at, ye), i(at, pe), i(at, re), i(ag, yt), sp["velocity[0]"][hold], sp["velocity[1]"][hold], sp["velocity[2]"][hold], np.degrees(sp["yawspeed"][hold]), nav == 14])
        V = [v for v in csv.DictReader(open(run[:-4] + "_vision.csv")) if v.get("stamp_s") and v.get("truth") is not None]
        sure = {r["frame_id"]: float(r["confidence"]) for r in csv.DictReader(open(run)) if r["confidence"] not in ("", None)}
        t = np.array([float(v["stamp_s"]) for v in V])
        j = lambda x, v: np.interp(t, s(x), v)  # noqa: E731
        yaw, pitch, roll = j(ag, yt), j(at, pe), j(at, re)      # the true heading: just after the take-off the believed one is up to 16 degrees off
        k = np.radians(yaw)
        lens = np.column_stack([j(g, g["x"]) - g["x"][0] + 0.08 * np.cos(k), j(g, g["y"]) - g["y"][0] + 0.08 * np.sin(k), ground - j(g, g["z"]) + 0.045])
        who = people(case, t)
        w = case.get("wall")
        wall = (w["y"], w["x"], 90.0 - w.get("turned", 0), w["h"]) if w else (0.0, 0.0, 0.0, 0.0)     # middle (north, east), the way it faces, height
        pic, sh, last_rx = [], [], -9.0
        found = {}
        for v in V:
            q = (v.get("shoulders") or "").split(":")
            if len(q) == 7:
                found[int(q[0])] = list(map(float, q[1:]))
        has_sh = bool(found)
        for m, v in enumerate(V):
            B = [q.split(":") for q in (v["tracks"] or "").split("|") if q]
            B = [q for q in B if len(q) >= 10 and q[5] == "1"]
            G = [None if x is None else guess(lens[m], yaw[m], pitch[m], x[0][m], x[1][m], x[3][m]) for x in who]
            mine = [None, None]
            for q in B:
                cx, cy, bw, bh = map(float, q[1:5])
                best, far = None, 9.0
                for z, y in enumerate(G):
                    if y is None:
                        continue
                    off = abs(cx - np.clip(y[0], 0, 960)) / max(40.0, y[2] - y[1]) + 0.5 * abs(cy - bh / 2 - np.clip(y[1], 0, 1280)) / max(40.0, y[2] - y[1])
                    if off < far:
                        best, far = z, off
                if best is not None and far < 0.6 and (mine[best] is None or mine[best][1] > far):
                    mine[best] = (q, far)
            for z, x in enumerate(who):
                if x is None or G[z] is None:
                    continue
                y = G[z]
                if not (-200 < y[0] < 1160 and y[1] < 1280 and y[2] > 0):
                    continue
                q = mine[z][0] if mine[z] else None
                row = [t[m], z, *lens[m], yaw[m], pitch[m], roll[m], x[0][m], x[1][m], x[2][m], x[3][m], 1.0 if w else 0.0, *wall]
                if q is None:
                    row += [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
                else:
                    cx, cy, bw, bh = map(float, q[1:5])
                    ps = list(map(float, q[7:10])) if q[7] else None
                    locked = q[0] == v["locked_id"]
                    row += [1, cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2, sure.get(v["seq"], -1.0) if locked else -1.0, ps is not None, *(ps or [0, 0, 0]), locked]
                pic.append(row)
            # the looks for the shoulders, by the node's own rule (pipeline.cpp, look_for_shoulders)
            if has_sh and v["locked_seen"] == "1" and mine[0] and mine[0][0][0] == v["locked_id"]:
                rx = float(v["rx_s"])
                # which pictures were looked at stands in the log when shoulders were found; a look without a find shows only as a gap. (Worked out
                # from the 0.13 s alone, the looks slipped by a picture now and then, and one in four finds was counted as none.)
                f = found.get(int(v["seq"]))
                later = any(int(u["seq"]) in found for u in V[m + 1:m + 3])
                if float(mine[0][0][4]) >= 120 and (f is not None or (rx - last_rx >= 0.13 and not later)):
                    last_rx = rx
                    x = who[0]
                    sh.append([t[m], *lens[m], yaw[m], pitch[m], roll[m], x[0][m], x[1][m], x[2][m], x[3][m], *wall, f is not None, *(f or [0] * 6)])
        # the node's clock: second 0 of it on the simulator's, and how old a picture is against the place the node thinks it was taken from
        start = float(np.median(t - np.array([float(v["rx_s"]) for v in V])))
        N = [r for r in csv.DictReader(open(run)) if r["state"] == "tracking" and r["east_m"]]
        nt, lags = np.array([float(r["t_s"]) for r in N]), []
        for col, key in (("north_m", "n"), ("east_m", "e"), ("pitch_deg", "pitch")):
            y, L = np.array([float(r[col]) for r in N]), np.arange(-0.3, 0.3, 0.004)
            lags.append(float(L[np.argmin([np.mean((np.interp(nt + start + q, T, drone[:, DRONE.index(key)]) - y) ** 2) for q in L])]))
        np.savez_compressed(f"{out}/{name}.npz", start=start, lag=np.array(lags), pic=np.array(pic, np.float32), sh=np.array(sh, np.float32).reshape(-1, len(SH)), drone=drone.astype(np.float32), classifier=np.array([0]))
        return ""
    except Exception as x:  # noqa: BLE001
        return f"{name}: {x!r}"


if __name__ == "__main__":
    out, n = sys.argv[1], int(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    ds = [(d, out) for k in sys.argv[3:] for d in sorted(glob.glob(f"{REPO}/sim/flights/takeoff/{k}/*")) if os.path.exists(d + "/result.json") and os.path.exists(d + "/flight.ulg")]
    with ProcessPoolExecutor(n) as pool:
        bad = [r for r in pool.map(flight, ds) if r]
    print(len(ds), "flights,", len(bad), "left out:", bad[:10])
