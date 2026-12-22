"""Flies cases of tools/one_button/cases/ in the fast simulator, many times each with other errors and starts, and judges them by judge.py's
marks (wiki problem S36).   python3 -P tools/fast_sim/fly.py BUILD LIB STARTS_DIR --n 20 SET[/CASE] ...

BUILD: a folder made by build.sh; LIB: made by library.cpp; STARTS_DIR: rows2bin.py's .drone and .start files (the take-offs and the
autopilot's errors that flights begin with). --n flights a case, seeds from --seed on; the same seed is the same flight in every build.
--set KEY=VALUE for another setting of the node, --off KEY to leave one out; --jobs; --out FILE.json; --trace DIR keeps every picture."""
import argparse
import glob
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO + "/tools/one_button")
import takeoff_case as tc  # noqa: E402

# the node's settings of a hand-over flight, as takeoff_case.fly() gives them; without pictures there is nothing to add noise to
NODE = {"source": "vision", "component": "groundstation", "forward_enabled": "true", "auto_takeoff": "false", "start_offboard": "false", "start_at_home": "false", "standby": "true",
        "image_width": 960, "image_height": 1280, "camera_fx": 979.8, "camera_pitch_deg": -11.62, "camera_above_body_m": 0.045, "camera_ahead_of_body_m": 0.08, "person_height_m": 1.72,
        "follow_standoff_m": 2.5, "hold_alt_m": 2, "engage_height": "goal", "first_look_deg_s": 20, "first_look_s": 45, "first_approach_m_s": 0.8, "takeover_seen_only": "true",
        "takeover_min_empty_s": 0.5, "find_again_s": 30, "escape_unseen_s": 3, "vision_min_period_s": 0.06, "vision_extra_delay_s": 0.15, "run_s": 0, "truth_port": 0, "sim_noise_sd": 0}


def person_line(who, n):
    if "path" in who:
        T = tc.walk(who)
        lap = T[-1][0]
        t, j, out = 0.0, 0, []
        while t < lap:
            while T[j + 1][0] < t:
                j += 1
            p, q = T[j], T[j + 1]
            f = (t - p[0]) / max(1e-9, q[0] - p[0])
            x, y, a = (p[k] + (q[k] - p[k]) * f for k in (1, 2, 3))
            out.append((y, x, 90 - math.degrees(a), tc.sunk(who, t)))
            t += 0.1
            if t > 400:
                break
    else:
        b, lap = math.radians(-who["bearing"]), 1000.0
        x, y = who["away"] * math.cos(b), who["away"] * math.sin(b)
        out = [(y, x, 90 - math.degrees(math.atan2(-y, -x) + math.radians(who.get("turned", 0))), 0.0)] * 2
    return f"person{n} {lap:.3f} " + " ".join(f"{v:.3f}" for r in out for v in r) + "\n"


def case_file(c, start, folder, name):
    t = f"start {start}.drone {open(start + '.start').read().strip()}\nfollow_s {c.get('follow_s', 75)}\n"
    if "times" in c["person"]:          # a timed walk (S46): its second start_s is the moment Follow comes on here
        t += f"walk_at {c['person'].get('start_s', 0)}\n"
    if c.get("wall"):
        w = c["wall"]
        t += f"wall {w['y']} {w['x']} {90 - w.get('turned', 0)} {w['h']}\n"
    t += person_line(c["person"], 0) + (person_line(c["other"], 1) if c.get("other") else "")
    f = f"{folder}/{name}.case"
    open(f, "w").write(t)
    return f


def verdict(set_name, r):
    """judge.py's, and handover()'s 'ok' for walkers"""
    over = r.get("over_head_m")
    if not r.get("still_following"):
        return False
    if set_name.startswith("low"):
        return bool(not r["touch"] and (r["nearest_m"] >= 1.0 or (over or 0) >= 1.0) and r["lowest_m"] >= 1.6)
    return bool(r["seen"] and 1.7 <= r["height_m"] <= 2.3 and not r["touch"] and r["too_near_s"] <= tc.BACK_S[0] and r["too_far_s"] <= tc.BACK_S[1]
                and (over is None or over >= 1.0) and not r["other_m"] < r["distance_m"])


def one(job):
    a, s, k, c, seed, start, folder = job
    name = f"{s}_{k}_{seed}"
    keys = {**NODE, "log_dir": f"{folder}/{name}", **c.get("node", {}), **dict(x.split("=", 1) for x in a.set)}
    for x in a.off:
        keys.pop(x, None)
    keys.pop("detector_server", None)
    os.makedirs(keys["log_dir"], exist_ok=True)
    env = dict(os.environ, FAST_CASE=case_file(c, start, folder, name), FAST_LIB=a.lib, FAST_SEED=str(seed))
    if a.trace:
        env["FAST_TRACE"] = f"{a.trace}/{name}.csv"
    try:
        p = subprocess.run([a.build + "/fast_node", REPO + "/node/config/sim.conf", *(f"{x}={y}" for x, y in keys.items())], capture_output=True, text=True, env=env, timeout=300)
        out = p.stdout
    except subprocess.TimeoutExpired:
        return {"set": s, "case": k, "seed": seed, "error": "longer than 300 s"}
    if a.trace:
        open(f"{a.trace}/{name}.txt", "w").write(out)
        for f in glob.glob(keys["log_dir"] + "/*.csv"):
            shutil.move(f, f"{a.trace}/{name}_{'vision' if f.endswith('_vision.csv') else 'node'}.csv")
    for f in glob.glob(f"{folder}/{name}/*.csv") + [f"{folder}/{name}.case"]:        # its own files only: thousands of flights would fill the memory they lie in
        os.unlink(f)
    m = re.search(r"^FAST (\{.*\})", out, re.M)
    if not m:
        return {"set": s, "case": k, "seed": seed, "error": (out + p.stderr)[-300:]}
    r = json.loads(m[1])
    # when they were first found, and from 15 s after that the longest time too near and too far, as takeoff_case.handover() has it
    e, s0 = re.search(r"\[ *([\d.]+)\].*tracking engaged", out), re.search(r"\[ *([\d.]+)\].*-> tracking", out)
    r["seen"] = bool(e and s0)
    r["first_seen_s"] = round(float(s0[1]) - float(e[1]), 1) if r["seen"] else None
    since, end = (r["first_seen_s"] or 0) + 15, r.get("followed_s", 0)
    near, far = ([max(0.0, b - max(a, since)) for a, b in r.pop(k, [])] for k in ("near", "far"))
    r["too_near_s"], r["too_far_s"] = round(max(near, default=0.0), 1), round(max(far, default=0.0), 1)
    r["in_band_pct"] = round(100 * (1 - (sum(near) + sum(far)) / (end - since)), 1) if end > since else 0.0
    return {"set": s, "case": k, "seed": seed, "start": os.path.basename(start), "ok": verdict(s, r), **r}


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("build"), q.add_argument("lib"), q.add_argument("starts"), q.add_argument("sets", nargs="+")
    q.add_argument("--n", type=int, default=20), q.add_argument("--seed", type=int, default=1), q.add_argument("--jobs", type=int, default=os.cpu_count())
    q.add_argument("--set", action="append", default=[]), q.add_argument("--off", action="append", default=[])
    q.add_argument("--out"), q.add_argument("--trace"), q.add_argument("--quiet", action="store_true")
    a = q.parse_args()
    starts = sorted(f[:-6] for f in glob.glob(a.starts + "/*.drone"))
    if a.trace:
        os.makedirs(a.trace, exist_ok=True)
    t0 = time.time()
    with tempfile.TemporaryDirectory(dir="/dev/shm") as folder:
        jobs = []
        for s in a.sets:
            if s.endswith(".json"):         # a case file elsewhere (the rebuilt real follows are private: sim/flights/real/rebuilt, S46)
                path, only, s = s, "", os.path.basename(s)[:-5]
            else:
                s, _, only = s.partition("/")
                path = f"{REPO}/tools/one_button/cases/{s}.json"
            for k, c in json.load(open(path))["cases"].items():
                if (not only or k == only) and c.get("person") and not c.get("pi"):
                    jobs += [(a, s, k, c, i, random.Random(i * 1009 + 7).choice(starts), folder) for i in range(a.seed, a.seed + a.n)]
        with ThreadPoolExecutor(a.jobs) as pool:
            R = list(pool.map(one, jobs))
    took = time.time() - t0
    for s in dict.fromkeys(r["set"] for r in R):
        S = [r for r in R if r["set"] == s]
        if not a.quiet:
            for k in dict.fromkeys(r["case"] for r in S):
                K = [r for r in S if r["case"] == k]
                G = [r for r in K if "error" not in r]
                worst = lambda key, f: f([r[key] for r in G if r.get(key) is not None] or [float("nan")])  # noqa: E731
                print(f"  {s}/{k}: {sum(r.get('ok', False) for r in K)} of {len(K)} good; lowest {worst('lowest_m', min):.2f}, nearest {worst('nearest_m', min):.2f}, too near {worst('too_near_s', max):.1f} s, "
                      f"too far {worst('too_far_s', max):.1f} s, let go {sum(not r['still_following'] for r in G)}, errors {len(K) - len(G)}")
        n, g = len(S), sum(r.get("ok", False) for r in S)
        print(f"{s}: {g} of {n} good, {100 * g / n:.1f}%  (give or take {196 * math.sqrt(max(g, 1) * max(n - g, 1) / n ** 3):.1f})")
    bad = [r for r in R if "error" in r]
    print(f"{len(R)} flights in {took:.0f} s, {len(R) / took * 3600:.0f} an hour" + (f"; {len(bad)} ERRORS, the first: {bad[0]}" if bad else ""))
    if a.out:
        json.dump(R, open(a.out, "w"))


if __name__ == "__main__":
    main()
