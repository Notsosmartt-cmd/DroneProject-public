"""Height held in follow runs, run by run (problem F4: height from the picture). Run in WSL or Windows:

    python3 -I tools/audit/height_report.py <target height m> <log folder> [more folders]

Reads every run_<stamp>.csv below the folders (node logs with the height columns added 2026-12-09) and prints, for the
time the node was tracking from 10 s after it engaged:
  true height     PX4's height above home (alt_m): lowest, median, highest, and the share of time within 0.3 m of the
                  target height. In simulation PX4's height is the truth to a few centimetres.
  height read     what the node worked with at the end (alt_seen_m: PX4's plus any simulated error, less the
                  correction from the picture)
  error given     the simulated error at the end of the run (sim_alt_bias_m, sim_alt_drift_m_s)
  correction      the difference the picture gave at the end (alt_bias_est_m), and the camera height read from the
                  picture over the run (cam_height_pic_m: median)
"""
import csv
import glob
import os
import statistics
import sys


def report(path, target):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or "alt_m" not in rows[0]:
        return None
    act = [r for r in rows if r["state"] in ("tracking", "lost", "holding")]
    if not act:
        return None
    t0 = float(act[0]["t_s"])
    use = [r for r in act if r["state"] == "tracking" and float(r["t_s"]) - t0 >= 10 and r["alt_m"]]
    if not use:
        return None
    alt = [float(r["alt_m"]) for r in use]
    last = use[-1]
    seen, bias = float(last["alt_seen_m"]), float(last["alt_bias_est_m"] or 0)
    given = seen + bias - float(last["alt_m"])
    pic = [float(r["cam_height_pic_m"]) for r in use if r.get("cam_height_pic_m")]
    return dict(s=float(act[-1]["t_s"]) - t0, lo=min(alt), mid=statistics.median(alt), hi=max(alt),
                near=sum(abs(a - target) <= 0.3 for a in alt) / len(alt), seen=seen, given=given, bias=bias,
                pic=statistics.median(pic) if pic else float("nan"))


def main():
    target = float(sys.argv[1])
    print(f"target height {target:g} m")
    print("run | s | true height lowest / median / highest m | within 0.3 m | error given at the end m | correction at the end m | "
          "camera height from the picture (median) m")
    for folder in sys.argv[2:]:
        for path in sorted(glob.glob(os.path.join(os.path.expanduser(folder), "**", "run_*[0-9].csv"), recursive=True)):
            r = report(path, target)
            name = os.path.basename(path)[13:19]
            if r is None:
                print(f"{name} | no tracking rows with height columns")
                continue
            print(f"{name} | {r['s']:.0f} | {r['lo']:.2f} / {r['mid']:.2f} / {r['hi']:.2f} | {100 * r['near']:.0f}% | {r['given']:+.2f} | "
                  f"{r['bias']:+.2f} | {r['pic']:.2f}")


if __name__ == "__main__":
    main()
