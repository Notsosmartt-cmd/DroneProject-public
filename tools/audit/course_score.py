"""Score the start and crossing courses (sim/gazebo/course_worlds.py) from flights kept by tools/follow_places.py.

    python -I tools/audit/course_score.py NAME [NAME ...]

Per flight: how long the wearer was whole in the picture before the node first locked on them (L4: under 3 s); how long the
follow lasted and whether the wearer was still locked 15 s after it began (F8); the share of follow time with the wearer's
middle inside the central 60% of the picture (F3: 95%), and the farthest from the middle (1 = the edge). Positions are the
simulator's truth."""
import csv
import glob
import json
import sys
from pathlib import Path

SAVE = Path(__file__).resolve().parents[2] / "sim" / "flights" / "places"
W, H = 960, 1280


def one(d):
    res = json.loads((d / "result.json").read_text(encoding="utf-8"))
    run = next(p for p in d.glob("run_*.csv") if "_vision" not in p.name and "_flow" not in p.name and "_ground" not in p.name)
    with open(str(run)[:-4] + "_vision.csv", newline="") as stream:
        vis = list(csv.DictReader(stream))
    with run.open(newline="") as stream:
        act = [float(r["t_s"]) for r in csv.DictReader(stream) if r["state"] in ("tracking", "lost", "holding")]
    t_seen = t_lock = None
    locks, off = [], []
    for r in vis:
        t = float(r["rx_s"])
        p = next((x.split(":") for x in r["truth"].split("|") if x.startswith("target_blue:")), None)
        if not p:
            continue
        x1, y1, x2, y2 = (float(v) for v in p[2:6])
        whole = p[1] == "1" and x1 > 3 and x2 < W - 3 and y1 > 3 and y2 < H - 3 and float(p[8]) < 10
        locked = int(r["locked_id"]) >= 0
        if whole and t_seen is None:
            t_seen = t
        if locked and t_lock is None:
            t_lock = t
        if act and act[0] <= t <= act[-1]:
            locks.append((t, int(r["locked_seen"])))
            off.append(abs((x1 + x2) / 2 - W / 2) / (W / 2))
    out = dict(flight=d.name, lock_after_s=None if t_lock is None or t_seen is None else round(t_lock - t_seen, 1), lasted_s=res["lasted_s"], end=res["end"],
               nearest_m=res.get("nearest_any_m"))
    if locks:
        w = [s for t, s in locks if act[0] + 12 <= t <= act[0] + 18]
        out["locked_at_15s"] = bool(w) and sum(w) / len(w) > 0.5
        out["central_60_pct"] = round(100 * sum(o <= 0.6 for o in off) / len(off), 1)
        out["farthest"] = round(max(off), 2)
    return out


if __name__ == "__main__":
    for name in sys.argv[1:]:
        print(name)
        for d in sorted((SAVE / name).iterdir()):
            if (d / "result.json").exists() and not d.name.endswith(".part"):
                print("  ", json.dumps(one(d)))
