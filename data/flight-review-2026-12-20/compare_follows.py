"""Every real follow on record, before and after the lens-angle fix (F27) and box shift (D20): climbs out of the wearer's way, losses, searches,
where the distance came from, and the wearer cut by the picture's bottom edge. From the Pi's own records only (run_*.csv, _vision.csv, service_*.txt)."""
import csv, glob, re, numpy as np
B = "G:/DroneProject/sim/flights/real/"
FL = [("40 (before)", "field_2026-12-20_follow", "run_20261219_211732", 62.85, 156.85), ("41 (before)", "field_2026-12-20_pole", "run_20261219_213742", 95.34, 128.54),
      ("42 (fixed)", "field_2026-12-20_fix", "run_20261219_235048", 20.20, 39.20), ("43 (fixed)", "field_2026-12-21_fix2", "run_20261220_012735", 114.97, 195.97),
      ("44 (4 m)", "field_2026-12-21_far", "run_20261220_084512", 45.40, 167.40), ("45 (4 m)", "field_2026-12-21_far", "run_20261220_084813", 17.02, 100.02)]
def col(R, k):
    out = []
    for r in R:
        try: out.append(float(r[k]))
        except (TypeError, ValueError): out.append(np.nan)
    return np.array(out)
def rows(path):                       # a record cut off by the power going leaves zero bytes at its end
    return [r for r in csv.DictReader(l for l in open(path, encoding="utf-8", errors="replace") if "\0" not in l)]
print("flight | follow s | held | climbs (a minute) | losses (a minute) | searches | longest lost s | distance from: ground/shoulders/carried/width/other | wearer cut by bottom edge | box bottom within 12 px of edge")
for name, d, run, a, b in FL:
    R = rows(B + d + "/" + run + ".csv"); V = rows(B + d + "/" + run + "_vision.csv")
    svc = open(sorted(glob.glob(B + d + "/service_" + run[4:17] + "*.txt"))[-1], encoding="utf-8", errors="replace").read().replace("\0", "")
    ev = [(float(m.group(1)), m.group(2)) for m in re.finditer(r"\[ *([\d.]+)\] (.*)", svc)]
    inside = lambda x: a <= x < b
    climbs = [x for x, s in ev if inside(x) and "coming at the drone: up" in s]; losses = [x for x, s in ev if inside(x) and "tracking -> lost" in s]
    search = [x for x, s in ev if inside(x) and ("lost -> holding" in s)]; t = col(R, "t_s"); st = np.array([r["state"] for r in R]); f = (t >= a) & (t < b)
    run_lost, longest, x0 = 0, 0, None
    for ti, s in zip(t[f], st[f]):
        if s != "tracking" and x0 is None: x0 = ti
        if s == "tracking" and x0 is not None: longest = max(longest, ti - x0); x0 = None
    src = np.array([r["range_source"] for r in R])[f]; share = lambda k: 100 * np.mean(src == k)
    other = 100 - sum(share(k) for k in ("ground", "shoulders", "carried", "width"))
    vf = [v for v in V if inside(float(v["t_s"]))]; locked = []
    for v in vf:
        for tr in filter(None, v["tracks"].split("|")):
            g = tr.split(":")
            if g[0] == v["locked_id"] and g[5] == "1": locked.append((float(g[2]) + float(g[4]) / 2))
    bot = np.array(locked); m = (b - a) / 60
    print("%-11s | %5.0f | %3.0f%% | %d (%.1f) | %d (%.1f) | %d | %.1f | %.0f/%.0f/%.0f/%.0f/%.0f%% | %.0f%% | %.0f%%" % (name, b - a, 100 * np.mean(st[f] == "tracking"), len(climbs), len(climbs) / m, len(losses), len(losses) / m, len(search), longest,
          share("ground"), share("shoulders"), share("carried"), share("width"), other, 100 * np.mean(bot >= 1265), 100 * np.mean(bot >= 1268)))
    # what the distance said just before each climb
    for x in climbs:
        k = (t > x - 1.2) & (t <= x); print("      climb at %.2f: last 1.2 s used distance %s, from %s, height believed %.1f" % (x, np.round(col(R, "follow_range_m")[k][::3], 1).tolist(), sorted(set(np.array([r["range_source"] for r in R])[k])), np.nanmedian(col(R, "alt_seen_m")[k])))
