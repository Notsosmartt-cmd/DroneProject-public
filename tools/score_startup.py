"""Score how tracking starts when the target is well off centre (the start-up overshoot, 2026-12-08).

    python3 -I tools/score_startup.py [--min-offset 0.3] run_<stamp>.csv [...]

Per node log: the target's offset at the first tracking step (e0, raw error_x: where the camera saw it), then over
the next --window seconds of tracking:
  overshoot   furthest the target went to the other side of centre (0 = never crossed), half-widths
  settle s    time from the first tracking step until |error_x| stays within --settle for 1 s
  worst       largest |error_x| after the first time it came within --settle (the scoring window's measure)
Runs whose first offset is below --min-offset are listed but left out of the summary.
"""
import argparse
import csv
import os
import statistics


def score(path, window, settle_band):
    with open(path, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["state"] == "tracking"]
    if not rows:
        return None
    t0 = float(rows[0]["t_s"])
    e0 = float(rows[0]["error_x"])
    rows = [r for r in rows if float(r["t_s"]) - t0 <= window]
    side = 1.0 if e0 >= 0 else -1.0
    overshoot = max([0.0] + [-side * float(r["error_x"]) for r in rows])
    settled_at, inside_since = None, None
    for r in rows:
        t, e = float(r["t_s"]) - t0, abs(float(r["error_x"]))
        if e <= settle_band:
            inside_since = t if inside_since is None else inside_since
            if t - inside_since >= 1.0:
                settled_at = inside_since
                break
        else:
            inside_since = None
    first_in = next((i for i, r in enumerate(rows) if abs(float(r["error_x"])) <= settle_band), None)
    worst = max((abs(float(r["error_x"])) for r in rows[first_in:]), default=float("nan")) if first_in is not None else float("nan")
    return dict(run=os.path.basename(path), e0=e0, overshoot=overshoot, settle=settled_at, worst=worst)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--min-offset", type=float, default=0.3)
    ap.add_argument("--window", type=float, default=10.0)
    ap.add_argument("--settle", type=float, default=0.1)
    ap.add_argument("csv", nargs="+")
    a = ap.parse_args()
    res = [r for r in (score(p, a.window, a.settle) for p in a.csv) if r]
    print("run | first offset | overshoot | settle s | worst after settling")
    for r in res:
        st = f"{r['settle']:.1f}" if r["settle"] is not None else "never"
        print(f"{r['run']} | {r['e0']:+.2f} | {r['overshoot']:.2f} | {st} | {r['worst']:.2f}")
    big = [r for r in res if abs(r["e0"]) >= a.min_offset]
    if big:
        settles = [r["settle"] for r in big if r["settle"] is not None]
        print(f"starts at |offset| >= {a.min_offset}: {len(big)}; overshoot median {statistics.median(r['overshoot'] for r in big):.2f}, "
              f"worst {max(r['overshoot'] for r in big):.2f}; over 0.4 on the far side: {sum(r['overshoot'] > 0.4 for r in big)}; "
              f"settled {len(settles)}/{len(big)}, median {statistics.median(settles) if settles else float('nan'):.1f} s")


if __name__ == "__main__":
    main()
