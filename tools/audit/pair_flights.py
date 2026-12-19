"""Round R042's close follow and look-alike runs (tools/chain_pair_flights.sh).   python -I tools/audit/pair_flights.py check DIR place|print|line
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


if __name__ == "__main__":
    sys.exit(check(sys.argv[2], sys.argv[3]))
