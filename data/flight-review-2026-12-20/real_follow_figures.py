"""What the six real follows (flights 40-45) measure, for calibrating the simulators and judging models and data: one table per subject, same method for every flight.
Writes real_follow_figures.json (no GPS, no pictures). MAVENV python (numpy, pyulog). Needs the private folders (data/private_files.json).
Video = the clean video measured on the PC (measure_video.py); "true" distance and height as in metrics.py (wearer 1.80 m, lens +1.0 deg, fy 979.8)."""
import csv, glob, json, re, numpy as np
from pyulog import ULog
R = "G:/DroneProject/sim/flights/real/"; OUT = "G:/DroneProject/data/flight-review-2026-12-20/real_follow_figures.json"; F = 979.8; LENS = 1.0
FL = {40: dict(d="field_2026-12-20_follow", run="run_20261219_211732", log="log_40.ulg", clock=42.49, video=46.84, ab=(62.85, 156.85), vm="video_measured.npz", att="attitude.npz", setup="original (angle believed 22 deg down, no box shift), 2.5 m asked"),
      41: dict(d="field_2026-12-20_pole", run="run_20261219_213742", log="log_41.ulg", clock=74.08, video=80.15, ab=(95.34, 128.54), vm="video_measured.npz", att="attitude.npz", setup="original, 2.5 m asked; other people about"),
      42: dict(d="field_2026-12-20_fix", run="run_20261219_235048", log="log_42.ulg", clock=-0.66, video=10.45, ab=(20.20, 39.20), vm="video_measured.npz", att="attitude.npz", setup="angle and box fix, 2.5 m"),
      43: dict(d="field_2026-12-21_fix2", run="run_20261220_012735", log="log_43.ulg", clock=94.13, video=100.62, ab=(114.97, 195.97), vm="video_measured.npz", att="attitude.npz", setup="angle and box fix, 2.5 m"),
      44: dict(d="field_2026-12-21_far", run="run_20261220_084512", log="log_44.ulg", clock=24.18, video=28.97, ab=(45.40, 167.40), vm="video_measured_44.npz", att="attitude_44.npz", setup="angle and box fix, 4 m; a second person; low sun"),
      45: dict(d="field_2026-12-21_far", run="run_20261220_084813", log="log_45.ulg", clock=-3.69, video=12.80, ab=(17.02, 100.02), vm="video_measured_45.npz", att="attitude_45.npz", setup="angle and box fix, 4 m; a second person; into a low sun; half-charged battery")}
def rows(p): return [r for r in csv.DictReader(l for l in open(p, encoding="utf-8", errors="replace") if "\0" not in l)]
def col(Rr, k):
    o = []
    for r in Rr:
        try: o.append(float(r[k]))
        except (TypeError, ValueError, KeyError): o.append(np.nan)
    return np.array(o)
r2 = lambda x, n=2: None if x is None or not np.isfinite(x) else round(float(x), n)
def pct(v, n=2):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return None if not len(v) else dict(middle=r2(np.median(v), n), p10=r2(np.percentile(v, 10), n), p90=r2(np.percentile(v, 90), n), least=r2(v.min(), n), most=r2(v.max(), n), n=int(len(v)))
HB = [(0, 150), (150, 250), (250, 400), (400, 2000)]; DB = [(0, 2.5), (2.5, 3.2), (3.2, 4), (4, 5), (5, 7), (7, 20)]
ALL = {}; pool = {k: [] for k in ("hb_miss", "hb_id", "db_miss")}
for no, f in FL.items():
    D = R + f["d"] + "/"; a, b = f["ab"]; Rr = rows(D + f["run"] + ".csv"); V = rows(D + f["run"] + "_vision.csv"); out = dict(setup=f["setup"])
    t = col(Rr, "t_s"); st = np.array([r["state"] for r in Rr]); fol = (t >= a) & (t < b); out["follow_s"] = r2(b - a, 1); out["held_share"] = r2(np.mean(st[fol] == "tracking"))
    runs, x0 = [], None                                               # every stretch not tracking
    for ti, s in zip(t[fol], st[fol]):
        if s != "tracking" and x0 is None: x0 = ti
        if s == "tracking" and x0 is not None: runs.append(ti - x0); x0 = None
    if x0 is not None: runs.append(b - x0)
    runs = np.array(runs); out["losses"] = dict(per_minute=r2(len(runs) / (b - a) * 60, 1), under_1s_share=r2(np.mean(runs < 1)), over_5s=int((runs > 5).sum()), lengths_s=pct(runs, 1))
    svc = open(sorted(glob.glob(D + "service_" + f["run"][4:17] + "*.txt"))[-1], encoding="utf-8", errors="replace").read().replace("\0", "")
    ev = [(float(m.group(1)), m.group(2)) for m in re.finditer(r"\[ *([\d.]+)\] (.*)", svc)]; out["climbs_per_minute"] = r2(sum(a <= x < b and "coming at the drone: up" in s for x, s in ev) / (b - a) * 60, 1)
    out["searches"] = sum(a <= x < b and "looking round" in s for x, s in ev)
    tr = fol & (st == "tracking"); out["wearer_speed_along_view_m_s"] = pct(np.abs(col(Rr, "target_along_m_s")[tr]))
    out["forward_command_m_s"] = pct(col(Rr, "forward_cmd_m_s")[tr]); out["yaw_command_deg_s"] = pct(np.abs(col(Rr, "yaw_rate_cmd_deg_s")[tr]), 0)
    out["believed_distance_m"] = pct(col(Rr, "follow_range_m")[tr])
    # vision: people, picture rate, timing, shirt scores
    Vf = [v for v in V if a <= float(v["t_s"]) < b]; vt = np.array([float(v["t_s"]) for v in Vf]); nd = np.array([int(v["n_det"]) if (v["n_det"] or "").isdigit() else 0 for v in Vf])
    idm = col(Vf, "identity_ms"); dm = col(Vf, "detect_ms"); gap = np.r_[np.diff(vt), np.nan]
    out["people_in_view"] = {str(k): r2(np.mean(nd == k)) for k in (0, 1, 2)} | {"3+": r2(np.mean(nd >= 3))}
    out["picture_rate_by_people"] = {str(k): r2(1 / np.nanmedian(gap[nd == k]), 1) for k in (0, 1, 2, 3) if (nd == k).sum() > 20}
    out["identity_ms_by_people"] = {str(k): r2(np.nanmedian(idm[nd == k]), 0) for k in (1, 2, 3) if (nd == k).sum() > 20}
    out["detect_ms"] = pct(dm * (1000 if np.nanmedian(dm) < 1 else 1), 1)
    mine, oth, mine_t = [], [], []
    for v in Vf:
        for trk in filter(None, (v["tracks"] or "").split("|")):
            g = trk.split(":")
            if len(g) >= 10 and g[7]:
                if g[0] == v["locked_id"]: mine.append(float(g[7])); mine_t.append((float(v["rx_s"]), float(g[7]), int(v["n_det"] or 0)))
                else: oth.append(float(g[7]))
    mine, oth = np.array(mine), np.array(oth)
    out["shirt_score"] = dict(wearer_under_half=r2(np.mean(mine < .5)), wearer_middle=r2(np.median(mine)), wearer_n=len(mine), others_over_half=r2(np.mean(oth > .5)) if len(oth) else None, others_n=len(oth))
    # the clean video on the Pi's clock: chip's misses and the wearer's score by size, true distance and height
    z = np.load(D + f["vm"]); bo, kp = z["box"], z["kp"]; pt = z["pts"] - z["pts"][0] + f["video"]; h = bo[:, 3] - bo[:, 1]; see = np.isfinite(bo[:, 0])
    at = np.load(D + f["att"]); P = np.degrees(np.interp(pt, at["t"], at["pitch"])); an = kp[:, 15:17]; an = np.max(np.where(an[:, :, 2] > .5, an[:, :, 1], -1), 1)
    whole = see & (an > 0) & (bo[:, 3] < 1265) & (bo[:, 3] > an - 15) & (bo[:, 3] - an < 120)
    fe = np.tan(np.arctan((bo[:, 3] - 640) / F) - np.radians(P + LENS)); he = np.tan(np.arctan((bo[:, 1] - 640) / F) - np.radians(P + LENS)); dist, high = 1.8 / (fe - he), 1.8 * fe / (fe - he)
    vf = (pt >= a + 8) & (pt < b); j = np.clip(np.searchsorted(vt, pt), 0, max(len(vt) - 1, 0)); chip0 = nd[j] == 0 if len(vt) else np.zeros(len(pt), bool)
    out["true_distance_m"] = pct(dist[vf & whole]); out["true_height_over_feet_m"] = pct(high[vf & whole])
    out["chip_missed_by_person_height_px"] = {}
    for lo, hi in HB:
        m = vf & see & (h >= lo) & (h < hi) & ~(bo[:, 3] > 1265)
        if m.sum() >= 10: out["chip_missed_by_person_height_px"]["%d-%d" % (lo, hi)] = dict(share=r2(chip0[m].mean()), pictures=int(m.sum())); pool["hb_miss"].append((lo, hi, int(chip0[m].sum()), int(m.sum())))
    m = vf & see & (bo[:, 3] > 1265); out["chip_missed_cut_by_bottom_edge"] = dict(share=r2(chip0[m].mean()) if m.sum() else None, pictures=int(m.sum()))
    out["chip_missed_by_true_distance_m"] = {}
    for lo, hi in DB:
        m = vf & whole & (dist >= lo) & (dist < hi)
        if m.sum() >= 10: out["chip_missed_by_true_distance_m"]["%g-%g" % (lo, hi)] = dict(share=r2(chip0[m].mean()), pictures=int(m.sum())); pool["db_miss"].append((lo, hi, int(chip0[m].sum()), int(m.sum())))
    out["pc_sees_nobody_when_chip_sees_nobody"] = r2(np.mean(~see[vf & chip0])) if (vf & chip0).sum() else None
    if mine_t:                                                          # the wearer's score by the person's size in the video, one person in view only
        mt = np.array(mine_t); k = np.clip(np.searchsorted(pt, mt[:, 0]), 0, len(pt) - 1); hh = h[k]; one = (mt[:, 2] == 1) & np.isfinite(hh); out["wearer_score_under_half_by_height_px"] = {}
        for lo, hi in HB:
            m = one & (hh >= lo) & (hh < hi)
            if m.sum() >= 10: out["wearer_score_under_half_by_height_px"]["%d-%d" % (lo, hi)] = dict(share=r2(np.mean(mt[m, 1] < .5)), pictures=int(m.sum())); pool["hb_id"].append((lo, hi, int((mt[m, 1] < .5).sum()), int(m.sum())))
    # the Pixhawk: battery, speed, height steadiness
    u = ULog(D + f["log"], ["battery_status", "vehicle_local_position", "vehicle_attitude"]); d = {x.name: x.data for x in u.data_list}; s0 = float(u.start_timestamp); T = lambda n: (d[n]["timestamp"] - s0) / 1e6 + f["clock"]
    bt = d["battery_status"]; tb = T("battery_status"); bf = (tb >= a) & (tb < b); I = bt["current_a"][bf]; Vv = bt["voltage_v"][bf]
    v0 = float(bt["voltage_v"][np.flatnonzero(bt["voltage_v"] > 5)[0]]); A = np.vstack([I, np.ones_like(I)]).T; sl = np.linalg.lstsq(A, Vv, rcond=None)[0][0]
    out["battery"] = dict(start_v=r2(v0), current_a=pct(I, 1), mah_per_minute=r2((bt["discharged_mah"][bf][-1] - bt["discharged_mah"][bf][0]) / (b - a) * 60, 0), least_v_per_cell=r2(Vv.min() / 3), sag_ohm_fit=r2(-sl, 3))
    lp = d["vehicle_local_position"]; tl = T("vehicle_local_position"); lf = (tl >= a) & (tl < b); out["ground_speed_m_s"] = pct(np.hypot(lp["vx"], lp["vy"])[lf])
    q = d["vehicle_attitude"]; w, x, y, zz = [q["q[%d]" % i] for i in range(4)]; tilt = np.degrees(np.arccos(np.clip(1 - 2 * (x * x + y * y), -1, 1))); ta = T("vehicle_attitude"); out["tilt_deg"] = pct(tilt[(ta >= a) & (ta < b)], 1)
    ALL[str(no)] = out
def poolsum(key):
    s = {}
    for lo, hi, k, n in pool[key]: s.setdefault((lo, hi), [0, 0]); s[(lo, hi)][0] += k; s[(lo, hi)][1] += n
    return {"%g-%g" % kk: dict(share=r2(k / n), pictures=n) for kk, (k, n) in sorted(s.items())}
summary = dict(about=__doc__, flights=ALL, all_flights=dict(chip_missed_by_person_height_px=poolsum("hb_miss"), wearer_score_under_half_by_height_px=poolsum("hb_id"), chip_missed_by_true_distance_m=poolsum("db_miss")))
json.dump(summary, open(OUT, "w", encoding="utf-8"), indent=1); print(json.dumps(summary["all_flights"], indent=0))
for n, o in ALL.items():
    print("%s held %.0f%% losses/min %s under1s %s >5s %s climbs/min %s | speed of wearer %s | true dist %s | height %s | others %s | rate %s | idms %s | shirt<.5 %s others>.5 %s | pc-none %s | bat %s" % (n, 100 * o["held_share"], o["losses"]["per_minute"], o["losses"]["under_1s_share"], o["losses"]["over_5s"], o["climbs_per_minute"], (o["wearer_speed_along_view_m_s"] or {}).get("p90"), (o["true_distance_m"] or {}).get("middle"), (o["true_height_over_feet_m"] or {}).get("middle"), o["people_in_view"], o["picture_rate_by_people"], o["identity_ms_by_people"], o["shirt_score"]["wearer_under_half"], o["shirt_score"]["others_over_half"], o["pc_sees_nobody_when_chip_sees_nobody"], {k: o["battery"][k] for k in ("start_v", "mah_per_minute", "sag_ohm_fit", "least_v_per_cell")} | {"A": o["battery"]["current_a"]["middle"]}))
    print("     chip missed by height", o["chip_missed_by_person_height_px"], "bottom edge", o["chip_missed_cut_by_bottom_edge"], "| wearer score<.5 by height", o.get("wearer_score_under_half_by_height_px"))
