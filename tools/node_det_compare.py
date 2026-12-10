"""Compare person detectors inside the node's own vision code (vision_replay) on rendered and Gazebo clips.

Windows python (OpenCV, numpy). The replays run in WSL (tools/node_det_compare.sh); this script makes the videos and
scores the vision logs. Clips use the video test set's layout (truth.json with per-frame people; tools/flight_score.py
clip-from-render / clip-from-gazebo make the same layout from a flight playback or a Gazebo recording).

    python -I tools/node_det_compare.py videoset-avi OUT [--set synthetic_data/videotest_v1_2026-12-05_first_set] [--crop43]
        One MJPG video per clip of the video test set (test only: read, never written) into OUT/avi/<clip>.avi, and
        OUT/clips.json mapping each clip to its folder. --crop43: the centre 4:3 of each frame into OUT/avi43/ (the AI
        Camera's picture shape, for detector_resize = squeeze; as tools/imx500/score_imx_video.py).
    python -I tools/node_det_compare.py score CLIP VISION_CSV OUT_JSON [--label L] [--crop43]
        (--crop43: the video was the centre 4:3 crop; truth boxes are shifted and cut to it.)
        Detector recall of the target and video_eval's measures for one replay.
        Recall: frames where the truth shows the target (video_eval's rule: at least 150 visible pixels) in which the
        node has a track matched to a detection this frame (matched = 1 in the vision log) whose box overlaps the
        target's visible box by IoU >= 0.3. Split by camera-to-target distance and by view (heading to the camera:
        front up to 60 deg, side 60-110, back beyond, as the phase 6 identity rule). Lock measures: video_eval.measure,
        as tools/flight_score.py score-replay.
    python -I tools/node_det_compare.py table RESULTS_DIR [--out table.md]
        Sums every RESULTS_DIR/**/<set>__<detector>__<clip>.json into one table per set, detectors side by side.
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import cv2

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(REPO / "sim" / "shirt_render"))
import flight_score  # noqa: E402  (per_frame_from_log, measure, iou, parse_tracks)

MIN_PX = 150
MATCH_IOU = 0.3
RANGES = [(0, 8, "under 8 m"), (8, 10, "8-10 m"), (10, 12, "10-12 m"), (12, 15, "12-15 m"), (15, 1e9, "over 15 m")]
VIEWS = [(0, 60, "front"), (60, 110, "side"), (110, 181, "back")]


def bin_of(v, bins):
    return next((name for a, b, name in bins if a <= v < b), None)


def crop43_x(w, h):
    """Left edge and width of the centre 4:3 of a w x h picture."""
    cw = min(w, int(round(h * 4 / 3)))
    return (w - cw) // 2, cw


def write_avi_crop43(frames_dir, n, fps, path):
    first = cv2.imread(str(frames_dir / "frame_00000.png"))
    h, w = first.shape[:2]
    x0, cw = crop43_x(w, h)
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, (cw, h))
    for k in range(n):
        out.write(cv2.imread(str(frames_dir / f"frame_{k:05d}.png"))[:, x0:x0 + cw])
    out.release()


def crop_truth(frames, w, h):
    """Truth people with boxes in the centre 4:3 crop's pixels; visible pixels scaled by the share of the box kept."""
    x0, cw = crop43_x(w, h)
    out = []
    for rec in frames:
        people = []
        for p in rec["people"]:
            p = dict(p)
            if "box_visible" in p:
                a, b, c, d = p["box_visible"]
                na, nc = max(0, a - x0), min(cw, c - x0)
                if nc <= na:
                    p.pop("box_visible"); p["pixels"] = 0
                else:
                    p["box_visible"] = [na, b, nc, d]
                    p["pixels"] = int(p.get("pixels", 0) * (nc - na) / max(1, c - a))
            people.append(p)
        out.append(dict(rec, people=people))
    return out


def videoset_avi(out, vset, crop43=False):
    clips = sorted(p for p in (vset / "clips").iterdir() if (p / "truth.json").exists())
    sub = "avi43" if crop43 else "avi"
    (out / sub).mkdir(parents=True, exist_ok=True)
    index = {}
    for c in clips:
        truth = json.loads((c / "truth.json").read_text())
        n, fps = len(truth["frames"]), truth["plan"]["fps"]
        avi = out / sub / f"{c.name}.avi"
        if not avi.exists():
            (write_avi_crop43 if crop43 else flight_score.write_avi)(c / "frames", n, fps, avi)
        index[c.name] = str(c)
        print(f"{c.name}: {n} frames at {fps} a second -> {avi}")
    (out / "clips.json").write_text(json.dumps(index, indent=1))


def score(clip, vision_csv, out_json, label, crop43=False):
    truth = json.loads((clip / "truth.json").read_text())
    if crop43:
        h, w = cv2.imread(str(clip / "frames" / "frame_00000.png")).shape[:2]
        truth["frames"] = crop_truth(truth["frames"], w, h)
    plan, fps = truth["plan"], truth["plan"]["fps"]
    if not plan.get("people"):  # a Gazebo clip whose first frames came before the truth bridge's first boxes
        plan["people"] = {p["id"]: {"role": p["role"]} for rec in truth["frames"] for p in rec["people"]}
    target = next((pid for pid, p in plan["people"].items() if p["role"] == "target"), None)
    rows = {}
    with open(vision_csv, newline="") as fh:
        for r in csv.DictReader(fh):
            if r.get("locked_id") is not None:  # a log still being written ends in a partial line
                rows[int(round(float(r["stamp_s"]) * fps))] = r
    seen, hit = defaultdict(int), defaultdict(int)
    for rec in truth["frames"]:
        tgt = next((p for p in rec["people"] if p["id"] == target), None)
        if not tgt or tgt.get("pixels", 0) < MIN_PX or "box_visible" not in tgt:
            continue
        r = rows.get(rec["frame"])
        tracks = flight_score.parse_tracks(r["tracks"]) if r else []
        found = any(m and flight_score.iou(b, tgt["box_visible"]) >= MATCH_IOU for _, b, m in tracks)
        keys = ["all", "range:" + bin_of(tgt["distance_m"], RANGES)]
        if tgt.get("heading_to_camera_deg") is not None:
            keys.append("view:" + bin_of(abs(tgt["heading_to_camera_deg"]), VIEWS))
        h = tgt["box_visible"][3] - tgt["box_visible"][1]
        keys.append("height:" + ("under 100 px" if h < 100 else "100-160 px" if h < 160 else "160+ px"))
        for k in keys:
            seen[k] += 1
            hit[k] += found
    pf = flight_score.per_frame_from_log(rows, truth["frames"], fps, target)
    m = flight_score.measure(pf, plan, truth["scenario"], fps, target)
    weather = plan.get("weather", {})
    out = {"label": label, "clip": clip.name, "source": str(vision_csv), "weather": weather.get("kind") if isinstance(weather, dict) else weather,
           "recall_seen": dict(seen), "recall_hit": dict(hit), "measures": m}
    Path(out_json).write_text(json.dumps(out, indent=1))
    print(f"{label} {clip.name}: recall {hit['all']}/{seen['all']}, locked on target {m.get('locked_on_target_share')}, "
          f"wrong-lock events {m.get('wrong_lock_events')}")


def pct(h, s):
    return f"{100 * h / s:.0f}% of {s}" if s else "-"


def table(results, out):
    groups = defaultdict(dict)  # set -> detector -> [result]
    for p in sorted(results.rglob("*.json")):
        parts = p.stem.split("__")
        if len(parts) != 3:
            continue
        groups[parts[0]].setdefault(parts[1], []).append(json.loads(p.read_text()))
    lines = []
    for vset, dets in groups.items():
        names = sorted(dets)
        lines += [f"### {vset}", "", "| measure | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
        keys = ["all"] + [f"range:{n}" for *_, n in RANGES] + [f"view:{n}" for *_, n in VIEWS] + \
               [f"height:{n}" for n in ("under 100 px", "100-160 px", "160+ px")]
        tot = {d: (defaultdict(int), defaultdict(int)) for d in names}
        for d in names:
            for r in dets[d]:
                for k, v in r["recall_seen"].items():
                    tot[d][0][k] += v
                for k, v in r["recall_hit"].items():
                    tot[d][1][k] += v
        for k in keys:
            if any(tot[d][0][k] for d in names):
                lines.append(f"| recall, {k.replace(':', ' ')} | " + " | ".join(pct(tot[d][1][k], tot[d][0][k]) for d in names) + " |")
        fog = {d: [r for r in dets[d] if r.get("weather") == "fog"] for d in names}
        if any(fog.values()):
            lines.append("| recall, fog clips | " + " | ".join(
                pct(sum(r["recall_hit"].get("all", 0) for r in fog[d]), sum(r["recall_seen"].get("all", 0) for r in fog[d])) for d in names) + " |")

        def mean_share(d, key):
            v = [r["measures"].get(key) for r in dets[d] if isinstance(r["measures"].get(key), (int, float))]
            return f"{sum(v) / len(v):.2f} ({len(v)} clips)" if v else "-"

        def total(d, key):
            return str(sum(r["measures"].get(key) or 0 for r in dets[d]))

        lines.append("| locked on target, share of target-visible frames (mean over clips) | " + " | ".join(mean_share(d, "locked_on_target_share") for d in names) + " |")
        lines.append("| locked through back views (mean over clips) | " + " | ".join(mean_share(d, "locked_share_back_view") for d in names) + " |")
        lines.append("| time to lock after first clear front view, s (mean) | " + " | ".join(mean_share(d, "time_to_lock_s") for d in names) + " |")
        lines.append("| wrong-lock events (total) | " + " | ".join(total(d, "wrong_lock_events") for d in names) + " |")
        lines.append("| wrong lock, s (total) | " + " | ".join(f"{sum(r['measures'].get('wrong_lock_s') or 0 for r in dets[d]):.1f}" for d in names) + " |")
        lines.append("| target track switches (total) | " + " | ".join(total(d, "target_track_switches") for d in names) + " |")
        if len(dets[names[0]]) > 1:
            lines += ["", "Per clip, locked on target share (stock / tuned order as columns above):", "",
                      "| clip | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
            by_clip = defaultdict(dict)
            for d in names:
                for r in dets[d]:
                    m = r["measures"]
                    by_clip[r["clip"]][d] = (f"{m.get('locked_on_target_share')} lock, recall {pct(r['recall_hit'].get('all', 0), r['recall_seen'].get('all', 0))}"
                                             f", wrong {m.get('wrong_lock_events')}")
            for c in sorted(by_clip):
                lines.append(f"| {c} | " + " | ".join(by_clip[c].get(d, "") for d in names) + " |")
        lines.append("")
    text = "\n".join(lines) + "\n"
    if out:
        Path(out).write_text(text, encoding="utf-8")
    print(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("videoset-avi")
    a.add_argument("out", type=Path)
    a.add_argument("--set", default="synthetic_data/videotest_v1_2026-12-05_first_set")
    a.add_argument("--crop43", action="store_true")
    b = sub.add_parser("score")
    b.add_argument("clip", type=Path)
    b.add_argument("vision_csv", type=Path)
    b.add_argument("out_json", type=Path)
    b.add_argument("--label", default="node_replay")
    b.add_argument("--crop43", action="store_true")
    c = sub.add_parser("table")
    c.add_argument("results", type=Path)
    c.add_argument("--out")
    o = ap.parse_args()
    if o.cmd == "videoset-avi":
        videoset_avi(o.out, REPO / "sim" / "shirt_render" / o.set, o.crop43)
    elif o.cmd == "score":
        score(o.clip, o.vision_csv, o.out_json, o.label, o.crop43)
    else:
        table(o.results, o.out)


if __name__ == "__main__":
    main()
