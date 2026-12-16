"""Did the simulated camera stall during a follow?      python -I tools/audit/picture_gaps.py FOLDER [FOLDER ...]   (sets under sim/flights)

The node gets a picture about every 0.13 s. When the PC is overloaded the simulator's pictures stop for seconds while the world goes
on, and the wearer is lost for no fault of the drone's. A follow with a gap over 0.5 s on the follow courses says nothing and is
flown again, whether it passed or failed (wiki finding 214, 2026-12-16)."""
import csv
import glob
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "sim" / "flights"
for s in sys.argv[1:]:
    print(s)
    for d in sorted(p for p in (ROOT / s).iterdir() if p.is_dir()):
        v = glob.glob(str(d / "run_*_vision.csv"))
        if not v:
            continue
        act = [float(r["t_s"]) for r in csv.DictReader(open(v[0].replace("_vision", ""), newline="")) if r["state"] not in ("idle", "stopped", None)]
        rx = [float(r["rx_s"]) for r in csv.DictReader(open(v[0], newline="")) if r["rx_s"]]
        rx = [t for t in rx if act and act[0] - 1 <= t <= act[-1] + 1]
        g = [b - a for a, b in zip(rx, rx[1:])]
        if g:
            print(f"   {d.name:26s} {len(g) / (rx[-1] - rx[0]):4.1f} pictures/s, longest gap {max(g):.2f} s, over 0.5 s: {sum(x > 0.5 for x in g)}"
                  + ("   STALLED" if max(g) > 0.5 else ""))
