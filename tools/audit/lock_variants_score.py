"""The table for tools/audit/lock_variants.sh (problem L17).   python -I tools/audit/lock_variants_score.py

Real clips: real_lock_score.py's counts. Simulated video test sets 1 and 2: every picture against the clip's truth.json; the
locked track's centre in the wearer's box, in somebody else's only, or no lock / no box. swaps: the lock goes to another number
because its own has no box. jumps: the followed box's height changes by 1.4 times or more within a second's gap at most."""
import collections
import csv
import glob
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RL = ROOT / "sources/downloads/real_lock"


def tracks(r):
    return {x.split(":")[0]: x.split(":") for x in (r["tracks"] or "").split("|") if x}


def sim(run, clip, truth):
    c, prev = collections.Counter(), None
    for r in csv.DictReader(open(run, newline="")):
        c["swaps"] += "replaces empty" in (r["event"] or "")
        c["drops"] += "drop" in (r["event"] or "")
        fr = truth.get(int(r["seq"]))
        t = tracks(r).get(r["locked_id"]) if r["locked_seen"] == "1" else None
        if t:
            k = int(r["seq"])
            if prev and k - prev[0] <= 15 and not (1 / 1.4 < float(t[4]) / max(1.0, prev[1]) < 1.4):
                c["jumps"] += 1
            prev = (k, float(t[4]))
        if not fr:
            continue
        tgt = next((p for p in fr["people"] if p["target"] and p.get("box_visible")), None)
        c["visible"] += tgt is not None
        if not t:
            continue
        x, y = float(t[1]), float(t[2])
        ins = [p for p in fr["people"] if p.get("box_visible") and p["box_visible"][0] <= x <= p["box_visible"][2] and p["box_visible"][1] <= y <= p["box_visible"][3]]
        c["on" if any(p["target"] for p in ins) else "wrong"] += 1
    return c


names = [p.name for p in sorted((RL / "l17").iterdir()) if p.is_dir() and p.name != "answers"]
names = ["base"] + [n for n in names if n != "base"]
print(f"{'':22s}| real clips: on wearer, on other, swaps, height jumps, drops | video test 1: on, wrong, swaps, jumps, drops | video test 2: the same")
per = {}
for n in names:
    subprocess.run([sys.executable, "-I", str(ROOT / "tools/audit/real_lock_score.py"), "l17/" + n], capture_output=True, check=False)
    f = RL / "l17" / n / "score.json"
    t = collections.Counter()
    for clip, x in (json.loads(f.read_text()) if f.exists() else {}).items():
        t.update({k: v for k, v in x.items() if isinstance(v, int)})
        t["drops"] += sum("drop" in e[1] for e in x["events"])
        per[n, clip] = (x.get("on_wearer", 0), x.get("on_other", 0), x["swaps"], x["height_jumps"])
    line = f"{n:22s}| {t['on_wearer']:4d} of {t['wearer_visible']} ({100 * t['on_wearer'] / max(1, t['wearer_visible']):.1f}%) {t['on_other']:3d} {t['swaps']:4d} {t['height_jumps']:4d} {t['drops']:3d} "
    for v in ("v1_2026-12-05_first_set", "v2_2026-12-10_goal_follow"):
        s = collections.Counter()
        done = 0
        for d in sorted((RL / f"l17_{v}" / n).glob("*")):
            if not (d / "run.done").exists():
                continue
            truth = {f["frame"]: f for f in json.loads((ROOT / f"sim/shirt_render/synthetic_data/videotest_{v}/clips/{d.name}/truth.json").read_text())["frames"]}
            x = sim(glob.glob(str(d / "*_vision.csv"))[0], d.name, truth)
            s.update(x)
            per[n, v[:2] + d.name] = (x["on"], x["wrong"], x["swaps"], x["jumps"])
            done += 1
        line += f"| {100 * s['on'] / max(1, s['visible']):.1f}% {s['wrong']:4d} {s['swaps']:3d} {s['jumps']:3d} {s['drops']:3d} ({done} clips) "
    print(line)
if "--clips" in sys.argv:
    for clip in sorted({c for _, c in per}):
        print(f"{clip:20s}", "  ".join(f"{n[:9]}:{'/'.join(map(str, per.get((n, clip), ())))}" for n in names))
