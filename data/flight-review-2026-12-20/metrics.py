"""All the figures of a real follow in one place, for review by other agents: metrics_flight40.json / 41 and a second-by-second timeline_flight40.md / 41.

    MAVENV/python metrics.py        (numpy, pyulog). Needs the private folders (data/private_files.json), clock.py run first (attitude.npz, path.npz).
"true" = measured on the clean video on the PC (YOLO11n at 1280, wearer 1.80 m, lens +1.0 degree against the Pixhawk's level, fy 979.8); "believed" = the program's own.
Time: seconds of the video (first picture = 0). No GPS position is read or written: places are metres from where the follow began.
"""
import collections, csv, json, math, sys
import numpy as np
from pyulog import ULog
B = "G:/DroneProject/sim/flights/real/"; OUT = "G:/DroneProject/data/flight-review-2026-12-20/"; F = 979.8; LENS = 1.0
FL = {40: dict(dir=B + "field_2026-12-20_follow/", log="log_40.ulg", run="run_20261219_211732", clock=42.49, video=46.84, follow=(62.85, 156.85), start="2026-12-20 12:32:56", ended="the pilot's land switch"),
      41: dict(dir=B + "field_2026-12-20_pole/", log="log_41.ulg", run="run_20261219_213742", clock=74.08, video=80.15, follow=(95.34, 128.54), start="2026-12-20 13:21:34", ended="the program: wearer not seen for 6 s"),
      42: dict(dir=B + "field_2026-12-20_fix/", log="log_42.ulg", run="run_20261219_235048", clock=-0.66, video=10.45, follow=(20.20, 39.20), start="2026-12-20 15:44:05", ended="the pilot's land switch (first flight with the angle and box fix)"),
      43: dict(dir=B + "field_2026-12-21_fix2/", log="log_43.ulg", run="run_20261220_012735", clock=94.13, video=100.62, follow=(114.97, 195.97), start="2026-12-20 19:09:20", ended="the pilot's sticks (took over), then landed by hand")}
r2 = lambda x, n=2: None if x is None or not np.isfinite(x) else round(float(x), n)
def spread(v, n=2):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return None if not len(v) else dict(middle=r2(np.median(v), n), p10=r2(np.percentile(v, 10), n), p90=r2(np.percentile(v, 90), n), least=r2(v.min(), n), most=r2(v.max(), n), samples=int(len(v)))
def col(R, k): return np.array([float(r[k]) if r.get(k) not in ("", None, "nan") else np.nan for r in R])
for no, f in FL.items():
    D = f["dir"]; R = [r for r in csv.DictReader(l for l in open(D + f["run"] + ".csv", encoding="utf-8", errors="replace") if "\0" not in l)]; V = [r for r in csv.DictReader(l for l in open(D + f["run"] + "_vision.csv", encoding="utf-8", errors="replace") if "\0" not in l)]; u = ULog(D + f["log"]); d = {(x.name, x.multi_id): x.data for x in u.data_list}; s0 = float(u.start_timestamp)
    T = lambda n, i=0: (d[(n, i)]["timestamp"] - s0) / 1e6 + f["clock"]; a, b = f["follow"]; t = col(R, "t_s"); C = lambda k: col(R, k); fol = (t >= a) & (t < b); st = np.array([r["state"] for r in R]); tv = col(V, "rx_s"); vt = col(V, "t_s"); vf = (vt >= a) & (vt < b)
    z = np.load(D + "video_measured.npz"); bo, kp = z["box"], z["kp"]; pt = z["pts"] - z["pts"][0] + f["video"]; at = np.load(D + "attitude.npz"); P = np.degrees(np.interp(pt, at["t"], at["pitch"]))
    lt, lb = [], []; ans = collections.Counter(); oth = collections.Counter(); ids = collections.Counter()
    for v in V:
        for tr in filter(None, v["tracks"].split("|")):
            g = tr.split(":"); mine = g[0] == v["locked_id"]
            if mine and g[5] == "1": lt.append(float(v["rx_s"])); lb.append([float(x) for x in g[1:5]])
            if len(g) >= 10 and g[7] and a <= float(v["t_s"]) < b:
                p = [float(x) for x in g[7:10]]; w = ("shirt", "not the shirt", "unsure")[p.index(max(p))]; (ans if mine else oth)[w] += 1
        if a <= float(v["t_s"]) < b: ids[v["locked_id"]] += 1
    lt, lb = np.array(lt), np.array(lb); j = np.array([np.argmin(np.abs(lt - x)) for x in pt]); cx = (bo[:, 0] + bo[:, 2]) / 2; an = kp[:, 15:17]; an = np.max(np.where(an[:, :, 2] > .5, an[:, :, 1], -1), 1)
    same = (np.abs(lt[j] - pt) < .05) & (np.abs(lb[j, 0] - cx) < 40); whole = same & (an > 0) & (bo[:, 3] < 1265) & (bo[:, 3] > an - 15) & (bo[:, 3] - an < 120)
    fe = np.tan(np.arctan((bo[:, 3] - 640) / F) - np.radians(P + LENS)); he = np.tan(np.arctan((bo[:, 1] - 640) / F) - np.radians(P + LENS)); dist, high = 1.8 / (fe - he), 1.8 * fe / (fe - he); q = whole & (pt >= a + 8) & (pt < b)
    lp = d[("vehicle_local_position", 0)]; tl = T("vehicle_local_position"); lf = (tl >= a) & (tl < b); sp = d[("vehicle_local_position_setpoint", 0)]; ts = T("vehicle_local_position_setpoint"); v = np.hypot(lp["vx"], lp["vy"]); n0, e0 = np.interp(a, tl, lp["x"]), np.interp(a, tl, lp["y"])
    ph = (at["t"] >= a) & (at["t"] < b); tilt = np.degrees(np.arccos(np.clip(np.cos(at["pitch"]) * np.cos(at["roll"]), -1, 1))); yaw = np.unwrap(lp["heading"]); yr = np.degrees(np.gradient(yaw, tl)); m = d[("actuator_motors", 0)]; tm = T("actuator_motors"); mf = (tm >= a) & (tm < b); M = np.array([m["control[%d]" % i][mf] for i in range(4)])
    bat = d[("battery_status", 0)]; tb = T("battery_status"); bf = (tb >= a) & (tb < b); gp = d[("sensor_gps", 0)]; vs = d[("vehicle_status", 0)]; tvs = T("vehicle_status"); ld = d[("vehicle_land_detected", 0)]; tld = T("vehicle_land_detected"); ch = lambda t_, x: [(r2(t_[i] - f["video"], 1), int(x[i])) for i in np.r_[0, np.flatnonzero(np.diff(x.astype(float)) != 0) + 1]]
    off, x0 = [], None
    for ti, s in zip(t[fol], st[fol]):
        if s != "tracking" and x0 is None: x0 = ti
        if s == "tracking" and x0 is not None: off.append((r2(x0 - f["video"], 1), r2(ti - x0, 2))); x0 = None
    if x0 is not None: off.append((r2(x0 - f["video"], 1), r2(b - x0, 2)))
    w = C("forward_cmd_m_s")[fol]; sg = np.sign(w[np.abs(w) > .3]); src = collections.Counter(r["range_source"] for r, k in zip(R, fol) if k); vib = d.get(("vehicle_imu_status", 0)); stp = col(V, "stamp_s")[vf]
    J = dict(flight=no, start=f["start"], log=f["log"], follow_ended_by=f["ended"], time_note="seconds of the video; Pi clock = video + %.2f = log + %.2f" % (f["video"], f["clock"]), modes_nav_state=ch(tvs, vs["nav_state"]), armed_2=ch(tvs, vs["arming_state"]), landed=ch(tld, ld["landed"]),
        follow=dict(seconds=r2(b - a, 1), flown_m=r2(np.hypot(np.diff(lp["x"][lf]), np.diff(lp["y"][lf])).sum(), 0), farthest_from_start_m=r2(np.hypot(lp["x"][lf] - n0, lp["y"][lf] - e0).max(), 1), held_share=r2(np.mean(st[fol] == "tracking"), 3), not_held_start_and_seconds=off),
        height_over_feet_m=dict(asked=2.0, believed=spread(C("alt_seen_m")[fol & (t > a + 8)]), true=spread(high[q]), share_lens_under_head_top=r2(np.mean(high[q] < 1.8)), correction_at_its_2m_limit_share=r2(np.mean(C("alt_bias_est_m")[fol] <= -1.995))),
        distance_m=dict(asked=2.5, believed=spread(C("follow_range_m")[fol & (t > a + 8)]), true=spread(dist[q]), share_in_1_8_to_3_2=r2(np.mean((dist[q] > 1.8) & (dist[q] < 3.2))), believed_from={k: r2(x / max(1, sum(src.values()))) for k, x in src.most_common()}, note="true only where the whole body is in the picture, so nearest moments are missing"),
        camera=dict(pictures_a_second=r2(1 / np.median(np.diff(stp)), 1), longest_gap_s=r2(np.diff(stp).max()), picture_to_answer_ms=spread(1000 * (col(V, "done_s") - tv)[vf], 0), people_in_view=dict(collections.Counter(col(V, "n_det")[vf].astype(int).tolist())), wearer_in_view_share=r2(np.mean(col(V, "locked_seen")[vf] > 0), 3), answers_on_wearer=dict(ans), answers_on_others=dict(oth), locked_track_ids=dict(ids),
            wearer_cut_by_bottom_edge_share=r2(np.mean(bo[same & (pt >= a) & (pt < b), 3] >= 1265)), boxes_too_high_px=dict(under_270_tall=r2(np.median(((bo[:, 1] + bo[:, 3]) / 2 - lb[j, 1])[whole & (bo[:, 3] - bo[:, 1] < 270)]), 0), over_310_tall=r2(np.median(((bo[:, 1] + bo[:, 3]) / 2 - lb[j, 1])[whole & (bo[:, 3] - bo[:, 1] > 310)]), 0)), events=[(r2(float(x["t_s"]) - f["video"], 1), x["event"]) for x, k in zip(V, vf) if k and x["event"] not in ("", "-", "none") and "range jump" not in x["event"]][:40], range_jump_doubts=sum("range jump" in x["event"] for x, k in zip(V, vf) if k)),
        movement=dict(speed_m_s=spread(v[lf]), speed_behind_order_m_s=spread(np.hypot(lp["vx"][lf] - np.interp(tl[lf], ts, sp["vx"]), lp["vy"][lf] - np.interp(tl[lf], ts, sp["vy"]))), climb_most_m_s=r2(-lp["vz"][lf].min()), sink_most_m_s=r2(lp["vz"][lf].max()), nose_deg=spread(np.degrees(at["pitch"][ph]), 1), lean_deg=spread(tilt[ph], 1), turn_deg_s=spread(np.abs(yr[lf]), 0), forward_order_at_2_5_share=r2(np.mean(w >= 2.45)), forward_back_changes_a_minute=r2(60 * np.sum(np.diff(sg) != 0) / (b - a), 0)),
        motors=dict(mean_order=[r2(x) for x in M.mean(1)], p95=[r2(x) for x in np.percentile(M, 95, axis=1)], share_at_full=r2(np.mean(M.max(0) > .98), 4)),
        battery=dict(rest_before_v=r2(bat["voltage_v"][0]), rest_after_v=r2(bat["voltage_v"][-1]), in_follow_v=spread(bat["voltage_v"][bf]), in_follow_a=spread(bat["current_a"][bf], 1), counted_mah=r2(bat["discharged_mah"][-1], 0), lowest_percent_said=r2(100 * bat["remaining"].min(), 0), warning_changes=ch(tb, bat["warning"])[:12]),
        gps=dict(speed_error_m_s=spread(gp["s_variance_m_s"]), place_error_m=spread(gp["eph"]), satellites=spread(gp["satellites_used"], 0)), vibration=None if vib is None else dict(accel_metric=spread(vib["accel_vibration_metric"]), clipping=int(sum(vib["accel_clipping[%d]" % i][-1] - vib["accel_clipping[%d]" % i][0] for i in range(3)))), messages=[(r2((x.timestamp - s0) / 1e6 + f["clock"] - f["video"], 1), x.message.strip()[:110]) for x in u.logged_messages if "logger" not in x.message])
    json.dump(J, open(OUT + "metrics_flight%d.json" % no, "w", encoding="utf-8"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    with open(OUT + "timeline_flight%d.md" % no, "w", encoding="utf-8") as o:
        o.write("# Flight %d, second by second\n\nMade by `metrics.py`. Time is the video's second. True: measured on the clean video; - where the whole body is not in the picture. Places are metres from where the follow began (north, east).\n\n| s | state | mode | true distance | believed | from | true height | believed | barometer | forward ordered | flown | turn ordered deg/s | nose deg | place | people | wearer said to be | volts |\n|" % no + "---|" * 17 + "\n")
        mo = {2: "Position", 4: "Hold", 14: "Follow", 17: "Take-off", 18: "Land"}; end = (T("vehicle_status")[-1])
        for x in np.arange(math.ceil(f["video"]), end, 1.):
            k = int(np.argmin(np.abs(t - x))); n = whole & (np.abs(pt - x) < .5); vi = int(np.argmin(np.abs(vt - x))); c = collections.Counter()
            for v_ in V[max(0, vi - 7):vi + 7]:
                for tr in filter(None, v_["tracks"].split("|")):
                    g = tr.split(":")
                    if g[0] == v_["locked_id"] and len(g) >= 10 and g[7]: p = [float(y) for y in g[7:10]]; c[("shirt", "not the shirt", "unsure")[p.index(max(p))]] += 1
            nm = lambda y, dgt=1: "-" if not np.isfinite(y) else "%.*f" % (dgt, y); g = lambda key: float(R[k][key]) if R[k][key] not in ("", "nan") else np.nan; i = int(np.searchsorted(tvs, x)) - 1
            o.write("| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s, %s | %s | %s | %s |\n" % (round(x - f["video"]), R[k]["state"], mo.get(int(vs["nav_state"][max(i, 0)]), "?"), nm(np.median(dist[n])) if n.sum() > 2 else "-", nm(g("follow_range_m")), R[k]["range_source"], nm(np.median(high[n])) if n.sum() > 2 else "-", nm(g("alt_seen_m")), nm(g("alt_m")), nm(g("forward_cmd_m_s")), nm(np.interp(x, tl, v)), nm(g("yaw_rate_cmd_deg_s"), 0), nm(np.degrees(np.interp(x, at["t"], at["pitch"])), 0), nm(np.interp(x, tl, lp["x"]) - n0), nm(np.interp(x, tl, lp["y"]) - e0), V[vi]["n_det"], c.most_common(1)[0][0] if c else "-", nm(np.interp(x, tb, bat["voltage_v"]), 2)))
    print(no, json.dumps({k: J[k] for k in ("follow", "height_over_feet_m", "distance_m", "movement", "motors", "vibration")}, default=str)[:1500]); print("   camera", json.dumps(J["camera"], default=str)[:1300])
