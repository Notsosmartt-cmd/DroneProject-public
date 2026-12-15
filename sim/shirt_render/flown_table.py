"""Merge the flown-viewpoint exports of the goal's follow (tools/flown_viewpoints.py) into one joint table for the
version 3.5 camera search (viewpoints.Flown; candidate C5).

    python -I flown_table.py OUT.json EXPORT.json [EXPORT.json ...]

Each export's joint table (distance x camera height x facing, shares of tracking time) is weighted by its tracking
seconds; rows past 30 m (the person far off at the start of a run, problem F8) are left out.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

out, files = sys.argv[1], sys.argv[2:]
acc, total, sources = defaultdict(float), 0.0, []
for f in files:
    d = json.loads(Path(f).read_text(encoding="utf-8"))
    k = d["kinds"].get("follow")
    if not k:
        continue
    s = k["tracking_s_with_target_in_view"]
    total += s
    sources.append({"file": f, "seconds": s})
    for r in k["joint_distance_height_facing"]:
        if r["distance_m"].startswith(">") or "-" not in r["distance_m"]:
            continue
        acc[(r["distance_m"], r["camera_height_m"], r["facing_deg"])] += r["share"] * s
z = sum(acc.values())
rows = [{"distance_m": a, "camera_height_m": b, "facing_deg": c, "share": round(v / z, 5)} for (a, b, c), v in sorted(acc.items(), key=lambda kv: -kv[1])]
Path(out).write_text(json.dumps({"what": "joint table of the goal follow's viewpoints, for viewpoints.Flown", "sources": sources,
                                 "tracking_s": round(total, 1), "joint": rows}, indent=1), encoding="utf-8")
print(len(rows), "cells from", len(sources), "exports,", round(total), "s; top:", rows[:3])
