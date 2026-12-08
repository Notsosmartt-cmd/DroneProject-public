"""One table from several video_eval.py runs (docs/VIDEO_TEST_PLAN.md, step 8).

    python video_compare.py RUNS_DIR [--md OUT.md]

Reads RUNS_DIR/<run>/summary.json for every run and prints, per run: pass marks met, mean share of target-visible frames
locked on the target, back-view hold, median time to lock, wrong-lock events, any lock in no_target, target track switches,
detector recall of the target, and per-frame classifier agreement with the truth labels (target frames called target,
can't-tell frames called target, not-target frames called target). Then a per-clip table of the share locked on the target.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np


def agg(summary):
    clips = summary["clips"]
    with_target = [m for m in clips if m["has_target"]]
    conf = Counter()
    for m in clips:
        for truth, said in m.get("classifier_vs_truth", {}).items():
            for top, n in said.items():
                conf[(truth, top)] += n

    def rate(truth, top="target"):
        n = sum(v for (t, _), v in conf.items() if t == truth)
        return conf[(truth, top)] / n if n else float("nan")

    ttl = [m["time_to_lock_s"] for m in with_target if m.get("time_to_lock_s") is not None]
    back = [m["locked_share_back_view"] for m in with_target if m.get("locked_share_back_view") is not None]
    nt = next((m for m in clips if m["clip"] == "no_target"), None)
    return {
        "pass marks met": f"{sum(bool(v) for v in summary['verdicts'].values() if v is not None)}/{sum(v is not None for v in summary['verdicts'].values())}",
        "locked on target": np.mean([m["locked_on_target_share"] for m in with_target]),
        "back-view hold": np.mean(back) if back else float("nan"),
        "time to lock s (median)": float(np.median(ttl)) if ttl else float("nan"),
        "never locked (clips)": sum(m.get("first_lock_on_target_s") is None for m in with_target),
        "wrong-lock events": sum(m["wrong_lock_events"] for m in clips),
        "wrong-lock s": sum(m["wrong_lock_s"] for m in clips),
        "re-lock after hiding s": max((h["relock_s"] for m in clips for h in m.get("after_hidden", []) if h["relock_s"] is not None), default=float("nan")),
        "lock in no_target": None if nt is None else nt["any_lock"],
        "target track switches": sum(m.get("target_track_switches", 0) for m in with_target),
        "detector recall": np.mean([m["detector_recall_target"] for m in with_target]),
        "target frames called target": rate("target"),
        "cant-tell frames called target": rate("cant_tell"),
        "not-target frames called target": rate("not_target"),
    }


def main():
    runs_dir = Path(sys.argv[1])
    rows = {}
    per_clip = {}
    for f in sorted(runs_dir.glob("*/summary.json")):
        s = json.loads(f.read_text())
        rows[f.parent.name] = agg(s)
        per_clip[f.parent.name] = {m["clip"]: m.get("locked_on_target_share") if m["has_target"] else ("lock" if m["any_lock"] else "none")
                                   for m in s["clips"]}
    keys = list(next(iter(rows.values())).keys())
    fmt = lambda v: "-" if v is None else (f"{v:.2f}" if isinstance(v, float) else str(v))
    lines = ["| Run | " + " | ".join(keys) + " |", "|" + "---|" * (len(keys) + 1)]
    for name, r in rows.items():
        lines.append(f"| {name} | " + " | ".join(fmt(r[k]) for k in keys) + " |")
    clips = sorted({c for d in per_clip.values() for c in d})
    lines += ["", "| Run | " + " | ".join(clips) + " |", "|" + "---|" * (len(clips) + 1)]
    for name, d in per_clip.items():
        lines.append(f"| {name} | " + " | ".join(fmt(d.get(c)) for c in clips) + " |")
    text = "\n".join(lines)
    print(text)
    if "--md" in sys.argv:
        Path(sys.argv[sys.argv.index("--md") + 1]).write_text(text + "\n")


if __name__ == "__main__":
    main()
