"""Score a flight played back in Blender against the same flight in Gazebo (docs/SIM_PLAN.md phase 10A step 7).

Windows python (OpenCV, numpy; the classifier step needs Ultralytics). The node's own vision code runs in WSL
(`vision_replay`, see tools/flight_score.sh, which runs every step in order).

    python tools/flight_score.py clip-from-render RENDER_CLIP OUT [--name blender]
        RENDER_CLIP = sim/flights/<f>/render/clips/flight (env_video.py --flight output; any rendered frame range).
        Joins the truth parts, renumbers the rendered frames 0..n-1 into OUT/set/clips/<name>/ (the video test set's clip
        layout: frames/, truth.json, plan.json, scenario.json, so sim/shirt_render/video_eval.py scores it unchanged), and
        writes OUT/<name>.avi (MJPG, the clip's frame rate) for vision_replay, plus map.json (clip frame -> flight frame,
        simulation time).
    python tools/flight_score.py clip-from-gazebo RUN_DIR OUT [--name gazebo] [--fps 15] [--sim A,B]
        RUN_DIR = the node's recording of the Gazebo frames (run1.avi from record_video) and its vision log, whose truth
        column carries every figure's true box (tools/truth_bridge.py). The same clip layout, every second frame
        (30 -> 15 frames a second, the render's rate), with truth people made from the bridge's boxes: visible box when
        the bridge calls the figure visible; label by the truth identity rule of phase 6 (target facing the camera within
        60 deg: target; the others facing it: not target; facing away: can't tell).
    python tools/flight_score.py score-replay CLIP VISION_CSV OUT_JSON [--label node_replay]
        Scores the node's vision log from vision_replay on CLIP's video with video_eval.measure (the same measures as the
        video test set: lock on the target, time to lock, wrong locks, back views, detector recall, re-lock after hides).
        Video frame k = stamp_s x fps.
    python tools/flight_score.py score-live RUN_DIR OUT_JSON [--fps 30]
        The same measures for the node's live run in Gazebo (its own vision log; truth from the bridge, frames by
        rec_index).
    python tools/flight_score.py report OUT_DIR
        OUT_DIR/report.md: every OUT_DIR/*.score.json and OUT_DIR/classifier_*/summary.json side by side.
"""
import argparse
import csv
import json
import math
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "sim" / "shirt_render"))
MIN_PX = 150
MATCH_IOU = 0.3


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    return inter / max(1e-6, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def parse_tracks(cell):
    """Vision log tracks cell: id:cx:cy:w:h:matched:evidence:..."""
    out = []
    for item in filter(None, (cell or "").split("|")):
        p = item.split(":")
        cx, cy, w, h = (float(v) for v in p[1:5])
        out.append((int(p[0]), (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), p[5] == "1"))
    return out


def parse_truth(cell):
    """Vision log truth cell (truth bridge): name:visible:x1:y1:x2:y2:facing:covered:distance."""
    out = {}
    for item in filter(None, (cell or "").split("|")):
        p = item.split(":")
        out[p[0]] = {"visible": p[1] == "1", "box": [float(v) for v in p[2:6]], "facing": float(p[6]), "dist": float(p[8])}
    return out


def write_avi(frames_dir, n, fps, path):
    first = cv2.imread(str(frames_dir / "frame_00000.png"))
    h, w = first.shape[:2]
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, (w, h))
    for k in range(n):
        out.write(cv2.imread(str(frames_dir / f"frame_{k:05d}.png")))
    out.release()


# ---------- clips ----------
def clip_from_render(src, out, name):
    plan = json.loads((src / "plan.json").read_text())
    scenario = json.loads((src / "scenario.json").read_text())
    recs = {}
    for part in sorted(src.glob("truth_part_*.json")):
        for r in json.loads(part.read_text())["frames"]:
            recs[r["frame"]] = r
    have = [f for f in sorted(recs) if (src / "frames" / f"frame_{f:05d}.png").exists()]
    if not have:
        raise SystemExit(f"no rendered frames with truth in {src}")
    gaps = [b for a, b in zip(have, have[1:]) if b != a + 1]
    clip = out / "set" / "clips" / name
    (clip / "frames").mkdir(parents=True, exist_ok=True)
    frames, mapping = [], []
    for k, f in enumerate(have):
        shutil.copyfile(src / "frames" / f"frame_{f:05d}.png", clip / "frames" / f"frame_{k:05d}.png")
        r = dict(recs[f], frame=k, flight_frame=f)
        frames.append(r)
        mapping.append({"clip_frame": k, "flight_frame": f, "sim_s": r.get("flight", {}).get("sim_s")})
    plan = dict(plan, frames=len(have))
    scenario = dict(scenario, name=name)
    (clip / "plan.json").write_text(json.dumps(plan, indent=1))
    (clip / "scenario.json").write_text(json.dumps(scenario, indent=1))
    (clip / "truth.json").write_text(json.dumps({"plan": plan, "scenario": scenario, "frames": frames}))
    (out / f"map_{name}.json").write_text(json.dumps({"source": str(src), "frames": mapping}, indent=0))
    write_avi(clip / "frames", len(have), plan["fps"], out / f"{name}.avi")
    print(f"clip {clip}: {len(have)} rendered frames (flight frames {have[0]}-{have[-1]}, {len(gaps)} breaks), video {out / (name + '.avi')}")


def truth_people(cells, target):
    people = []
    for k, (pid, c) in enumerate(sorted(cells.items())):
        is_target = pid == target
        if c["facing"] <= 60:
            label = "target" if is_target else "not_target"
        else:
            label = "cant_tell"
        row = {"id": pid, "role": "target" if is_target else "color", "body": "gazebo", "code": k, "target": is_target,
               "heading_to_camera_deg": c["facing"], "distance_m": c["dist"]}
        x0, y0, x1, y1 = c["box"]
        x0, y0, x1, y1 = max(0.0, x0), max(0.0, y0), min(1280.0, x1), min(960.0, y1)
        if c["visible"] and x1 > x0 and y1 > y0:
            row.update({"box_visible": [round(x0), round(y0), round(x1), round(y1)], "pixels": int((x1 - x0) * (y1 - y0) * 0.5),
                        "label": label})
        else:
            row.update({"pixels": 0, "label": "not_visible"})
        people.append(row)
    return people


def clip_from_gazebo(run, out, name, fps, target, sim=None):
    vids = sorted(run.glob("*.avi"))
    logs = sorted(run.glob("run_*_vision.csv"))
    if not vids or not logs:
        raise SystemExit(f"{run}: needs the recording (.avi) and its run_*_vision.csv")
    rows = {}
    with open(logs[0], newline="") as fh:
        for r in csv.DictReader(fh):
            if r["rec_index"] not in ("", "-1"):
                rows[int(r["rec_index"])] = r
    cap = cv2.VideoCapture(str(vids[0]))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(src_fps / fps)))
    clip = out / "set" / "clips" / name
    (clip / "frames").mkdir(parents=True, exist_ok=True)
    frames, mapping, i, k = [], [], 0, 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        if i % step == 0 and i in rows and (sim is None or sim[0] - 1e-3 <= float(rows[i]["stamp_s"]) <= sim[1] + 1e-3):
            cv2.imwrite(str(clip / "frames" / f"frame_{k:05d}.png"), img, [cv2.IMWRITE_PNG_COMPRESSION, 3])
            cells = parse_truth(rows[i]["truth"])
            frames.append({"frame": k, "rec_index": i, "sim_s": float(rows[i]["stamp_s"]), "people": truth_people(cells, target)})
            mapping.append({"clip_frame": k, "rec_index": i, "sim_s": float(rows[i]["stamp_s"])})
            k += 1
        i += 1
    plan = {"scene": "gazebo:" + run.parent.name, "frames": k, "fps": src_fps / step, "weather": {"kind": "gazebo"},
            "people": {p["id"]: {"role": p["role"], "body": "gazebo"} for p in frames[0]["people"]},
            "source": str(vids[0])}
    scenario = {"name": name, "tests": "the node's recording of the Gazebo frames, for comparison with the Blender playback"}
    (clip / "plan.json").write_text(json.dumps(plan, indent=1))
    (clip / "scenario.json").write_text(json.dumps(scenario, indent=1))
    (clip / "truth.json").write_text(json.dumps({"plan": plan, "scenario": scenario, "frames": frames}))
    (out / f"map_{name}.json").write_text(json.dumps({"source": str(run), "frames": mapping}, indent=0))
    write_avi(clip / "frames", k, plan["fps"], out / f"{name}.avi")
    print(f"clip {clip}: {k} frames from {i} recorded ({src_fps:.0f} -> {plan['fps']:.0f} a second), video {out / (name + '.avi')}")


# ---------- scoring with video_eval's measures ----------
def per_frame_from_log(rows_by_frame, truth_frames, fps, target):
    """video_eval per-frame records from a node vision log: rows_by_frame maps a clip frame to its log row."""
    out = []
    for rec in truth_frames:
        f = rec["frame"]
        people = rec["people"]
        tgt = next((p for p in people if p["id"] == target), None)
        r = rows_by_frame.get(f)
        tracks = parse_tracks(r["tracks"]) if r else []
        # match tracks to people by IoU with visible boxes, best pairs first (video_eval.match)
        pairs = sorted(((iou(b, p["box_visible"]), tid, p["id"]) for tid, b, _ in tracks for p in people if "box_visible" in p), reverse=True)
        who, used = {}, set()
        for v, tid, pid in pairs:
            if v >= MATCH_IOU and tid not in who and pid not in used:
                who[tid] = pid
                used.add(pid)
        locked = int(r["locked_id"]) if r and r["locked_id"] not in ("", "-1") else None
        ids = [t[0] for t in tracks]
        if locked is None:
            locked_who = None
        elif locked in ids:
            locked_who = who.get(locked, "nobody")
        else:
            locked_who = "coasting"
        out.append({"frame": f, "t": round(f / fps, 3), "locked": locked, "locked_who": locked_who,
                    "target_visible": bool(tgt and tgt.get("pixels", 0) >= MIN_PX),
                    "target_label": tgt.get("label") if tgt else None,
                    "target_heading": tgt.get("heading_to_camera_deg") if tgt else None,
                    "target_track": next((tid for tid, pid in who.items() if pid == target), None)})
    return out


def measure(per_frame, plan, scenario, fps, target):
    import video_eval
    return video_eval.measure(per_frame, [], plan, scenario, 1.0 / fps, target)


def score_replay(clip, vision_csv, out_json, label):
    truth = json.loads((clip / "truth.json").read_text())
    plan, fps = truth["plan"], truth["plan"]["fps"]
    target = next((pid for pid, p in plan["people"].items() if p["role"] == "target"), None)
    rows = {}
    with open(vision_csv, newline="") as fh:
        for r in csv.DictReader(fh):
            rows[int(round(float(r["stamp_s"]) * fps))] = r
    pf = per_frame_from_log(rows, truth["frames"], fps, target)
    m = measure(pf, plan, truth["scenario"], fps, target)
    m.update({"label": label, "source": str(vision_csv), "frames_with_log_row": sum(1 for r in truth["frames"] if r["frame"] in rows)})
    Path(out_json).write_text(json.dumps(m, indent=1))
    print(label, json.dumps(m))


def score_live(run, out_json, fps, target="target_blue"):
    logs = sorted(run.glob("run_*_vision.csv"))
    rows, frames = {}, []
    with open(logs[0], newline="") as fh:
        for r in csv.DictReader(fh):
            if r["rec_index"] in ("", "-1"):
                continue
            k = int(r["rec_index"])
            rows[k] = r
            frames.append({"frame": k, "people": truth_people(parse_truth(r["truth"]), target)})
    plan = {"scene": "gazebo live", "weather": {"kind": "gazebo"}, "people": {p["id"]: {"role": p["role"]} for p in frames[0]["people"]}}
    pf = per_frame_from_log(rows, frames, fps, target)
    m = measure(pf, plan, {"name": "gazebo_live"}, fps, target)
    m.update({"label": "node_live_gazebo", "source": str(logs[0])})
    Path(out_json).write_text(json.dumps(m, indent=1))
    print("node_live_gazebo", json.dumps(m))


# ---------- report ----------
KEYS = [("frames_scored", "frames scored"), ("target_visible_s", "target visible, s"), ("any_lock", "any lock"),
        ("first_lock_on_target_s", "first lock on target, s"), ("time_to_lock_s", "lock after first clear front view, s"),
        ("locked_on_target_share", "locked on target, share of target-visible frames"),
        ("locked_share_after_first_lock", "the same after the first lock"), ("back_view_s", "back view while the lock is owed, s"),
        ("locked_share_back_view", "locked through back views"), ("wrong_lock_events", "wrong-lock events"),
        ("wrong_lock_s", "wrong lock, s"), ("detector_recall_target", "detector recall of the target"),
        ("target_track_switches", "target track switches")]


def report(out_dir):
    cols = []
    for p in sorted(out_dir.glob("*.score.json")):
        m = json.loads(p.read_text())
        cols.append((m.get("label", p.stem), m))
    for p in sorted(out_dir.glob("classifier_*/summary.json")):
        s = json.loads(p.read_text())
        for m in s["clips"]:
            cols.append((f"{p.parent.name}: {m['clip']}", m))
    if not cols:
        raise SystemExit(f"nothing to report in {out_dir}")
    lines = ["# Flight playback: lock results side by side", "",
             "Made by tools/flight_score.py report. Columns: node_live_gazebo = the node in flight in Gazebo (its own log, truth "
             "from the bridge); node_replay_* = the node's vision code (vision_replay) on a clip's frames; classifier_* = "
             "sim/shirt_render/video_eval.py (YOLO, ByteTrack, the shirt classifier, the lock rule) on a clip.", "",
             "| measure | " + " | ".join(c[0] for c in cols) + " |", "|---|" + "---|" * len(cols)]
    for key, name in KEYS:
        lines.append(f"| {name} | " + " | ".join(str(c[1].get(key, "")) for c in cols) + " |")
    lines.append("| re-lock after hides (hidden s / re-lock s) | " + " | ".join(
        "; ".join(f"{h['hidden_s']}/{h['relock_s']}" for h in c[1].get("after_hidden", [])[:6]) for c in cols) + " |")
    (out_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("clip-from-render")
    a.add_argument("src", type=Path)
    a.add_argument("out", type=Path)
    a.add_argument("--name", default="blender")
    b = sub.add_parser("clip-from-gazebo")
    b.add_argument("run", type=Path)
    b.add_argument("out", type=Path)
    b.add_argument("--name", default="gazebo")
    b.add_argument("--fps", type=float, default=15.0)
    b.add_argument("--target", default="target_blue")
    b.add_argument("--sim", help="A,B: only frames from simulation time A to B (to match a rendered range)")
    c = sub.add_parser("score-replay")
    c.add_argument("clip", type=Path)
    c.add_argument("vision_csv", type=Path)
    c.add_argument("out_json", type=Path)
    c.add_argument("--label", default="node_replay")
    d = sub.add_parser("score-live")
    d.add_argument("run", type=Path)
    d.add_argument("out_json", type=Path)
    d.add_argument("--fps", type=float, default=30.0)
    e = sub.add_parser("report")
    e.add_argument("out", type=Path)
    o = ap.parse_args()
    if o.cmd == "clip-from-render":
        clip_from_render(o.src, o.out, o.name)
    elif o.cmd == "clip-from-gazebo":
        clip_from_gazebo(o.run, o.out, o.name, o.fps, o.target, tuple(float(v) for v in o.sim.split(",")) if o.sim else None)
    elif o.cmd == "score-replay":
        score_replay(o.clip, o.vision_csv, o.out_json, o.label)
    elif o.cmd == "score-live":
        score_live(o.run, o.out_json, o.fps)
    else:
        report(o.out)


if __name__ == "__main__":
    main()
