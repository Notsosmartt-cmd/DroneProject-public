"""How fast the follow moves, reacts and detects, from node logs (run_*.csv and run_*_vision.csv)."""
import csv, glob, math, os, statistics, sys
def q(a, p):
    a = sorted(a); return a[int(p * (len(a) - 1))] if a else float("nan")
def run(base):
    rows = list(csv.DictReader(open(base + ".csv", newline="")))
    vis = list(csv.DictReader(open(base + "_vision.csv", newline="")))
    act = [r for r in rows if r["state"] == "tracking" and r["north_m"]]
    if len(act) < 100: return None
    t0 = float(act[0]["t_s"])
    # frames a second and timing
    vt = [float(r["t_s"]) for r in vis if r["t_s"]]
    fps = (len(vt) - 1) / (vt[-1] - vt[0]) if len(vt) > 2 else float("nan")
    det = [float(r["detect_ms"]) for r in vis if r["detect_ms"]]
    idm = [float(r["identity_ms"]) for r in vis if r["identity_ms"]]
    lat, seen = [], set()
    for r in rows:
        if r["frame_id"] and r["capture_s"] and r["command_sent_s"] and r["frame_id"] not in seen:
            seen.add(r["frame_id"]); lat.append(1000 * (float(r["command_sent_s"]) - float(r["capture_s"])))
    # the drone's own speed over the ground and its turn rate
    T = [float(r["t_s"]) for r in act]; N = [float(r["north_m"]) for r in act]; E = [float(r["east_m"]) for r in act]
    Y = [float(r["yaw_deg"]) for r in act]
    sp, yr = [], []
    j = 0
    for i in range(len(act)):
        while T[i] - T[j] > 0.5: j += 1
        if i > j and T[i] - T[j] > 0.3:
            sp.append(math.hypot(N[i] - N[j], E[i] - E[j]) / (T[i] - T[j]))
            dy = (Y[i] - Y[j] + 180) % 360 - 180
            yr.append(abs(dy) / (T[i] - T[j]))
    fwd = [float(r["forward_cmd_m_s"]) for r in act]
    # stops of the person, from the truth: their place = the drone's place + the true distance along its nose
    vmap = {int(r["seq"]): r for r in vis}
    P = []; used = set()
    for r in act:
        if not r["frame_id"] or int(r["frame_id"]) not in vmap or r["frame_id"] in used: continue
        used.add(r["frame_id"])
        for part in vmap[int(r["frame_id"])]["truth"].split("|"):
            p = part.split(":")
            if p[0] == "target_blue" and p[1] == "1":
                d = float(p[8]); y = math.radians(float(r["yaw_deg"]))
                P.append((float(r["t_s"]), float(r["north_m"]) + d * math.cos(y), float(r["east_m"]) + d * math.sin(y), d, float(r["forward_cmd_m_s"]), float(r["north_m"]), float(r["east_m"])))
    stops = []
    vt_series = []
    j = 0
    for i in range(len(P)):
        while P[i][0] - P[j][0] > 0.75: j += 1
        if i > j and P[i][0] - P[j][0] > 0.3:
            vt_series.append((P[i][0], math.hypot(P[i][1] - P[j][1], P[i][2] - P[j][2]) / (P[i][0] - P[j][0]), i))
    k = 0
    while k < len(vt_series):
        t, v, i = vt_series[k]
        before = [x[1] for x in vt_series if t - 2.0 <= x[0] < t - 0.5]
        after = [x[1] for x in vt_series if t + 0.2 <= x[0] < t + 1.5]
        if v < 0.45 and before and after and statistics.median(before) > 0.8 and min(after) < 0.3 and P[i][3] < 4.5:
            # reaction: first time the forward command is at or under 0.1 m/s; stop: the drone under 0.2 m/s
            t_cmd = next((T[a] for a in range(len(act)) if T[a] >= t and fwd[a] <= 0.1), None)
            t_still = None
            b = 0
            for a in range(len(act)):
                if T[a] < t: continue
                while b < len(act) - 1 and T[b] - T[a] < 0.3: b += 1
                if T[b] - T[a] >= 0.3 and math.hypot(N[b] - N[a], E[b] - E[a]) / (T[b] - T[a]) < 0.2:
                    t_still = T[a]; break
            near = min(x[3] for x in P[i:] if x[0] < t + 4)
            stops.append((P[i][3], (t_cmd - t) if t_cmd else float("nan"), (t_still - t) if t_still else float("nan"), near))
            while k < len(vt_series) and vt_series[k][0] < t + 3.0: k += 1
        else:
            k += 1
    return dict(fps=fps, det=statistics.median(det) if det else float("nan"), idm=statistics.median(idm) if idm else float("nan"),
                lat50=q(lat, .5), lat95=q(lat, .95), sp50=q(sp, .5), sp95=q(sp, .95), spmax=max(sp), yr95=q(yr, .95), yrmax=max(yr),
                fwd95=q(fwd, .95), stops=stops, s=T[-1] - t0)
for folder in sys.argv[1:]:
    for f in sorted(glob.glob(os.path.join(os.path.expanduser(folder), "run_*[0-9].csv"))):
        r = run(f[:-4])
        if not r: continue
        print(f"{os.path.basename(os.path.dirname(f))[-9:]}/{os.path.basename(f)[13:19]} {r['s']:.0f} s | frames a second {r['fps']:.1f} | detector {r['det']:.0f} ms, identity {r['idm']:.1f} ms | "
              f"frame to command {r['lat50']:.0f} ms median, {r['lat95']:.0f} ms 95% | drone speed {r['sp50']:.2f} median, {r['sp95']:.2f} 95%, {r['spmax']:.2f} max m/s | "
              f"turn rate {r['yr95']:.0f} 95%, {r['yrmax']:.0f} max deg/s")
        for d0, tc, ts, near in r["stops"]:
            print(f"      a stop of the person at {d0:.1f} m: forward command at zero after {tc:.2f} s, drone still after {ts:.2f} s, nearest {near:.2f} m")
