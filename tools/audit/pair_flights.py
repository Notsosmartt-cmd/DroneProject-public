"""Round R042's close follow and look-alike runs (tools/chain_pair_flights.sh).   python -I tools/audit/pair_flights.py check DIR place|print|line
                                                                             python -I tools/audit/pair_flights.py score [OUT.txt]
score: the round's three marks, arm by arm (gazebo_lock_review.py for who the lock was on, the flights' own scores for the straight line).
check: was a run disturbed by the PC? Read from the picture times alone (the limits of tools/one_button/steady.py and takeoff_slots.py): no wait
over 0.5 s between two pictures and the simulator at 0.97 of real time or more; print also 13.5 pictures a second (place looks at the Pi's speed,
one picture in 0.13 s, so its rate says nothing); line: a flight of takeoff_case.py, by the same two tools as their own sets. Exit 0 steady, 1 disturbed or nothing to read."""
import csv
import glob
import os
import sys


def run(path):
    with open(path, newline="") as f:
        r = [(float(x["done_s"]), float(x["stamp_s"])) for x in csv.DictReader(f) if x.get("done_s") and x.get("stamp_s") and x.get("identity_ms")]
    with open(path.replace("_vision.csv", ".csv"), newline="") as f:
        on = [float(x["t_s"]) for x in csv.DictReader(f) if x.get("state") and x["state"] not in ("idle", "connect", "takeoff")]
    r = [x for x in r if on and on[0] <= x[0] <= on[-1]]
    if len(r) < 50:
        return None
    t = r[-1][0] - r[0][0]
    return (len(r) - 1) / t, max(b[0] - a[0] for a, b in zip(r, r[1:])), (r[-1][1] - r[0][1]) / t


def line(d):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "one_button"))
    import steady
    from takeoff_slots import speed
    m, v = steady.times(d), speed(d)
    bad = m is None or steady.disturbed(m) or v is None or v < .97
    print(f"{m[0]:.1f}/s, wait {m[1]:.2f} s, speed {v or 0:.3f}" + (" DISTURBED" if bad else "") if m else "no follow to read")
    return int(bad)


def check(d, kind):
    if kind == "line":
        return line(d)
    bad, out = False, []
    files = sorted(glob.glob(d + "/**/run_*_vision.csv", recursive=True))
    for p in files:
        m = run(p)
        if m is None:
            out.append("too short to read")
            continue
        b = m[1] > .5 or m[2] < .97 or (kind == "print" and m[0] < 13.5)
        bad |= b
        out.append(f"{m[0]:.1f}/s, wait {m[1]:.2f} s, speed {m[2]:.3f}" + (" DISTURBED" if b else ""))
    print("; ".join(out) or "no run")
    return int(bad or not files)


def score(out):
    import json
    import re
    import subprocess
    import tempfile
    from concurrent.futures import ThreadPoolExecutor
    here = os.path.dirname(os.path.abspath(__file__))
    root, review = os.path.join(here, "..", "..", "sim", "flights"), [sys.executable, "-I", os.path.join(here, "gazebo_lock_review.py")]
    ARMS, lines = ("now", "torso2", "q3"), []
    say = lambda t="": (print(t, flush=True), lines.append(t))  # noqa: E731

    def read(d):
        with tempfile.TemporaryDirectory() as t:
            text = subprocess.run([*review, d], capture_output=True, text=True, encoding="utf-8").stdout
            subprocess.run([*review, "--split", "--json", t + "/s.json", d], capture_output=True)
            split = next(iter(json.load(open(t + "/s.json")).values()))
        runs = []
        for ln in text.splitlines():
            if m := re.match(r"(run_\S+)\s+on target\s+([\d.]+) s\s+wrong\s+([\d.]+) s.*end: (.*)", ln):
                runs.append({"run": m[1], "on": float(m[2]), "wrong": float(m[3]), "end": m[4], "stretches": []})
            elif m := re.search(r"wrong follow: ([\d.]+)-([\d.]+) s on (\S+)", ln):
                runs[-1]["stretches"].append((round(float(m[2]) - float(m[1]), 1), m[3]))
        return runs, split
    D = {(a, k, n): os.path.join(root, "pairs", a, f"{k}_{n}_logs") for a in ARMS for k in ("place", "print") for n in (1, 2, 3)}
    with ThreadPoolExecutor(3) as ex:
        got = dict(zip(D, ex.map(read, D.values())))
    say("1. straight-line follow, flights good by their own follow mark")
    for a, s in (("now", "line14s"), ("torso2", "pair_torso2"), ("q3", "pair_q3")):
        H = [json.load(open(p))["score"]["handover"] for p in sorted(glob.glob(os.path.join(root, "takeoff", s, "line_*", "result.json")))]
        mid = lambda k: sorted(h[k] for h in H)[len(H) // 2]  # noqa: E731
        say(f"   {a:7s} {sum(bool(h.get('ok')) for h in H)} of {len(H)}; nearer the other person at the end {sum(bool(h.get('nearer_the_other')) for h in H)}; in range {mid('in_band_pct'):.0f}% of the time (median flight, "
            f"least {min(h['in_band_pct'] for h in H):.0f}%); nearest {min(h['nearest_m'] for h in H):.2f} m; too far at most {max(h['too_far_s'] for h in H):.1f} s")
    say("2. close follow, three runs of 100 s")
    for a in ARMS:
        G = [got[a, "place", n] for n in (1, 2, 3)]
        B = [s["split"]["back"] for _, s in G]
        t = sum(b["t"] for b in B)
        say(f"   {a:7s} tracked {', '.join(format(s['tracking_s'], '.0f') for _, s in G)} s; wrong stretches over 1 s {sum(s['events']['wrong stretches >1 s'] for _, s in G)}; from behind ({t:.0f} s): called target "
            f"{100 * sum(b['t'] * b['cls_t'] for b in B) / t:.0f}%, not target {100 * sum(b['t'] * b['cls_n'] for b in B) / t:.1f}%, can't tell {100 * sum(b['t'] * b['cls_c'] for b in B) / t:.0f}%; a run: "
            + ", ".join(f"{100 * b['cls_t']:.0f}%" for b in B) + f"; locked on them {100 * sum(b['t'] * b['on'] for b in B) / t:.0f}%")
    say("3. look-alike in another print, fifteen runs of 125 s")
    for a in ARMS:
        R = [r for n in (1, 2, 3) for r in got[a, "print", n][0]]
        bad = [r for r in R if any(s > 1 for s, _ in r["stretches"])]
        ends = {}
        for r in R:
            ends[r["end"]] = ends.get(r["end"], 0) + 1
        say(f"   {a:7s} runs with over 1 s on somebody else: {len(bad)} of {len(R)}; the stretches: {', '.join(f'{s} s ({w})' for r in bad for s, w in r['stretches'] if s > 1) or 'none'}; "
            f"all wrong time {sum(r['wrong'] for r in R):.1f} s, on the wearer {sum(r['on'] for r in R):.0f} s; runs end: {ends}")
    if out:
        open(out, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "score":
        score(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        sys.exit(check(sys.argv[2], sys.argv[3]))
