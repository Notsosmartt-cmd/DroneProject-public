"""One line of results for one simulated follow, against the simulator's truth, from its saved folder (tools/follow_places.py):

    python -I tools/audit/follow_place_score.py RUN_DIR STANDOFF_M [FLIGHT.json]      prints one JSON object
"""
import collections
import csv
import glob
import json
import math
import os
import re
import sys

import numpy as np

d, so = sys.argv[1], float(sys.argv[2])
out = {"lasted_s": 0.0, "end": "never started following", "node_crashed": 0}
txt = open(os.path.join(d, "follow_node_1.txt"), errors="replace").read() if os.path.exists(os.path.join(d, "follow_node_1.txt")) else ""
out["node_crashed"] = int("dumped core" in txt)
runs = [x for x in glob.glob(d + "/run_*.csv") if re.search(r"\d\.csv$", x)]
if not runs or "no autopilot on" in txt:        # the simulator was not there: no flight, to be tried again
    print(json.dumps(dict(out, end="no log")))
    sys.exit()
R = [r for r in csv.DictReader(open(runs[0], newline="")) if r["state"] == "tracking"]
V = list(csv.DictReader(open(runs[0][:-4] + "_vision.csv", newline="")))
if not R:
    print(json.dumps(out))
    sys.exit()
t0, t1 = float(R[0]["t_s"]), float(R[-1]["t_s"])
out["lasted_s"] = round(t1 - t0, 1)
m = re.search(r"-> stopped \(([^)]*)", txt)
out["end"] = m.group(1) if m else "ran to the end" if "run time reached" in txt else "stopped"


def wearer(v):
    return next((p.split(":") for p in v["truth"].split("|") if p.startswith("target_blue:")), None)


D, wrong = [], 0
for a, b in zip(V, V[1:]):
    t, p = float(a["rx_s"]), wearer(a)
    if t0 <= t <= t1 and p:
        D.append((t, float(p[8]), int(a["locked_seen"] or 0), int(p[1])))
        # locked on a box whose middle is not inside the wearer's true box
        q = next((q.split(":") for q in a["tracks"].split("|") if q and q.split(":")[0] == a["locked_id"]), None)
        if q and a["locked_seen"] == "1":
            x = sorted((float(p[2]), float(p[4])))
            if not x[0] - 60 <= float(q[1]) <= x[1] + 60:
                wrong += min(0.5, float(b["rx_s"]) - t)
D = np.array(D)
i = int(np.argmax(D[:, 1] <= so + 0.7)) if (D[:, 1] <= so + 0.7).any() else 0
x = D[i:, 1]
pct = lambda a: round(100 * float(np.mean(a)), 1)  # noqa: E731
out.update(mean_m=round(float(x.mean()), 2), sd_m=round(float(x.std()), 2), nearest_m=round(float(x.min()), 2),
           in_band_pct=pct(np.abs(x - so) <= 0.7), far_pct=pct(x > so + 0.7), near_pct=pct(x < so - 0.7), under_1m_pct=pct(x < 1.0),
           seen_pct=pct(D[i:, 2] > 0), wrong_s=round(wrong, 1))
# the nearest the drone came from the start of the follow to the end of the log: after a loss it can drift on (0.26 m once)
after = [float(p[8]) for v in V if float(v["rx_s"]) >= t0 for p in [wearer(v)] if p]
if D[:, 1].min() <= so + 0.7 or after:
    out["nearest_any_m"] = round(min(after), 2)
src = collections.Counter(r["range_source"] for r in R)
n = sum(src.values())
out["from_feet_pct"] = round(100 * (src["ground"] + src["ground_only"]) / n, 1)
byseq, seen, E = {r["seq"]: r for r in V}, set(), []
for r in R:
    if r["frame_id"] in seen or r["frame_id"] not in byseq or r["range_m"] in ("", "nan") or float(r["range_m"]) <= 0:
        continue
    seen.add(r["frame_id"])
    p = wearer(byseq[r["frame_id"]])
    if p and p[1] == "1":
        E.append((float(p[8]), float(r["range_m"]) - float(p[8])))
E = np.array(E)
if len(E):
    c = E[E[:, 0] < 2.5]
    out.update(range_err_m=round(float(E[:, 1].mean()), 2), range_sd_m=round(float(E[:, 1].std()), 2))
    if len(c) > 5:
        out.update(close_frames=len(c), close_err_m=round(float(c[:, 1].mean()), 2), close_over_95_m=round(float(np.percentile(c[:, 1], 95)), 2),
                   close_over_worst_m=round(float(c[:, 1].max()), 2))
if len(sys.argv) > 3 and os.path.exists(sys.argv[3]):
    F = json.load(open(sys.argv[3]))["frames"]
    rx = np.array([float(r["rx_s"]) for r in V])
    st = np.array([float(r["stamp_s"]) for r in V])
    o = np.argsort(rx)
    ft = np.array([f["sim_s"] for f in F])
    P = np.array([f["drone"] for f in F])
    a, b = np.interp([min(t0 + 8, t1), t1], rx[o], st[o])
    k = (ft >= a) & (ft <= b)
    if k.any():
        z = P[k, 2] + 0.24
        out.update(lens_mean_m=round(float(z.mean()), 2), lens_min_m=round(float(z.min()), 2), lens_max_m=round(float(z.max()), 2))
    w, qx, qy, qz = P[:, 3:].T
    yaw = np.unwrap(np.arctan2(2 * (w * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz)))
    H = []
    for r in R[::5]:
        s = np.interp(float(r["t_s"]), rx[o], st[o])
        H.append((float(r["t_s"]) - t0, (float(r["yaw_deg"]) - (90 - math.degrees(np.interp(s, ft, yaw))) + 180) % 360 - 180))
    H = np.array(H)
    out.update(heading_err_start_max_deg=round(float(np.abs(H[H[:, 0] < 12, 1]).max()), 1), heading_err_mean_deg=round(float(H[:, 1].mean()), 1))
    g = runs[0][:-4] + "_gf.csv"
    if os.path.exists(g):
        G = [r for r in csv.DictReader(open(g, newline="")) if float(r["span_s"]) > 0 and t0 < float(r["t_s"]) < t1]
        if G:
            s1 = np.interp([float(r["t_s"]) for r in G], rx[o], st[o])
            sp = np.array([float(r["span_s"]) for r in G])
            tv = np.stack([(np.interp(s1, ft, P[:, j]) - np.interp(s1 - sp, ft, P[:, j])) / sp for j in (0, 1)], 1)
            # the estimate is in PX4's heading: compare sizes and the error with the heading's own error taken out
            h = np.radians(np.interp([float(r["t_s"]) - t0 for r in G], H[:, 0], H[:, 1]))
            e, nn = np.array([float(r["ve"]) for r in G]), np.array([float(r["vn"]) for r in G])
            ev = np.stack([e * np.cos(h) - nn * np.sin(h), e * np.sin(h) + nn * np.cos(h)], 1)
            out.update(flow_estimates=len(G), flow_err_m_s=round(float(np.linalg.norm(ev - tv, axis=1).mean()), 3),
                       flow_scale=round(float((ev * tv).sum() / (tv ** 2).sum()), 3))
print(json.dumps(out))
