"""Audit check (2026-12-08): per-clip detail of lock_replay.py for chosen runs of runs/video_eval_2026-12-05
(A = the video test's rule, B = with the node's evidence cap and frame-gap weight). For each clip: share of visible
frames locked on the target, back-view hold, time to lock, wrong-lock events, drops while on the target, and the
classifier's top label on the target's can't-tell frames. Read-only.

    python -I tools/audit/lock_detail.py v31a_det1280 v31a_det416_5fps
"""
import csv, json, sys
from collections import defaultdict, Counter
from pathlib import Path
import importlib.util
spec = importlib.util.spec_from_file_location("lr", Path(__file__).with_name("lock_replay.py"))
lr = importlib.util.module_from_spec(spec); spec.loader.exec_module(lr)
ve = lr.ve
for name in sys.argv[1:]:
    run = lr.RUNS / name
    s = json.loads((run / "summary.json").read_text())
    print("==", name, "imgsz", s["imgsz"], "stride", s["stride"])
    for d in sorted(p for p in run.iterdir() if (p / "frames.json").exists()):
        truth = json.loads((lr.VSET / "clips" / d.name / "truth.json").read_text())
        plan, scenario = truth["plan"], truth["scenario"]
        dt = s["stride"] / plan["fps"]
        target_id = next((pid for pid, p in plan["people"].items() if p["role"] == "target"), None)
        saved = json.loads((d / "frames.json").read_text())
        by, log = defaultdict(list), []
        tops = Counter()
        for r in csv.DictReader(open(d / "log.csv")):
            by[int(r["frame"])].append({"track": int(r["track"]), "pt": float(r["p_target"]), "pn": float(r["p_not"]), "pc": float(r["p_cant"]), "truth_id": r["truth_id"] or None})
            log.append({"truth_label": r.get("truth_label") or None, "top": r.get("top")})
            if r["truth_id"] == target_id and r.get("truth_label") == "cant_tell":
                tops[r["top"]] += 1
        base = [{k: v for k, v in fr.items() if k not in ("locked", "locked_who")} for fr in saved]
        out = {}
        for variant in ("A", "B"):
            pf = lr.replay(by, base, dt, variant)
            m = ve.measure(pf, log, plan, scenario, dt, target_id)
            drops = sum(1 for a, b in zip(pf, pf[1:]) if a["locked"] is not None and a["locked_who"] == target_id and b["locked"] is None)
            out[variant] = (m.get("locked_on_target_share"), m.get("locked_share_back_view"), m.get("time_to_lock_s"), m["wrong_lock_events"], drops)
        print(f"  {d.name:18s} A share/back/ttl/wrong/drops {out['A']}   B {out['B']}   target cant_tell frames by top label {dict(tops)}")
