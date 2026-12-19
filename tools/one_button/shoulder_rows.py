"""Recorded follow flights with the wearer's two shoulders drawn in from the simulator's truth, for shoulder_replay.cpp (wiki problem F21).

In WSL, from the repo:  nice -n 19 python3 -P tools/one_button/shoulder_rows.py OUT_DIR SET [SET ...]
FOUND=1: the shoulders the pose model found in that flight, not the true ones.
One text file a flight: height_replay.flight()'s twelve columns, then the shoulders u1 v1 u2 v2 (px, exact), how far the wearer is turned
from facing the drone or their back to it (deg, 0 to 90), the true distance lens to wearer (m), and how far they are down in a crouch (m)."""
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import height_replay as h  # noqa: E402
import takeoff_case as tc  # noqa: E402
from pyulog import ULog  # noqa: E402

APART, UP, AHEAD = 0.344, 1.40, 0.08   # the figure's shoulder joints (walk.dae), the lens ahead of the drone's middle


def rows(d):
    F = h.flight(d)
    who = json.load(open(d + "/result.json"))["case"]["person"]
    g = ULog(d + "/flight.ulg", ["vehicle_local_position_groundtruth"]).data_list[0].data
    t, pitch, yaw = F[:, 0], np.radians(F[:, 3] + h.MOUNT), np.radians(F[:, 10])
    at = lambda v: np.interp(t, g["timestamp"] / 1e6, v)  # noqa: E731
    n, e = at(g["x"]) - g["x"][0] + AHEAD * np.cos(yaw), at(g["y"]) - g["y"][0] + AHEAD * np.sin(yaw)
    N, E = tc.where(who, t)
    if "path" in who:
        T = np.array(tc.walk(who))
        u = np.mod(t, T[-1, 0])
        head = np.interp(u, T[:, 0], np.unwrap(T[:, 3]))            # the simulator's angle: from east, towards north
        down = np.array([tc.sunk(who, x) for x in u])
    else:
        return None
    hn, he = np.sin(head), np.cos(head)
    dist = np.hypot(N - n, E - e)
    turned = np.degrees(np.arccos(np.clip(np.abs((hn * (N - n) + he * (E - e)) / dist), 0, 1)))
    out = []
    for s in (-1, 1):
        dn, de = N - s * he * APART / 2 - n, E + s * hn * APART / 2 - e
        f, r, low = dn * np.cos(yaw) + de * np.sin(yaw), de * np.cos(yaw) - dn * np.sin(yaw), F[:, 2] - (UP - down)
        z = np.maximum(f * np.cos(pitch) - low * np.sin(pitch), 0.05)
        out += [h.W / 2 + h.FX * r / z, h.H / 2 + h.FX * (f * np.sin(pitch) + low * np.cos(pitch)) / z]
    return np.column_stack([F, *out, turned, dist, down])


def found(d, R):
    """the shoulders the pose model found in flight instead of the true ones; turned 0: let through, 90: not. Pictures within 0.35 s after a
    pair let through are left out, as the node goes by the shoulders then"""
    import csv
    V = [v for v in csv.DictReader(open(glob.glob(d + "/run_*_vision.csv")[0])) if v.get("stamp_s")]
    stamp = {v["seq"]: float(v["stamp_s"]) for v in V}
    S = {}
    for v in V:
        q = (v.get("shoulders") or "").split(":")
        if len(q) == 7 and q[0] in stamp and float(q[5]) >= 0.5 and float(q[6]) >= 0.65:
            S[round(stamp[q[0]], 3)] = list(map(float, q[1:5]))
    out, last = [], -9.0
    for r in R:
        q = S.get(round(r[0], 3))
        if q:
            last = r[0]
            out.append([*r[:12], *q, 0.0, *r[17:]])
        elif r[0] - last > 0.35:
            out.append([*r[:16], 90.0, *r[17:]])
    return np.array(out)


def one(a):
    d, out = a
    try:
        R = rows(d)
        if R is None:
            return f"{d}: no path"
        if os.environ.get("FOUND"):
            R = found(d, R)
        np.savetxt(f"{out}/{'_'.join(d.split('/')[-2:])}.txt", R, fmt="%.5f")
        mid = 0.5 * (R[:, 12] + R[:, 14])
        return "", float(np.median(mid - R[:, 4])), float(np.median(np.abs(mid - R[:, 4])) / np.median(R[:, 6]))
    except Exception as x:  # noqa: BLE001
        return f"{d}: {x!r}"


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    ds = [(d, out) for s in sys.argv[2:] for d in sorted(glob.glob(f"{h.REPO}/sim/flights/takeoff/{s}/*")) if os.path.exists(d + "/result.json")]
    with ProcessPoolExecutor(2) as p:
        R = list(p.map(one, ds))
    print(len(ds), "flights;", [r for r in R if isinstance(r, str)])
    ok = np.array([r[1:] for r in R if not isinstance(r, str)])
    print("the drawn shoulders' middle against the recorded box's: median over flights %.1f px, off by %.2f of the box's width" % tuple(np.median(ok, axis=0)))
