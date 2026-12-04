"""Pass/fail table for node runs (SIM_PLAN pass marks).

    python3 -I tools/score_runs.py [--min-s 120] [--band 0.4] run1.csv run2.csv ...

Phase 5 test: the target stays in the central 40% of the frame (|error_x| <= 0.4, error_x being the offset from
the image centre over half the image width) for at least --min-s seconds of tracking, is never lost, and the node
never reaches "stopped". The window starts when the target first enters the band (lock-on); the time from the
start of tracking to lock-on is reported separately as "lock s". --lock-band 0.25 starts it instead when the
target first comes within 0.25 (clearly acquired), for runs where Offboard begins with the target near the band
edge and still moving outward while PX4's yaw rate builds up.
"""
import argparse
import csv
import statistics


def score(path, min_s, band, lock_band=None):
    rows = list(csv.DictReader(open(path, newline="")))
    active = [r for r in rows if r["state"] in ("tracking", "lost", "holding", "stopped")]
    if not active:
        return dict(file=path, ok=False, why="never tracked")
    start = float(active[0]["t_s"])
    lb = band if lock_band is None else lock_band
    lock = next((i for i, r in enumerate(active) if r["state"] == "tracking" and abs(float(r["error_x"])) <= lb), None)
    if lock is None:
        return dict(file=path, ok=False, why="never inside the band")
    lock_s = float(active[lock]["t_s"]) - start
    active = active[lock:]
    t0 = float(active[0]["t_s"])
    t_end = float(active[-1]["t_s"])
    seen = [r for r in active if r["state"] == "tracking"]
    ex = [abs(float(r["error_x"])) for r in seen]
    lost_events = sum(1 for a, b in zip(active, active[1:]) if a["state"] == "tracking" and b["state"] != "tracking")
    stopped = any(r["state"] == "stopped" for r in active)
    dur = t_end - t0
    worst = max(ex) if ex else float("nan")
    ok = dur >= min_s and not stopped and lost_events == 0 and ex and worst <= band
    why = []
    if dur < min_s:
        why.append(f"only {dur:.0f} s")
    if stopped:
        why.append("stopped")
    if lost_events:
        why.append(f"{lost_events} losses")
    if ex and worst > band:
        why.append(f"worst {worst:.2f} > {band}")
    return dict(file=path, ok=ok, dur=dur, lock_s=lock_s, worst=worst, mean=statistics.mean(ex) if ex else float("nan"),
                p95=sorted(ex)[int(0.95 * (len(ex) - 1))] if ex else float("nan"), losses=lost_events,
                why=", ".join(why) or "pass")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-s", type=float, default=120.0)
    ap.add_argument("--band", type=float, default=0.4)
    ap.add_argument("--lock-band", type=float, default=None,
                    help="start the window when |error_x| first falls within this (default: --band)")
    ap.add_argument("csv", nargs="+")
    a = ap.parse_args()
    results = [score(p, a.min_s, a.band, a.lock_band) for p in a.csv]
    print(f"{'run':<28} {'lock s':>6} {'tracked s':>9} {'mean |ex|':>9} {'p95 |ex|':>9} {'worst':>7} {'losses':>6}  result")
    for r in results:
        name = r["file"].rsplit("/", 1)[-1]
        if "dur" not in r:
            print(f"{name:<28} {'':>6} {'':>9} {'':>9} {'':>9} {'':>7} {'':>6}  FAIL ({r['why']})")
            continue
        print(f"{name:<28} {r['lock_s']:6.1f} {r['dur']:9.1f} {r['mean']:9.3f} {r['p95']:9.3f} {r['worst']:7.3f} {r['losses']:6d}  "
              f"{'pass' if r['ok'] else 'FAIL (' + r['why'] + ')'}")
    n = sum(r["ok"] for r in results)
    print(f"{n} of {len(results)} passed")


if __name__ == "__main__":
    main()
