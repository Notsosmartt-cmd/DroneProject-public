"""Audit check (2026-12-08): replay the saved video-test runs with the lock rule the C++ node uses.

video_eval.py scores clips with an evidence score that has no cap and no frame-gap weight. The node (node/src/vision/
lock.cpp) clamps evidence to +-8 and weights each frame by gap x 30 Hz (1..2). This script recomputes the lock from the
classifier answers saved in each run's log.csv (no detector or classifier is run again) under:
  A  the video test's own rule            (must reproduce the saved result: a check of this script)
  B  + cap +-8 and frame-gap weight       (the node's evidence)
  C  B + takeover of a locked track that has no box (the node's decide() with `matched`)
and scores each with video_eval.measure / verdicts. This is a Python copy of the node's evidence arithmetic run over
the video test's own tracks, not the node itself. Output: sim/shirt_render/runs/audit/lock_replay.json (git-ignored).

    python -I tools/audit/lock_replay.py [RUNS_DIR]       default: runs/video_eval_2026-12-05; another folder of
                                                          video_eval.py runs writes lock_replay_<folder>.json
    python -I tools/audit/lock_detail.py v31a_det1280 v31a_det416_5fps     per-clip detail for chosen runs
"""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
sys.path.insert(0, str(SR))
import video_eval as ve  # noqa: E402

VSET = SR / "synthetic_data" / "videotest_v1_2026-12-05_first_set"
DEFAULT_RUNS = SR / "runs" / "video_eval_2026-12-05"
RUNS = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_RUNS   # another folder of video_eval.py runs
CAP, REF_HZ, MAX_W = 8.0, 30.0, 2.0


def replay(rows_by_frame, frames, dt, variant):
    E, last_seen, last_upd = defaultdict(float), {}, {}
    locked = None
    out = []
    decay_fixed = 0.5 ** (dt / ve.HALF_LIFE_S)
    for fr in frames:
        f, t = fr["frame"], fr["t"]
        rows = rows_by_frame.get(f, [])
        tids = [r["track"] for r in rows]
        for r in rows:
            tid = r["track"]
            llr = max(-ve.CLIP_LLR, min(ve.CLIP_LLR, math.log(max(r["pt"], 1e-6) / max(r["pn"], 1e-6))))
            ev = (1 - r["pc"]) * llr
            if variant == "A":
                E[tid] = E[tid] * decay_fixed + ev
            else:
                if tid in last_upd:
                    gap = max(0.0, t - last_upd[tid])
                    e = E[tid] * 0.5 ** (gap / ve.HALF_LIFE_S)
                    w = max(1.0, min(MAX_W, gap * REF_HZ))
                else:
                    e, w = 0.0, 1.0
                E[tid] = max(-CAP, min(CAP, e + w * ev))
                last_upd[tid] = t
            last_seen[tid] = t
        replacing = None
        if locked is not None:
            gone = t - last_seen.get(locked, -1e9)
            if E[locked] <= ve.DROP_AT or gone > ve.LOST_STOP_S:
                locked = None
            elif variant == "C" and locked not in tids:
                replacing = locked
        if locked is None or replacing is not None:
            cand = [k for k in tids if k != replacing]
            best = max(cand, key=lambda k: E[k], default=None)
            if best is not None and E[best] >= ve.LOCK_ON and all(E[k] <= ve.RIVAL_MAX for k in cand if k != best):
                locked = best
        if locked is not None and locked in tids:
            who = next(r["truth_id"] for r in rows if r["track"] == locked) or "nobody"
        elif locked is not None:
            who = "coasting"
        else:
            who = None
        out.append({**fr, "locked": locked, "locked_who": who})
    return out


def main():
    table = []
    for run in sorted(p for p in RUNS.iterdir() if (p / "summary.json").exists()):
        s = json.loads((run / "summary.json").read_text())
        if s["boxes"] != "detector":
            continue
        res = {"A": [], "B": [], "C": []}
        same = True
        for d in sorted(p for p in run.iterdir() if (p / "frames.json").exists()):
            truth = json.loads((VSET / "clips" / d.name / "truth.json").read_text())
            plan, scenario = truth["plan"], truth["scenario"]
            dt = s["stride"] / plan["fps"]
            target_id = next((pid for pid, p in plan["people"].items() if p["role"] == "target"), None)
            saved = json.loads((d / "frames.json").read_text())
            by = defaultdict(list)
            log = []
            for r in csv.DictReader(open(d / "log.csv")):
                by[int(r["frame"])].append({"track": int(r["track"]), "pt": float(r["p_target"]), "pn": float(r["p_not"]),
                                            "pc": float(r["p_cant"]), "truth_id": r["truth_id"] or None})
                log.append({"truth_label": r.get("truth_label") or None, "top": r.get("top")})
            base = [{k: v for k, v in fr.items() if k not in ("locked", "locked_who")} for fr in saved]
            for variant in res:
                pf = replay(by, base, dt, variant)
                if variant == "A":
                    same = same and all(a["locked"] == b["locked"] for a, b in zip(pf, saved))
                res[variant].append(ve.measure(pf, log, plan, scenario, dt, target_id))
        row = {"run": run.name, "A reproduces saved": same}
        for variant, results in res.items():
            v = ve.verdicts(results)
            bv = [m["locked_share_back_view"] for m in results if m.get("locked_share_back_view") is not None]
            row[variant] = {"marks": f"{sum(bool(x) for x in v.values())}/5",
                            "failed": [k for k, x in v.items() if not x],
                            "wrong_lock_events": sum(m["wrong_lock_events"] for m in results),
                            "wrong_lock_s": round(sum(m["wrong_lock_s"] for m in results), 2),
                            "worst_back_hold": min(bv) if bv else None,
                            "locked_share": round(sum(m["locked_on_target_share"] * m["target_visible_s"] for m in results if m["has_target"]) /
                                                  max(1e-9, sum(m["target_visible_s"] for m in results if m["has_target"])), 3),
                            "lock_in_no_target": next((m["any_lock"] for m in results if m["clip"] == "no_target"), None)}
        table.append(row)
        print(json.dumps(row), flush=True)
    out = SR / "runs" / "audit"
    out.mkdir(parents=True, exist_ok=True)
    name = "lock_replay.json" if RUNS == DEFAULT_RUNS else f"lock_replay_{RUNS.name}.json"
    (out / name).write_text(json.dumps(table, indent=1))


if __name__ == "__main__":
    main()
