"""Audit helper (2026-12-08): one table from lock replays of several seed models.

    python -I tools/audit/lock_table.py video_relabel video_size192 ...

Each argument names a folder of video_eval.py runs under sim/shirt_render/runs/audit/ that lock_replay.py has replayed
(runs/audit/lock_replay_<folder>.json). Runs are grouped by their name before "_seed". For each lock rule (A the video
test's own, B the node's evidence cap and frame weight, C B plus the node's takeover of a locked track with no box) it
prints every seed and the group mean: pass marks of 5, share of target-visible time locked on the target, the worst
clip's share of back-view time held, wrong-lock events and seconds, and which marks failed.
"""
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "sim" / "shirt_render" / "runs" / "audit"
groups = defaultdict(dict)
for folder in sys.argv[1:]:
    for r in json.loads((OUT / f"lock_replay_{folder}.json").read_text()):
        name, _, seed = r["run"].rpartition("_seed")
        groups[name][seed] = r
for variant, what in (("A", "the video test's own rule"), ("B", "the node's cap and frame weight"), ("C", "B plus takeover of an empty track")):
    print(f"\n== lock rule {variant}: {what}")
    print(f"   {'':16s} {'pass marks':>10s} {'locked on target':>17s} {'worst back hold':>16s} {'wrong locks':>12s} {'wrong-lock s':>13s}")
    for name, runs in groups.items():
        got = [runs[s][variant] for s in sorted(runs)]
        for s, g in zip(sorted(runs), got):
            print(f"   {name[:12]:12s} {s:>3s} {g['marks']:>10s} {g['locked_share'] * 100:16.1f}% {g['worst_back_hold'] * 100:15.1f}% {g['wrong_lock_events']:12d} {g['wrong_lock_s']:13.2f}")
        print(f"   {name[:12]:12s} mean {statistics.mean(int(g['marks'][0]) for g in got):8.1f}/5 {statistics.mean(g['locked_share'] for g in got) * 100:16.1f}% "
              f"{statistics.mean(g['worst_back_hold'] for g in got) * 100:15.1f}% {statistics.mean(g['wrong_lock_events'] for g in got):12.1f} "
              f"{statistics.mean(g['wrong_lock_s'] for g in got):13.2f}   failed: "
              + ("; ".join(f"{k} x{v}" for k, v in Counter(f for g in got for f in g["failed"]).most_common()) or "none"))
