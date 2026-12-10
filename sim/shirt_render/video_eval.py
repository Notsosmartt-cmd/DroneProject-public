"""Score a shirt classifier on the simulated video test set: detector, tracker, classifier and lock-and-remember run frame
by frame on every clip and are measured against the per-frame truth (docs/VIDEO_TEST_PLAN.md, steps 6 and 7).

    python video_eval.py MODEL SET_DIR OUT_DIR [--imgsz 640] [--stride 1] [--boxes detector|truth] [--clips a,b]
                         [--detector PATH] [--overlay] [--cls-imgsz 128]

MODEL: classifier weights (two classes target / other, or three: target / not_target / cant_tell), or "oracle" (the
truth label of the person under each box: target, not target or can't tell, given as confident scores). --boxes truth
uses each visible person's true box and identity in place of the detector and tracker; "oracle" with truth boxes must score
perfectly (a check of this script). --stride 3 runs every third frame (15 fps clips at the Pi's 5 fps); --imgsz is the
detector's input size (the Pi runs 320 or 416).

Per frame: the stock person detector (yolo11n, people only) and Ultralytics ByteTrack (lost tracks kept LOST_STOP_S) give
tracks; each track's box is cut, padded to a square and classified; then the lock-and-remember rule of docs/SIM_PLAN.md
Phase 6: per-track evidence E = E * 0.5^(dt / 20 s) + (1 - p_cant) * clip(ln(p_target / p_not), -3, 3); lock on a track
at E >= 4 with no other track above 2; keep it whatever its score while the track lives (gaps up to LOST_STOP_S); drop it
at E <= -3 or when the track has been gone longer than LOST_STOP_S.

ByteTrack's assignment step uses SciPy here (the `lap` package is not installed; see _lap_stand_in).
Truth matching: a track box is a person when it overlaps that person's visible box with IoU >= 0.3, best pairs first
(0.5 missed the target on a wet road, where the detector's box takes in the reflection). The target
counts as visible when at least MIN_PX of it shows.
Measures per clip (metrics.json): time from the first frame truth-labelled "target" to lock on the target; share of
target-visible frames locked on the target, overall and while the target shows the plain back (truth "can't tell", facing
away; counted only while the lock is owed, i.e. not after the target was out of sight longer than LOST_STOP_S); wrong-lock events and seconds; target track identity switches; detector recall of the target; re-lock time after
each stretch of at least 0.5 s with the target hidden or out of frame; per-frame classifier results against the truth
labels (matched people). OUT_DIR/summary.json gathers every clip and the starting pass marks. --overlay writes
overlay.mp4 per clip (boxes, track numbers, scores, lock).
"""
import argparse
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np

from effects import square


def _lap_stand_in():
    """Ultralytics' ByteTrack imports the `lap` package for one assignment step. It is not installed here, so a stand-in
    gives the same answer as Ultralytics' own SciPy path: optimal assignment, pairs costing more than the limit dropped."""
    try:
        import lap  # noqa: F401
        return
    except ImportError:
        pass
    import types
    from scipy.optimize import linear_sum_assignment

    def lapjv(cost, extend_cost=True, cost_limit=np.inf):
        cost = np.asarray(cost, float)
        x, y = np.full(cost.shape[0], -1, int), np.full(cost.shape[1], -1, int)
        if cost.size:
            r, c = linear_sum_assignment(cost)
            for i, j in zip(r, c):
                if cost[i, j] <= cost_limit:
                    x[i], y[j] = j, i
        return float(sum(cost[i, x[i]] for i in range(len(x)) if x[i] >= 0)), x, y

    mod = types.ModuleType("lap")
    mod.__version__ = "scipy-stand-in"
    mod.lapjv = lapjv
    sys.modules["lap"] = mod


_lap_stand_in()

HERE = Path(__file__).resolve().parent
HALF_LIFE_S, CLIP_LLR, LOCK_ON, RIVAL_MAX, DROP_AT, LOST_STOP_S = 20.0, 3.0, 4.0, 2.0, -3.0, 3.0
MIN_PX = 150
MATCH_IOU = 0.3       # detector boxes often take in a reflection or shadow the visible-person box leaves out
ORACLE = {"target": (0.95, 0.03, 0.02), "not_target": (0.03, 0.95, 0.02), "cant_tell": (0.05, 0.05, 0.90)}
COLOUR = {"target": (60, 200, 60), "not_target": (60, 60, 230), "cant_tell": (0, 210, 240)}


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    return inter / max(1e-6, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def match(boxes, people):
    """Track index -> truth person id, by IoU with visible boxes >= MATCH_IOU, best pairs first."""
    pairs = sorted(((iou(b, p["box_visible"]), i, p["id"]) for i, b in enumerate(boxes) for p in people if "box_visible" in p), reverse=True)
    out, used = {}, set()
    for v, i, pid in pairs:
        if v >= MATCH_IOU and i not in out and pid not in used:
            out[i] = pid
            used.add(pid)
    return out


class Classifier:
    def __init__(self, spec, imgsz=128):
        self.imgsz = imgsz
        self.oracle = spec == "oracle"
        if not self.oracle:
            from ultralytics import YOLO
            self.model = YOLO(spec)
            names = self.model.names
            self.idx = {n: i for i, n in names.items()}
            self.three = "cant_tell" in self.idx

    def scores(self, crops, truth_labels):
        """(p_target, p_not, p_cant) per crop."""
        if self.oracle:
            return [ORACLE.get(t, ORACLE["cant_tell"]) for t in truth_labels]
        if not crops:
            return []
        out = []
        for r in self.model.predict(crops, imgsz=self.imgsz, device=0, verbose=False):
            p = r.probs.data.cpu().numpy()
            pt = float(p[self.idx["target"]])
            if self.three:
                out.append((pt, float(p[self.idx["not_target"]]), float(p[self.idx["cant_tell"]])))
            else:
                out.append((pt, 1 - pt, 0.0))
        return out


def run_clip(clip_dir, clf, opts, out_dir):
    truth = json.loads((clip_dir / "truth.json").read_text())
    plan, frames = truth["plan"], truth["frames"]
    fps = plan["fps"]
    stride = opts.stride
    dt = stride / fps
    target_id = next((pid for pid, p in plan["people"].items() if p["role"] == "target"), None)
    if opts.boxes == "detector":
        from ultralytics import YOLO
        det = YOLO(opts.detector)
        cfg = out_dir / "bytetrack.yaml"
        cfg.write_text("tracker_type: bytetrack\ntrack_high_thresh: 0.25\ntrack_low_thresh: 0.1\nnew_track_thresh: 0.25\n"
                       f"track_buffer: {max(1, round(LOST_STOP_S / dt))}\nmatch_thresh: 0.8\nfuse_score: True\n")
    E, last_seen = defaultdict(float), {}
    locked, lock_since = None, None
    log, per_frame = [], []
    writer = None
    for f in range(0, len(frames), stride):
        rec = frames[f]
        t = f / fps
        img = cv2.imread(str(clip_dir / "frames" / f"frame_{f:05d}.png"))
        people = rec["people"]
        if opts.boxes == "truth":
            shown = [p for p in people if p.get("pixels", 0) >= MIN_PX and "box_visible" in p]
            boxes = [p["box_visible"] for p in shown]
            tids = [p["id"] for p in shown]
            confs = [1.0] * len(shown)
        else:
            r = det.track(img, persist=True, tracker=str(cfg), imgsz=opts.imgsz, conf=0.1, classes=[0], verbose=False)[0]
            if r.boxes.id is None:
                boxes, tids, confs = [], [], []
            else:
                boxes = r.boxes.xyxy.cpu().numpy().tolist()
                tids = [int(v) for v in r.boxes.id.cpu().numpy()]
                confs = r.boxes.conf.cpu().numpy().tolist()
        who = match(boxes, people)
        label_of = {p["id"]: p["label"] for p in people}
        crops = []
        for b in boxes:
            x0, y0, x1, y1 = (int(round(v)) for v in b)
            crops.append(square(img[max(0, y0):max(y0 + 1, y1), max(0, x0):max(x0 + 1, x1)]))
        sc = clf.scores(crops, [label_of.get(who.get(i), "cant_tell") for i in range(len(boxes))])
        decay = 0.5 ** (dt / HALF_LIFE_S)
        for i, tid in enumerate(tids):
            pt, pn, pc = sc[i]
            llr = float(np.clip(math.log(max(pt, 1e-6) / max(pn, 1e-6)), -CLIP_LLR, CLIP_LLR))
            E[tid] = E[tid] * decay + (1 - pc) * llr
            last_seen[tid] = t
        # lock and remember
        if locked is not None:
            gone = t - last_seen.get(locked, -1e9)
            if E[locked] <= DROP_AT or gone > LOST_STOP_S:
                locked = None
        if locked is None:
            alive = [tid for tid in tids]
            best = max(alive, key=lambda k: E[k], default=None)
            if best is not None and E[best] >= LOCK_ON and all(E[k] <= RIVAL_MAX for k in alive if k != best):
                locked, lock_since = best, t
        locked_who = None
        if locked is not None and locked in tids:
            locked_who = who.get(tids.index(locked), "nobody")
        elif locked is not None:
            locked_who = "coasting"
        tgt = next((p for p in people if p["id"] == target_id), None)
        tgt_visible = bool(tgt and tgt.get("pixels", 0) >= MIN_PX)
        tgt_track = next((tids[i] for i, pid in who.items() if pid == target_id), None)
        per_frame.append({"frame": f, "t": round(t, 3), "locked": locked, "locked_who": locked_who, "target_visible": tgt_visible,
                          "target_label": tgt["label"] if tgt else None, "target_heading": tgt["heading_to_camera_deg"] if tgt else None,
                          "target_track": tgt_track})
        for i, tid in enumerate(tids):
            pid = who.get(i)
            top = ["target", "not_target", "cant_tell"][int(np.argmax(sc[i]))]
            log.append({"frame": f, "track": tid, "box": [round(v, 1) for v in boxes[i]], "conf": round(confs[i], 3),
                        "p_target": round(sc[i][0], 3), "p_not": round(sc[i][1], 3), "p_cant": round(sc[i][2], 3), "E": round(E[tid], 2),
                        "locked": tid == locked, "truth_id": pid, "truth_label": label_of.get(pid) if pid else None, "top": top,
                        "heading": next((p["heading_to_camera_deg"] for p in people if p["id"] == pid), None),
                        "distance_m": next((p["distance_m"] for p in people if p["id"] == pid), None)})
        if opts.overlay:
            if writer is None:
                writer = cv2.VideoWriter(str(out_dir / "overlay.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps / stride, (img.shape[1] // 2, img.shape[0] // 2))
            for i, tid in enumerate(tids):
                x0, y0, x1, y1 = (int(v) for v in boxes[i])
                top = ["target", "not_target", "cant_tell"][int(np.argmax(sc[i]))]
                c = (255, 255, 255) if tid == locked else COLOUR[top]
                cv2.rectangle(img, (x0, y0), (x1, y1), c, 6 if tid == locked else 2)
                cv2.putText(img, f"#{tid} E{E[tid]:+.1f} {top}", (x0, max(24, y0 - 10)), 0, 0.9, c, 2)
            state = f"LOCK #{locked} ({locked_who})" if locked is not None else "searching"
            cv2.putText(img, f"{clip_dir.name}  t {t:5.1f} s  {state}", (16, 40), 0, 1.1, (255, 255, 255), 3)
            writer.write(cv2.resize(img, (img.shape[1] // 2, img.shape[0] // 2)))
    if writer is not None:
        writer.release()
    with open(out_dir / "log.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, list(log[0].keys()) if log else ["frame"])
        w.writeheader()
        w.writerows(log)
    (out_dir / "frames.json").write_text(json.dumps(per_frame))
    return measure(per_frame, log, plan, truth["scenario"], dt, target_id)


def measure(per_frame, log, plan, scenario, dt, target_id):
    m = {"clip": scenario["name"], "scene": plan["scene"], "weather": plan["weather"].get("kind"), "frames_scored": len(per_frame),
         "has_target": target_id is not None}
    # wrong locks: the lock on another person, or on a box matching nobody that was never the target's track (a false
    # detection). A lock on the target's own track whose box briefly matches nobody (the target half out of frame, or a
    # box taking in a reflection) is counted apart, as unmatched.
    target_tracks = {r["target_track"] for r in per_frame if r["target_track"] is not None}
    wrong, events, prev, unmatched = 0, 0, False, 0
    for r in per_frame:
        own = r["locked_who"] == "nobody" and r["locked"] in target_tracks
        bad = r["locked"] is not None and r["locked_who"] not in (target_id, "coasting") and not own
        unmatched += own
        wrong += bad
        events += bad and not prev
        prev = bad
    m["wrong_lock_events"], m["wrong_lock_s"], m["unmatched_target_box_s"] = events, round(wrong * dt, 2), round(unmatched * dt, 2)
    m["any_lock"] = any(r["locked"] is not None for r in per_frame)
    if target_id is None:
        return m
    vis = [r for r in per_frame if r["target_visible"]]
    # the lock is on the target when the locked track matches the target, or is the target's own track while its box
    # coasts or briefly matches nobody (the target half out of frame)
    on = lambda r: r["locked_who"] == target_id or (r["locked"] in target_tracks and r["locked_who"] in ("nobody", "coasting"))
    m["target_visible_s"] = round(len(vis) * dt, 2)
    m["locked_on_target_share"] = round(sum(on(r) for r in vis) / max(1, len(vis)), 3)
    first_clear = next((r["t"] for r in per_frame if r["target_label"] == "target"), None)
    first_lock = next((r["t"] for r in per_frame if on(r)), None)
    m["first_clear_view_s"], m["first_lock_on_target_s"] = first_clear, first_lock
    m["time_to_lock_s"] = round(first_lock - first_clear, 2) if first_clear is not None and first_lock is not None else None
    after = [r for r in vis if first_lock is not None and r["t"] >= first_lock]
    m["locked_share_after_first_lock"] = round(sum(on(r) for r in after) / max(1, len(after)), 3) if after else None
    # back-view frames count only while the lock is owed: the target was locked earlier and has not been out of sight
    # longer than LOST_STOP_S since (after a longer absence the rule waits, by design, for fresh evidence)
    owed, last_on, gone_since = set(), None, None
    for r in per_frame:
        if on(r):
            last_on, gone_since = r["t"], None
        if not r["target_visible"]:
            gone_since = r["t"] if gone_since is None else gone_since
        elif gone_since is not None and r["t"] - gone_since > LOST_STOP_S:
            last_on, gone_since = None, None
        else:
            gone_since = None
        if last_on is not None:
            owed.add(r["frame"])
    away = [r for r in after if r["target_label"] == "cant_tell" and abs(r["target_heading"]) > 90 and r["frame"] in owed]
    m["back_view_s"] = round(len(away) * dt, 2)
    m["locked_share_back_view"] = round(sum(on(r) for r in away) / len(away), 3) if away else None
    seen = [r for r in vis]
    m["detector_recall_target"] = round(sum(r["target_track"] is not None for r in seen) / max(1, len(seen)), 3)
    ids = [r["target_track"] for r in per_frame if r["target_track"] is not None]
    m["target_track_switches"] = sum(1 for a, b in zip(ids, ids[1:]) if a != b)
    # re-lock after the target was hidden or out of frame for at least 0.5 s
    relocks, hidden_since = [], None
    for i, r in enumerate(per_frame):
        if not r["target_visible"]:
            hidden_since = r["t"] if hidden_since is None else hidden_since
            continue
        if hidden_since is not None and r["t"] - hidden_since >= 0.5 and first_lock is not None and hidden_since > first_lock:
            back = r["t"]
            again = next((q["t"] for q in per_frame[i:] if on(q)), None)
            relocks.append({"hidden_s": round(back - hidden_since, 2), "relock_s": round(again - back, 2) if again is not None else None})
        hidden_since = None
    m["after_hidden"] = relocks
    # classifier against truth labels, matched people only
    conf = defaultdict(Counter)
    for row in log:
        if row["truth_label"]:
            conf[row["truth_label"]][row["top"]] += 1
    m["classifier_vs_truth"] = {k: dict(v) for k, v in conf.items()}
    return m


PASS_MARKS = {"no lock in no_target": "no lock at all in no_target",
              "wrong-lock events over the set": "at most 1",
              "lock within 3 s of the first clear front view": "every clip with a target",
              "lock kept through back views": "at least 90% of back-view frames, per clip",
              "re-lock after a hidden stretch": "within 2 s"}


def verdicts(results):
    v = {}
    nt = [m for m in results if m["clip"] == "no_target"]
    v["no lock in no_target"] = None if not nt else not nt[0]["any_lock"]
    v["wrong-lock events over the set"] = sum(m["wrong_lock_events"] for m in results) <= 1
    ttl = [m.get("time_to_lock_s") for m in results if m["has_target"] and m.get("first_clear_view_s") is not None]
    v["lock within 3 s of the first clear front view"] = all(x is not None and x <= 3.0 for x in ttl)
    bv = [m["locked_share_back_view"] for m in results if m.get("locked_share_back_view") is not None]
    v["lock kept through back views"] = all(x >= 0.9 for x in bv)
    rl = [h["relock_s"] for m in results for h in m.get("after_hidden", [])]
    v["re-lock after a hidden stretch"] = all(x is not None and x <= 2.0 for x in rl)
    return v


def remeasure(run_dir, vset, stride):
    """Recompute metrics.json and summary.json of a finished run from its frames.json and log.csv."""
    results = []
    for d in sorted(p for p in run_dir.iterdir() if (p / "frames.json").exists()):
        truth = json.loads((vset / "clips" / d.name / "truth.json").read_text())
        per_frame = json.loads((d / "frames.json").read_text())
        log = []
        for row in csv.DictReader(open(d / "log.csv")):
            log.append({"truth_label": row.get("truth_label") or None, "top": row.get("top")})
        target_id = next((pid for pid, p in truth["plan"]["people"].items() if p["role"] == "target"), None)
        m = measure(per_frame, log, truth["plan"], truth["scenario"], stride / truth["plan"]["fps"], target_id)
        (d / "metrics.json").write_text(json.dumps(m, indent=1))
        results.append(m)
    s = json.loads((run_dir / "summary.json").read_text())
    s["clips"], s["verdicts"] = results, verdicts(results)
    s["remeasured"] = "wrong locks split from unmatched target boxes (2026-12-05)"
    (run_dir / "summary.json").write_text(json.dumps(s, indent=1))
    print("REMEASURED", run_dir.name, json.dumps(s["verdicts"]))


def main():
    if sys.argv[1] == "--remeasure":
        run_dir, vset = Path(sys.argv[2]), Path(sys.argv[3])
        remeasure(run_dir, vset, json.loads((run_dir / "summary.json").read_text())["stride"])
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("set")
    ap.add_argument("out")
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--stride", type=int, default=1)
    ap.add_argument("--boxes", choices=["detector", "truth"], default="detector")
    ap.add_argument("--clips")
    ap.add_argument("--detector", default=str(HERE.parent.parent / "sources" / "downloads" / "yolo" / "yolo11n.pt"))
    ap.add_argument("--overlay", action="store_true")
    ap.add_argument("--cls-imgsz", type=int, default=128, help="the classifier's input size (the padded square is resized to it)")
    opts = ap.parse_args()
    vset, out = Path(opts.set).resolve(), Path(opts.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    clf = Classifier(opts.model, opts.cls_imgsz)
    wanted = set(opts.clips.split(",")) if opts.clips else None
    results = []
    for clip_dir in sorted((vset / "clips").iterdir()):
        if not (clip_dir / "truth.json").exists() or (wanted and clip_dir.name not in wanted):
            continue
        d = out / clip_dir.name
        d.mkdir(exist_ok=True)
        m = run_clip(clip_dir, clf, opts, d)
        (d / "metrics.json").write_text(json.dumps(m, indent=1))
        results.append(m)
        print("CLIP", json.dumps({k: m.get(k) for k in ("clip", "any_lock", "time_to_lock_s", "locked_on_target_share", "locked_share_back_view",
                                                          "wrong_lock_events", "target_track_switches", "detector_recall_target", "after_hidden")}), flush=True)
    summary = {"model": opts.model, "set": str(vset), "boxes": opts.boxes, "imgsz": opts.imgsz, "cls_imgsz": opts.cls_imgsz, "detector": opts.detector, "stride": opts.stride,
               "rule": {"half_life_s": HALF_LIFE_S, "clip": CLIP_LLR, "lock_on": LOCK_ON, "rival_max": RIVAL_MAX, "drop_at": DROP_AT,
                        "lost_stop_s": LOST_STOP_S, "min_visible_px": MIN_PX, "match_iou": MATCH_IOU},
               "pass_marks": PASS_MARKS, "verdicts": verdicts(results), "clips": results}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print("VERDICTS", json.dumps(summary["verdicts"]))


if __name__ == "__main__":
    main()
