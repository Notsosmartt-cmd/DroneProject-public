"""Vision track step 1 (2026-12-08): search lock-and-remember rules on saved video-test runs.

Every saved run of video_eval.py keeps each track's classifier answers frame by frame (log.csv), so a lock rule can be
replayed in a few seconds without running the detector or classifier again (as lock_replay.py does for the node's
rule). This script replays a grid of rules over chosen run folders and scores each with video_eval's own measures and
pass marks. It is a Python copy of the lock arithmetic over the video test's own tracks (Ultralytics ByteTrack), not the
node's tracker; a rule chosen here is then put into node/src/vision/lock.cpp and checked with the node's own code.

Rule parameters (the node today: per_second=False, cap 8, clip_pos 3, clip_neg 3, lock_on 4, rival 2, drop -3, hold 0):
  per_second  evidence weighted by the time since the track's last update (seconds x rate) instead of per frame
  rate        with per_second: evidence units per second of steady answers (30 = the node's per-frame weight at 30 fps)
  cap         evidence clamped to +-cap
  clip_pos    a frame's log-odds clipped to at most +clip_pos
  clip_neg    and at least -clip_neg (a smaller clip_neg makes one confident "not target" frame count for less)
  lock_on     evidence needed to lock, with no rival above `rival`
  drop        a locked track is dropped when its evidence falls to `drop` ...
  hold        ... and has stayed at or below it for `hold` seconds (0 = at once)

    python -I tools/audit/lock_search.py RUN_FOLDER [RUN_FOLDER ...] [--top 15] [--fine] [--rules RULES.json]

RUN_FOLDER: folders of video_eval.py runs under sim/shirt_render/runs/ (e.g. audit/video_relabel). Writes
sim/shirt_render/runs/audit/lock_search.json (git-ignored).
"""
import csv
import itertools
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
NODE = dict(per_second=False, rate=30.0, cap=8.0, clip_pos=3.0, clip_neg=3.0, lock_on=4.0, rival=2.0, drop=-3.0, hold=0.0)
UNCAPPED = dict(NODE, cap=1e9)                       # the video test's own rule (no cap, no frame weight) is variant A


def load(run_dirs):
    runs = []
    for folder in run_dirs:
        for run in sorted(p for p in (SR / "runs" / folder).iterdir() if (p / "summary.json").exists()):
            s = json.loads((run / "summary.json").read_text())
            if s["boxes"] != "detector":
                continue
            clips = []
            for d in sorted(p for p in run.iterdir() if (p / "frames.json").exists()):
                truth = json.loads((VSET / "clips" / d.name / "truth.json").read_text())
                plan, scenario = truth["plan"], truth["scenario"]
                by, log = defaultdict(list), []
                for r in csv.DictReader(open(d / "log.csv")):
                    by[int(r["frame"])].append({"track": int(r["track"]), "pt": float(r["p_target"]), "pn": float(r["p_not"]),
                                                "pc": float(r["p_cant"]), "truth_id": r["truth_id"] or None})
                    log.append({"truth_label": r.get("truth_label") or None, "top": r.get("top")})
                base = [{k: v for k, v in fr.items() if k not in ("locked", "locked_who")} for fr in json.loads((d / "frames.json").read_text())]
                clips.append(dict(by=by, base=base, log=log, plan=plan, scenario=scenario, dt=s["stride"] / plan["fps"],
                                  target=next((pid for pid, p in plan["people"].items() if p["role"] == "target"), None)))
            runs.append((f"{folder}/{run.name}", clips))
    return runs


def replay(by, frames, dt, p):
    E, last_seen, last_upd, low_since = defaultdict(float), {}, {}, {}
    locked, out = None, []
    for fr in frames:
        f, t = fr["frame"], fr["t"]
        rows = by.get(f, [])
        tids = [r["track"] for r in rows]
        for r in rows:
            tid = r["track"]
            llr = math.log(max(r["pt"], 1e-6) / max(r["pn"], 1e-6))
            ev = (1 - r["pc"]) * max(-p["clip_neg"], min(p["clip_pos"], llr))
            if tid in last_upd:
                gap = max(0.0, t - last_upd[tid])
                e = E[tid] * 0.5 ** (gap / ve.HALF_LIFE_S)
                rate = p["rate"] if ev >= 0 else p.get("rate_neg", p["rate"])
                w = gap * rate if p["per_second"] else max(1.0, min(2.0, gap * 30.0))
            else:
                rate = p["rate"] if ev >= 0 else p.get("rate_neg", p["rate"])
                e, w = 0.0, (dt * rate if p["per_second"] else 1.0)
            E[tid] = max(-p["cap"], min(p["cap"], e + w * ev))
            last_upd[tid] = last_seen[tid] = t
            if E[tid] <= p["drop"]:
                low_since.setdefault(tid, t)
            else:
                low_since.pop(tid, None)
        if locked is not None:
            gone = t - last_seen.get(locked, -1e9)
            low = locked in low_since and t - low_since[locked] >= p["hold"]
            if low or gone > ve.LOST_STOP_S:
                locked = None
        if locked is None:
            best = max(tids, key=lambda k: E[k], default=None)
            if best is not None and E[best] >= p["lock_on"] and all(E[k] <= p["rival"] for k in tids if k != best):
                locked = best
        if locked is not None and locked in tids:
            who = next(r["truth_id"] for r in rows if r["track"] == locked) or "nobody"
        elif locked is not None:
            who = "coasting"
        else:
            who = None
        out.append({**fr, "locked": locked, "locked_who": who})
    return out


def score(runs, p):
    rows = []
    for name, clips in runs:
        res = [ve.measure(replay(c["by"], c["base"], c["dt"], p), c["log"], c["plan"], c["scenario"], c["dt"], c["target"]) for c in clips]
        v = ve.verdicts(res)
        bv = [m["locked_share_back_view"] for m in res if m.get("locked_share_back_view") is not None]
        tv = sum(m["target_visible_s"] for m in res if m["has_target"])
        rows.append({"run": name, "marks": sum(bool(x) for x in v.values()), "failed": [k for k, x in v.items() if not x],
                     "worst_back": min(bv) if bv else None,
                     "locked": sum(m["locked_on_target_share"] * m["target_visible_s"] for m in res if m["has_target"]) / max(tv, 1e-9),
                     "wrong_events": sum(m["wrong_lock_events"] for m in res), "wrong_s": sum(m["wrong_lock_s"] for m in res),
                     "no_target_lock": next((m["any_lock"] for m in res if m["clip"] == "no_target"), None)})
    return rows


def summary(rows):
    n = len(rows)
    return {"runs": n, "all_marks": sum(r["marks"] == 5 for r in rows), "marks_mean": round(sum(r["marks"] for r in rows) / n, 2),
            "worst_back_min": round(min(r["worst_back"] for r in rows), 3), "worst_back_mean": round(sum(r["worst_back"] for r in rows) / n, 3),
            "locked_mean": round(sum(r["locked"] for r in rows) / n, 3), "wrong_events": sum(r["wrong_events"] for r in rows),
            "wrong_s": round(sum(r["wrong_s"] for r in rows), 2), "no_target_locks": sum(bool(r["no_target_lock"]) for r in rows)}


def main():
    args = sys.argv[1:]
    top = 15
    if "--top" in args:
        k = args.index("--top")
        top, args = int(args[k + 1]), args[:k] + args[k + 2:]
    fine = "--fine" in args
    args = [a for a in args if a not in ("--fine", "--asym")]
    rules_file = None
    if "--rules" in args:
        k = args.index("--rules")
        rules_file, args = args[k + 1], args[:k] + args[k + 2:]
    runs = load(args)
    if rules_file:            # score given rules run by run (a check on runs the rules were not chosen on)
        for p in [NODE] + json.loads(Path(rules_file).read_text()):
            rows = score(runs, p)
            s = summary(rows)
            label = "the node's rule today" if p is NODE else f"rate {p['rate']} cap {p['cap']} clip- {p['clip_neg']} drop {p['drop']} hold {p['hold']}"
            print()
            print(f"{label}: all 5 marks {s['all_marks']}/{s['runs']}, worst back min {s['worst_back_min']}, wrong {s['wrong_events']} "
                  f"({s['wrong_s']} s), no-target locks {s['no_target_locks']}")
            for r in rows:
                print(f"   {r['run']:40s} {r['marks']}/5  worst back {r['worst_back']:.2f}  locked {r['locked']:.3f}  wrong {r['wrong_events']} "
                      f"({r['wrong_s']:.2f} s)  failed: {'; '.join(r['failed']) or 'none'}")
        return
    print(f"{len(runs)} runs: " + ", ".join(n for n, _ in runs))
    grid = []
    if "--asym" in sys.argv:   # faster for "target" answers than for "not target" ones
        for rate, rate_neg, cap, clip_neg, drop in itertools.product((8.0, 15.0, 30.0), (3.0, 4.0, 6.0), (12.0, 20.0),
                                                                     (1.0, 1.5, 3.0), (-3.0, -6.0)):
            grid.append(dict(NODE, per_second=True, rate=rate, rate_neg=rate_neg, cap=cap, clip_neg=clip_neg, drop=drop, hold=0.0))
    elif fine:      # around the best of the coarse grid (per-second evidence, a high cap, a soft negative clip, a held drop)
        for rate, cap, clip_neg, drop, hold in itertools.product((4.0, 6.0, 8.0, 12.0), (12.0, 16.0, 20.0, 30.0), (1.0, 1.5, 2.0),
                                                                 (-3.0, -6.0), (0.0, 1.0, 2.0)):
            grid.append(dict(NODE, per_second=True, rate=rate, cap=cap, clip_neg=clip_neg, drop=drop, hold=hold))
    else:
        for per_second, rate in ((False, 30.0), (True, 30.0), (True, 15.0), (True, 8.0)):
            for cap, clip_neg, drop, hold in itertools.product((8.0, 16.0, 30.0), (3.0, 1.5, 0.75), (-3.0, -6.0), (0.0, 1.0, 2.0)):
                if drop <= -cap:
                    continue
                grid.append(dict(NODE, per_second=per_second, rate=rate, cap=cap, clip_neg=clip_neg, drop=drop, hold=hold))
    results = []
    for p in [NODE, UNCAPPED] + grid:
        s = summary(score(runs, p))
        results.append({"rule": p, **s})
    keyf = lambda r: (r["no_target_locks"] == 0 and r["wrong_events"] == 0, r["all_marks"], r["worst_back_min"], r["worst_back_mean"], -r["wrong_s"])
    ranked = sorted(results[2:], key=keyf, reverse=True)
    (SR / "runs" / "audit" / "lock_search.json").write_text(json.dumps({"runs": [n for n, _ in runs], "results": results}, indent=1))

    def drop_time(p):
        """Seconds of steady, confident "not target" answers that take a lock from the cap to a drop (worst case)."""
        rate = p.get("rate_neg", p["rate"]) if p["per_second"] else 30.0
        return (min(p["cap"], 1e3) - p["drop"]) / (p["clip_neg"] * rate) + p["hold"]

    def fmt(r):
        p = r["rule"]
        rate_txt = f"per s x{int(p['rate'])}" + (f"/{int(p['rate_neg'])}" if "rate_neg" in p else "") if p["per_second"] else "per frame"
        rule = (f"{rate_txt:12s} cap {p['cap']:>4.0f} clip- {p['clip_neg']:<4} "
                f"drop {p['drop']:>3.0f} hold {p['hold']:.0f}s")
        return (f"{rule}  | all 5 marks {r['all_marks']:2d}/{r['runs']}  marks {r['marks_mean']:.2f}  worst back min {r['worst_back_min']:.2f} "
                f"mean {r['worst_back_mean']:.2f}  locked {r['locked_mean']:.3f}  wrong {r['wrong_events']} ({r['wrong_s']:.1f} s)  "
                f"no-target locks {r['no_target_locks']}  drop after {drop_time(p):.1f} s")
    print("\nthe node's rule today:   " + fmt(results[0]))
    print("the video test's rule:   " + fmt(results[1]) + "   (no cap)")
    print(f"\nbest {top} of {len(grid)} rules (no wrong locks first, then runs passing all five marks, then worst back hold):")
    for r in ranked[:top]:
        print("  " + fmt(r))


if __name__ == "__main__":
    main()
