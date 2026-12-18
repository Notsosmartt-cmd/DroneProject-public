"""Was a simulated follow disturbed by the PC? Read from the picture times alone, never from how the flight went.

    python -I tools/one_button/steady.py check DIR            exit 0 steady, 1 disturbed, 2 nothing to read (no follow in the case, or it did not fly)
    python -I tools/one_button/steady.py scan SET [SET ...]   one line a set, and every disturbed flight
    python -I tools/one_button/steady.py wait [MINUTES]       returns when the PC has been quiet for a minute (exit 0), or after MINUTES (exit 1)

2026-12-18: a Blender scene that took 15 cores beside the simulator froze the Pi's program for up to 3.3 s (set low6); the node normally
looks 14.5 to 15 times a second with no wait over 0.25 s. Disturbed: any wait between two pictures over MAX_GAP_S, or fewer than MIN_RATE a second."""
import csv
import glob
import os
import sys
import time

MAX_GAP_S, MIN_RATE = 0.5, 13.5
QUIET_CPU = 45.0
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sim", "flights", "takeoff")


def times(d):
    """(pictures a second, longest wait, waits over MAX_GAP_S) from the moment Follow is on to its end; None: nothing to read"""
    run = [p for p in glob.glob(d + "/run_*.csv") if not p.endswith(("_vision.csv", "_gf.csv"))]
    if not run:
        return None
    with open(run[0], newline="") as f:
        on = [float(r["t_s"]) for r in csv.DictReader(f) if r.get("state") and r["state"] != "idle"]
    with open(run[0][:-4] + "_vision.csv", newline="") as f:
        t = [float(r["done_s"]) for r in csv.DictReader(f) if r.get("done_s") and r.get("identity_ms")]
    t = [x for x in t if on and on[0] - 2 <= x <= on[-1]]
    if len(t) < 50:
        return None
    gap = [b - a for a, b in zip(t, t[1:])]
    return (len(t) - 1) / (t[-1] - t[0]), max(gap), sum(g > MAX_GAP_S for g in gap)


def disturbed(m):
    return m[1] > MAX_GAP_S or m[0] < MIN_RATE


def cpu(seconds):
    """the PC's load over this time, percent (Windows)"""
    import ctypes

    def read():
        v = [ctypes.c_ulonglong() for _ in range(3)]
        ctypes.windll.kernel32.GetSystemTimes(*map(ctypes.byref, v))
        return [x.value for x in v]
    a = read()
    time.sleep(seconds)
    idle, kernel, user = (y - x for x, y in zip(a, read()))     # kernel time has the idle time in it
    return 100.0 * (1 - idle / max(1, kernel + user))


def main(a):
    if a[:1] == ["check"]:
        m = times(a[1])
        if m is None:
            return 2
        print(f"{m[0]:.1f} pictures a second, longest wait {m[1]:.2f} s: {'DISTURBED' if disturbed(m) else 'steady'}")
        return int(disturbed(m))
    if a[:1] == ["scan"]:
        for s in a[1:]:
            M = {os.path.basename(d): times(d) for d in sorted(glob.glob(os.path.join(ROOT, s, "*"))) if os.path.isdir(d)}
            M = {k: m for k, m in M.items() if m}
            bad = {k: m for k, m in M.items() if disturbed(m)}
            print(f"{s}: {len(M) - len(bad)} steady, {len(bad)} disturbed" + "".join(f"\n    {k}: {m[0]:.1f} a second, longest wait {m[1]:.2f} s, {m[2]} over {MAX_GAP_S} s" for k, m in bad.items()))
        return 0
    if a[:1] == ["wait"]:
        end, calm = time.time() + 60 * float(a[1] if len(a) > 1 else 240), 0
        while time.time() < end:
            calm = calm + 1 if cpu(10) < QUIET_CPU else 0
            if calm >= 6:
                return 0
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
