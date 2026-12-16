"""Who the node's lock was on in the real clips, against the labels of 2026-12-15 (problem L16).   python -I tools/audit/real_lock_score.py NAME

Labels: one frame a second (sources/downloads/real_2026-12-12). At each, the locked track's centre lies in a box of the wearer,
in a box of somebody else only, or in no labelled box. First it checks that picture 10 n of each video is labelled frame n."""
import csv
import glob
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RL, LAB, OLD = ROOT / "sources/downloads/real_lock", ROOT / "sources/downloads/real_2026-12-12", ROOT / "sources/downloads/real_review_2642"
WIDE = ("IMG_2642", "IMG_2643")
RATE = 10


def to_video(b, clip, four_k):
    """a labelled box (source pixels, upright) in the padded video"""
    k = 1 / 3 if four_k else 2 / 3
    ox, oy = (0, 120) if clip in WIDE else (120, 0)
    return b[0] * k + ox, b[1] * k + oy, b[2] * k + ox, b[3] * k + oy


def aligned(clip, secs):
    """the mean difference (0-255) of a few labelled frames with the video's picture 10 n, and with the one a second later"""
    import cv2
    import numpy as np
    v, d = cv2.VideoCapture(str(RL / "videos" / f"{clip}.avi")), ([], [])
    for s in secs:
        im = cv2.imread(str(OLD / "frames" / clip / f"{s:04d}.jpg"))
        if clip == "IMG_2642" and s >= 4:
            im = cv2.rotate(im, cv2.ROTATE_90_COUNTERCLOCKWISE)
        for j, off in enumerate((0, RATE)):
            v.set(cv2.CAP_PROP_POS_FRAMES, s * RATE + off)
            ok, p = v.read()
            if ok:
                p = p[120:840] if clip in WIDE else p[:, 120:840]
                d[j].append(float(np.abs(cv2.resize(im, (p.shape[1], p.shape[0]), interpolation=cv2.INTER_AREA).astype(float) - p).mean()))
    return [round(sum(x) / len(x), 1) if x else None for x in d]


def main():
    name = sys.argv[1]
    boxes, frames = defaultdict(list), defaultdict(dict)
    for r in csv.DictReader(open(LAB / "labels.csv", newline="")):
        if r["label"] != "no_person":
            boxes[r["video"], int(r["second"])].append((r["who"], [float(r[k]) for k in ("x1", "y1", "x2", "y2")], r["label"]))
    for r in csv.DictReader(open(LAB / "frames.csv", newline="")):
        frames[r["video"]][int(r["second"])] = r
    out = {}
    for clip in sorted(frames):
        logs = glob.glob(str(RL / name / clip / "*_vision.csv"))
        if not logs or not (RL / name / clip / "run.done").exists():
            print(clip, "not run")
            continue
        rows = {int(r["seq"]): r for r in csv.DictReader(open(logs[0], newline="")) if r.get("tracks") is not None}
        secs = [s for s in sorted(frames[clip]) if s * RATE in rows and not (clip == "IMG_2642" and s < 4)]
        c = defaultdict(int)
        wrong_at = []
        for s in secs:
            r, b = rows[s * RATE], boxes[clip, s]
            who = {w for w, _, _ in b}
            seen = "wearer" in who or "both" in who
            c["seconds"] += 1
            c["wearer_visible"] += seen
            shown = any(w == "wearer" and lab == "target" for w, _, lab in b)
            c["print_in_view"] += shown
            lid = r["locked_id"]
            t = {x.split(":")[0]: x.split(":") for x in r["tracks"].split("|") if x}.get(lid) if lid not in ("", "-1") else None
            if t is None or r["locked_seen"] != "1":
                c["held_unseen"] += lid not in ("", "-1")
                continue
            x, y = float(t[1]), float(t[2])
            inside = {w for w, q, _ in b for X in [to_video(q, clip, clip == "IMG_2646")] if X[0] <= x <= X[2] and X[1] <= y <= X[3]}
            if inside & {"wearer", "both"}:
                c["on_wearer"] += 1
                c["on_wearer_print"] += shown
            elif "other" in inside:
                c["on_other"] += 1
                wrong_at.append(s)
            else:
                c["on_unlabelled"] += 1
        # the box the follow works from: pictures where the lock changes its number without a drop, and where the height jumps by half
        prev, swaps, jumps, seen_n = None, 0, 0, 0
        for k, r in sorted(rows.items()):
            swaps += "replaces empty" in r["event"]
            t = {x.split(":")[0]: x.split(":") for x in r["tracks"].split("|") if x}.get(r["locked_id"])
            if t is None or r["locked_seen"] != "1":
                continue
            seen_n += 1
            if prev and k - prev[0] <= 10 and not (1 / 1.4 < float(t[4]) / max(1.0, prev[1]) < 1.4):
                jumps += 1
            prev = (k, float(t[4]))
        c["swaps"], c["height_jumps"], c["pictures_seen"] = swaps, jumps, seen_n
        ev = [(k // RATE, r["event"]) for k, r in sorted(rows.items()) if r["event"]]
        out[clip] = dict(c) | {"aligned": aligned(clip, secs[len(secs) // 6::max(1, len(secs) // 6)]), "wrong_seconds": wrong_at, "events": ev}
        v = max(1, c["wearer_visible"])
        print(f"{clip}: {c['seconds']} s, wearer visible {c['wearer_visible']} (print in view {c['print_in_view']}); locked on them {c['on_wearer']} ({100 * c['on_wearer'] / v:.0f}%), "
              f"on somebody else {c['on_other']}, on nobody labelled {c['on_unlabelled']}, held unseen {c['held_unseen']}; {len(ev)} events; frames differ {out[clip]['aligned'][0]} (a second off: {out[clip]['aligned'][1]})")
        if wrong_at:
            print("     on somebody else at", wrong_at)
    (RL / name / "score.json").write_text(json.dumps(out, indent=1))


main()
