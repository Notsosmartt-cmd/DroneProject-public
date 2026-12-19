"""What a change of the shirt classifiers does to the follow logic, read from the flights of takeoff_case.py (round R043).
    python -I tools/audit/classifier_in_flight.py SET [SET ...]
For each set, from the moment Follow is on: flights good by their own follow mark; the answers on the locked person (target / not target /
can't tell); the lock's trust (evidence, 20 at most): its middle value and the share of time under 5; times the lock was let go or nobody was
followed, seconds without a lock, and the longest; when the wearer was first locked; how the flights were in range. "Nearer the other
person at the end" is the drone's place only, not whom it was locked on: read the vision log for that (R044, walk_10)."""
import csv
import glob
import json
import sys
from statistics import median


def flight(d):
    res = json.load(open(d + "/result.json"))
    h = res["score"].get("handover", {})
    log = [p for p in glob.glob(d + "/run_*.csv") if not p.endswith(("_vision.csv", "_gf.csv"))]
    if not log:
        return None
    on = [float(r["t_s"]) for r in csv.DictReader(open(log[0], newline="")) if r.get("state") and r["state"] != "idle"]
    T = {"t": 0, "n": 0, "c": 0}
    trust, gaps, t0, last, free = [], [], None, None, None
    for r in csv.DictReader(open(log[0][:-4] + "_vision.csv", newline="")):
        if not r.get("done_s") or r.get("tracks") is None or not on:      # the last line of a log can be cut off
            continue
        t = float(r["done_s"])
        if t < on[0] - 2 or t > on[-1]:
            continue
        lid = r["locked_id"]
        if lid in ("", "-1"):
            if t0 is not None and free is None:
                free = t
            continue
        if t0 is None:
            t0 = t - on[0]
        if free is not None:
            gaps.append(t - free)
            free = None
        last = t
        q = next((x.split(":") for x in r["tracks"].split("|") if x.split(":")[0] == lid), None)
        if q and q[5] == "1":
            a, b, c = float(q[7]), float(q[8]), float(q[9])
            T["t" if a >= max(b, c) else "n" if b >= c else "c"] += 1
            trust.append(float(q[6]))
    if free is not None:
        gaps.append(on[-1] - free)
    return {"ok": bool(h.get("ok")), "T": T, "trust": trust, "gaps": gaps, "t0": t0, "other": bool(h.get("nearer_the_other")), "band": h.get("in_band_pct"), "near": h.get("nearest_m"),
            "low": h.get("lowest_m"), "far": h.get("too_far_s"), "name": d.replace("\\", "/").split("/")[-1]}


for s in sys.argv[1:]:
    F = [f for d in sorted(glob.glob(f"sim/flights/takeoff/{s}/*/")) if glob.glob(d + "result.json") for f in [flight(d.rstrip("\\/"))] if f]
    if not F:
        print(f"{s}: nothing flown")
        continue
    n = {k: sum(f["T"][k] for f in F) for k in "tnc"}
    tot, tr, g = max(1, sum(n.values())), [x for f in F for x in f["trust"]], [x for f in F for x in f["gaps"]]
    val = lambda k: [f[k] for f in F if f[k] is not None]  # noqa: E731
    print(f"{s:15s} good {sum(f['ok'] for f in F)} of {len(F)}; locked at all {sum(f['t0'] is not None for f in F)}; nearer the other person at the end {sum(f['other'] for f in F)} | on the followed person: target {100 * n['t'] / tot:.1f}%, not "
          f"{100 * n['n'] / tot:.1f}%, can't tell {100 * n['c'] / tot:.1f}% | trust: middle {median(tr) if tr else 0:.1f}, under 5 for {100 * sum(x < 5 for x in tr) / max(1, len(tr)):.1f}% | without a lock {len(g)} times, {sum(g):.0f} s in all, longest "
          f"{max(g, default=0):.1f} s | in range {median(val('band') or [0]):.0f}%, nearest {min(val('near') or [0]):.2f} m, lowest {min(val('low') or [0]):.2f} m | not good: {[f['name'] for f in F if not f['ok']]}")
