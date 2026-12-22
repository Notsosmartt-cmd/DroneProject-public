"""The exam of the rebuilt real follows (problem S46): a simulator's flights of one real follow against what the drone did.
    python3 tools/one_button/real_exam.py 40 gazebo SET_FOLDER [SET_FOLDER ...]     Gazebo sets in sim/flights/takeoff/
    python3 tools/one_button/real_exam.py 40 fast TRACE_DIR [...]                   fast-simulator traces (fly.py --trace)
    python3 tools/one_button/real_exam.py 40 real                                    the real flight by this script's own counting (a check)
WSL python3 (numpy, pyulog). The real figures: data/flight-review-2026-12-20/real_follow_figures.json (finding 290).

Marks, written 2026-12-21 before any exam flight was flown (the hand-over's proposal, unchanged). A simulator passes a flight when the middle
of its flights meets every one:
  held             the share of the follow spent tracking, within 10 points
  distance         true distance middle within 0.5 m          (real: from the pictures with the whole person; simulated: the truth every 0.1 s)
  height           true height over the feet middle within 0.25 m
  losses           losses a minute within 30% (at least 0.5 a minute either way, for flights with few)
  climbs           climbs a minute ("coming at the drone: up") within 1
  longest loss     in the same band: under 2 s, 2-10 s, over 10 s
Counted alike in all three: the follow is from "tracking engaged" for the follow's length; a loss is a stretch not tracking; distance and
height from 8 s into it."""
import csv, glob, json, math, os, re, sys
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO + "/tools/one_button")
FIG = json.load(open(REPO + "/data/flight-review-2026-12-20/real_follow_figures.json"))["flights"]
REAL = {40: ("field_2026-12-20_follow", "run_20261219_211732"), 41: ("field_2026-12-20_pole", "run_20261219_213742"), 42: ("field_2026-12-20_fix", "run_20261219_235048"),
        43: ("field_2026-12-21_fix2", "run_20261220_012735"), 44: ("field_2026-12-21_far", "run_20261220_084512"), 45: ("field_2026-12-21_far", "run_20261220_084813")}


def rows(p):
    return list(csv.DictReader(l for l in open(p, encoding="utf-8", errors="replace") if "\0" not in l))


def from_log(R, txt, length):
    """held, losses a minute, longest loss, climbs a minute, the follow's start on the node's clock"""
    e = re.search(r"\[ *([\d.]+)\] tracking engaged", txt)
    if not e:
        return None
    a = float(e[1]); b = a + length
    t = np.array([float(r["t_s"]) for r in R]); st = np.array([r["state"] for r in R]); m = (t >= a) & (t < b)
    runs, x0 = [], None
    for ti, s in zip(t[m], st[m]):
        if s != "tracking" and x0 is None: x0 = ti
        if s == "tracking" and x0 is not None: runs.append(ti - x0); x0 = None
    if x0 is not None: runs.append(b - x0)
    up = sum(a <= float(x) < b for x in re.findall(r"\[ *([\d.]+)\] the wearer is coming at the drone: up", txt))
    span = min(b, t[m].max() if m.any() else a) - a
    return dict(held=float(np.mean(st[m] == "tracking")) if m.any() else 0.0, losses=len(runs) / max(span, 1) * 60, longest=max(runs, default=0.0), climbs=up / max(span, 1) * 60, a=a, span=span)


def band(x):
    return "under 2 s" if x < 2 else "2-10 s" if x <= 10 else "over 10 s"


def gazebo(folder, length):
    from pyulog import ULog
    import takeoff_case as tc
    out = []
    for d in sorted(glob.glob(folder + "/*/")):
        try:
            res = json.load(open(d + "result.json")); R = rows(sorted(glob.glob(d + "run_*[0-9].csv"))[-1]); txt = open(d + "node.txt", errors="replace").read()
        except (OSError, IndexError, ValueError):
            continue
        f = from_log(R, txt, length)
        if not f:
            out.append(dict(case=os.path.basename(d.rstrip("/")), error="never engaged")); continue
        # the simulator's true place (as takeoff_case.handover() has it), not the drone's estimate, which drifts
        u = ULog(d + "flight.ulg", ["vehicle_local_position_groundtruth", "vehicle_status", "vehicle_attitude_groundtruth"]); D = {(x.name, x.multi_id): x.data for x in u.data_list}
        s = D[("vehicle_status", 0)]; ts = s["timestamp"] / 1e6; on = ts[np.argmax(s["nav_state"] == 14)]; arm = ts[np.argmax(s["arming_state"] == 2)]
        g = D[("vehicle_local_position_groundtruth", 0)]; tl = g["timestamp"] / 1e6; ground = np.median(g["z"][tl < arm][-50:]); q = (tl >= on + 8) & (tl < on + length)
        at = D[("vehicle_attitude_groundtruth", 0)]; w, x, y_, z_ = (np.interp(tl[q], at["timestamp"] / 1e6, at["q[%d]" % i]) for i in range(4)); y = np.arctan2(2 * (w * z_ + x * y_), 1 - 2 * (y_ * y_ + z_ * z_))
        wn, we = tc.where(res["case"]["person"], tl[q]); gx, gy = g["x"][q] - g["x"][0], g["y"][q] - g["y"][0]
        cn, ce = gx + .08 * np.cos(y), gy + .08 * np.sin(y)
        f.update(case=os.path.basename(d.rstrip("/")), distance=float(np.median(np.hypot(wn - cn, we - ce))), height=float(np.median(ground - g["z"][q] + .045)))
        out.append(f)
    return out


def fast(folder, length):
    out = []
    for f in sorted(glob.glob(folder + "/*_node.csv")):
        name = f[:-9]; R = rows(f); txt = open(name + ".txt", errors="replace").read(); T = rows(name + ".csv")
        g = from_log(R, txt, length)
        if not g or not T:
            out.append(dict(case=os.path.basename(name), error="never engaged")); continue
        t = np.array([float(x["t"]) for x in T]); end = t.max(); q = (t >= end - length + 8)
        g.update(case=os.path.basename(name), distance=float(np.median(np.array([float(x["distance"]) for x in T])[q])), height=float(np.median(np.array([float(x["height"]) for x in T])[q])))
        out.append(g)
    return out


def judge(no, flights):
    r = FIG[str(no)]; real = dict(held=r["held_share"], distance=r["true_distance_m"]["middle"], height=r["true_height_over_feet_m"]["middle"], losses=r["losses"]["per_minute"],
                                  climbs=r["climbs_per_minute"], longest=r["losses"]["lengths_s"]["most"] if r["losses"]["lengths_s"] else 0.0)
    ok = [x for x in flights if "error" not in x]
    print("flight %d: %d flights, %d never engaged" % (no, len(ok), len(flights) - len(ok)))
    if not ok:
        return False
    mid = {k: float(np.median([x[k] for x in ok])) for k in real}
    tests = dict(held=abs(mid["held"] - real["held"]) <= .10, distance=abs(mid["distance"] - real["distance"]) <= .5, height=abs(mid["height"] - real["height"]) <= .25,
                 losses=abs(mid["losses"] - real["losses"]) <= max(.3 * real["losses"], .5), climbs=abs(mid["climbs"] - real["climbs"]) <= 1, longest=band(mid["longest"]) == band(real["longest"]))
    for k in real:
        spread = np.percentile([x[k] for x in ok], [10, 90])
        print("  %-9s real %6.2f   simulated middle %6.2f (10-90%%: %.2f to %.2f)   %s" % (k, real[k], mid[k], *spread, "pass" if tests[k] else "FAIL"))
    print("  flight %d: %s" % (no, "PASSES" if all(tests.values()) else "fails on " + ", ".join(k for k, v in tests.items() if not v)))
    return all(tests.values())


if __name__ == "__main__":
    no, kind = int(sys.argv[1]), sys.argv[2]
    length = FIG[str(no)]["follow_s"]
    if kind == "real":
        d, run = REAL[no]; D = REPO + "/sim/flights/real/" + d + "/"
        svc = open(sorted(glob.glob(D + "service_" + run[4:17] + "*.txt"))[-1], errors="replace").read().replace("\0", "")
        print(json.dumps({k: round(v, 2) for k, v in from_log(rows(D + run + ".csv"), svc, length).items()}))
    else:
        fl = sum(((gazebo if kind == "gazebo" else fast)(f, length) for f in sys.argv[3:]), [])
        judge(no, fl)
