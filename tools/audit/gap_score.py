"""How near did the wearer and the drone come, really? (problem F17)      python -I tools/audit/gap_score.py NAME [NAME ...]

From the simulator's true positions, while the node was flying: the smallest distance over the ground, and the smallest height
of the drone's body over the wearer's head while they were within 0.7 m over the ground. The scorer of the follow measures
along the drone's nose only, which reads near zero for someone who is merely beside it."""
import csv
import glob
import gzip
import json
import math
import sys
from pathlib import Path

SAVE = Path(__file__).resolve().parents[2] / "sim" / "flights" / "places"
HEAD = 1.72
for name in sys.argv[1:]:
    print(name)
    for d in sorted((SAVE / name).glob("place_*")):
        if not (d / "result.json").exists():
            continue
        run = next(p for p in d.glob("run_*.csv") if "_vision" not in p.name and "flow" not in p.name)
        vis = {r["seq"]: float(r["stamp_s"]) for r in csv.DictReader(open(str(run)[:-4] + "_vision.csv", newline=""))}
        act = [vis[r["frame_id"]] for r in csv.DictReader(open(run, newline="")) if r["state"] != "idle" and r["frame_id"] in vis]
        F = [f for f in json.loads(gzip.decompress((d / "flight.json.gz").read_bytes()))["frames"] if act and act[0] <= f["sim_s"] <= act[-1] + 1]
        g = [(math.hypot(f["drone"][0] - f["figures"]["target_blue"][0], f["drone"][1] - f["figures"]["target_blue"][1]), f["drone"][2] - HEAD, f["sim_s"]) for f in F]
        near = min(g)
        under = [h for x, h, _ in g if x < 0.7]
        said = (d / "follow_node_1.txt").read_text(errors="replace")
        res = json.loads((d / "result.json").read_text())
        print(f"   {d.name:26s} lasted {res['lasted_s']:5.1f} s ({res['end'][:24]}); nearest over the ground {near[0]:.2f} m; "
              + (f"over their head with {min(under):.2f} m to spare" if under else "never over them")
              + f"; highest {max(h for _, h, _ in g) + HEAD:.1f} m; went up {said.count('coming at the drone')}")
