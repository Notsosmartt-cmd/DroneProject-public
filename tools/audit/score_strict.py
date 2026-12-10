"""Audit check (2026-12-08): centring under the strict readings, for any node logs.

    python3 -I tools/audit/score_strict.py run_<stamp>.csv [...]     (in WSL)

tools/score_vision.py reopens its scoring window after every gap of 1 s or more and pins the re-entry sample at 0.25
(audit finding 5). This prints, per run, from the first Offboard row:
  every     worst |error_x| over every tracking sample
  from 0.4  worst over every tracking sample after the first one within 0.4 (window opens once)
  in 0.4    share of tracking samples within 0.4
  true in   share of Offboard rows whose true target position (truth bridge) is within 0.4 of centre
"""
import csv
import os
import sys

W = 1280.0


def strict(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    off = [r for r in rows if r["state"] in ("tracking", "lost", "holding", "stopped")]
    trk = [abs(float(r["error_x"])) for r in off if r["state"] == "tracking"]
    if not trk:
        return None
    first = next(i for i, e in enumerate(trk) if e <= 0.4) if any(e <= 0.4 for e in trk) else len(trk)
    true = [abs((float(r["true_px"]) - W / 2) / (W / 2)) for r in off if r["true_px"]]
    return dict(every=max(trk), from04=max(trk[first:], default=float("nan")),
                in04=sum(e <= 0.4 for e in trk) / len(trk),
                true_in=sum(e <= 0.4 for e in true) / len(true) if true else float("nan"))


def main():
    print("run | every | from 0.4 | in 0.4 | true in 0.4")
    res = []
    for p in sys.argv[1:]:
        s = strict(p)
        if s is None:
            print(f"{os.path.basename(p)} | no tracking")
            continue
        res.append(s)
        print(f"{os.path.basename(p)} | {s['every']:.2f} | {s['from04']:.2f} | {100 * s['in04']:.1f}% | {100 * s['true_in']:.1f}%")
    if res:
        print(f"runs inside 0.4 counting every sample: {sum(s['every'] <= 0.4 for s in res)} of {len(res)}; "
              f"from the first sample within 0.4: {sum(s['from04'] <= 0.4 for s in res)} of {len(res)}; "
              f"tracking samples within 0.4: {100 * min(s['in04'] for s in res):.1f}-{100 * max(s['in04'] for s in res):.1f}%")


if __name__ == "__main__":
    main()
