"""Scores the far* Gazebo sets by tools/audit/results/2026-12-20/far_marks.txt (judge.py's band does not fit a farther follow).
From each flight's result.json (score.handover) and the program's own run log: still following, touch, nearest, over the head, lowest, longest search, distance kept."""
import csv, glob, json, os, sys, statistics as st
R = "G:/DroneProject/sim/flights/takeoff/"
def longest_lost(d):
    f = sorted(glob.glob(d + "/**/run_*.csv", recursive=True)); f = [x for x in f if not x.endswith(("_vision.csv", "_system.csv"))]
    if not f: return None, None, None
    rows = list(csv.DictReader(open(f[-1]))); on = [r for r in rows if r["state"] in ("tracking", "lost", "holding")]
    if not on: return None, None, None
    best, x0 = 0.0, None
    for r in on:
        t = float(r["t_s"])
        if r["state"] != "tracking" and x0 is None: x0 = t
        if r["state"] == "tracking" and x0 is not None: best = max(best, t - x0); x0 = None
    if x0 is not None: best = max(best, float(on[-1]["t_s"]) - x0)
    fr = [float(r["follow_range_m"]) for r in on if r["follow_range_m"] not in ("", "nan") and r["state"] == "tracking"]
    return best, (st.median(fr) if fr else None), sum(r["state"] == "tracking" for r in on) / len(on)
SETS = sys.argv[1:] or ["farnow", "far35_line", "far35_low", "far35_walk", "far40_line", "far40_low", "far40_walk"]
WANT = {"g32": 3.2, "g40": 4.0, "gf1": 2.5}
for s in SETS:
    want = WANT.get(s[:3]) or (2.5 if s == "farnow" else float(s[3] + "." + s[4])); rows = []
    for d in sorted(glob.glob(R + s + "/*/")):
        f = d + "result.json"
        if not os.path.exists(f): continue
        r = json.load(open(f)); h = (r.get("score") or {}).get("handover") or {}
        lost, kept, held = longest_lost(d)
        safe = not h.get("touch") and (h.get("over_head_m") is None or h["over_head_m"] >= 1.0) and ((h.get("lowest_m") or 0) >= 1.6 if s[:3] not in WANT else (h.get("nearest_m") or 9) >= 1.5)
        rows.append(dict(case=os.path.basename(d[:-1]), safe=safe, following=bool(h.get("still_following")), touch=h.get("touch"), over=h.get("over_head_m"), lowest=h.get("lowest_m"), nearest=h.get("nearest_m"),
                         true_dist=(st.median(h["distance_m"]) if isinstance(h.get("distance_m"), list) and h["distance_m"] else h.get("distance_m")), height=(st.median(h["height_m"]) if isinstance(h.get("height_m"), list) and h["height_m"] else h.get("height_m")), longest_lost=lost, kept=kept, held=held, err=r.get("error", "")))
    if not rows: print(s, "no flights yet"); continue
    n = len(rows); g = lambda k: [x[k] for x in rows if x[k] is not None]
    print("%-11s %2d flown | safe %d | still following %d | longest search over 10 s: %d | touched %d | lowest %.2f | nearest %.2f | true distance middle %.2f (asked %.1f) | program's kept middle %.2f | held %.0f%% | true height middle %.2f" % (
        s, n, sum(x["safe"] for x in rows), sum(x["following"] for x in rows), sum((x["longest_lost"] or 0) > 10 for x in rows), sum(bool(x["touch"]) for x in rows),
        min(g("lowest")) if g("lowest") else -1, min(g("nearest")) if g("nearest") else -1, st.median(g("true_dist")) if g("true_dist") else -1, want, st.median(g("kept")) if g("kept") else -1, 100 * st.mean(g("held")) if g("held") else -1, st.median(g("height")) if g("height") else -1))
    for x in rows:
        if not x["safe"] or not x["following"] or (x["longest_lost"] or 0) > 10 or x["err"]: print("     ", x)
