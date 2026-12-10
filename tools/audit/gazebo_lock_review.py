"""Read the node's vision logs from Gazebo runs and say, run by run, who the lock was on.

    python3 tools/audit/gazebo_lock_review.py ~/node_logs/<set folder> [more folders]

Each run_*_vision.csv row holds the tracks (id:cx:cy:w:h:seen:evidence:p_target:p_not:p_cant, '|' between tracks) and the
true boxes from Gazebo (name:visible:x0:y0:x1:y1:...). A locked track is "on the target" when its box overlaps the
target's true box more than any other person's (IoU at least 0.3). For each run: seconds locked on the target, seconds
locked on someone else (wrong follow), lock drops with their reason, and the run's end state from the node's text log.

    python3 tools/audit/gazebo_lock_review.py --split [--json out.json] <set folder> [...]

--split (added 2026-12-09 for the test chain, docs/STAGED_PLAN.md vision track step 13): all runs of each folder pooled,
from Offboard start to the end of tracking (the node log's tracking, lost and holding states), split by the target's
true distance and by its view (facing the camera up to 60 degrees, side 60-110, back beyond 110, as the replays in
docs/SIM_SETUP.md split them). Only time with the target in view counts (truth visible, under half covered by a nearer
figure). Each row, time-weighted (the gap to the next processed frame, at most 0.5 s):
  seen      a track matched to a detection this frame overlaps the target's true box (IoU 0.3): the detector as the
            tracker uses it
  on        the lock is on the target
  wrong     the lock is on another figure
  none      no lock, or the locked box is on nobody
  cls t/n/c the classifier's top answer for the track on the target while seen: target / not target / can't tell
Lock events counted per folder: drops (track lost, not target), new locks, doubts, wrong-lock stretches (over 1 s), and
crossings (the target's and another figure's true boxes overlapping): how many, how many found the lock already gone,
how many had a "not target" drop while they overlapped, and how many had the lock taken over by another track.
Folders are searched below for run_*_vision.csv (a recorded run 1 sits in run1/).
"""
import argparse
import json
import csv
import glob
import os
import re
import sys


def boxes_tracks(field):
    out = {}
    for item in filter(None, field.split("|")):
        p = item.split(":")
        try:
            tid, cx, cy, w, h = int(p[0]), float(p[1]), float(p[2]), float(p[3]), float(p[4])
        except (ValueError, IndexError):
            continue
        out[tid] = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return out


def boxes_truth(field):
    out = {}
    for item in filter(None, field.split("|")):
        p = item.split(":")
        try:
            if int(p[1]):
                out[p[0]] = (float(p[2]), float(p[3]), float(p[4]), float(p[5]))
        except (ValueError, IndexError):
            continue
    return out


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def review(path):
    rows = list(csv.DictReader(open(path)))
    on, wrong, unknown, events, wrong_spans = 0.0, 0.0, 0.0, [], []
    span = None
    for a, b in zip(rows, rows[1:]):
        dt = float(b["t_s"]) - float(a["t_s"])
        if a.get("event"):
            events.append(f'{float(a["t_s"]):.1f} s {a["event"]}')
        lid = int(a["locked_id"])
        if lid < 0:
            continue
        tracks, truth = boxes_tracks(a["tracks"]), boxes_truth(a["truth"])
        if lid not in tracks or not truth:
            unknown += dt
            continue
        best = max(truth, key=lambda n: iou(tracks[lid], truth[n]))
        if iou(tracks[lid], truth[best]) < 0.3:
            unknown += dt
            continue
        if best.startswith("target"):
            on += dt
            if span:
                wrong_spans.append(span)
                span = None
        else:
            wrong += dt
            span = (span[0], float(b["t_s"]), best) if span else (float(a["t_s"]), float(b["t_s"]), best)
    if span:
        wrong_spans.append(span)
    return on, wrong, unknown, events, wrong_spans


DIST_BINS = [(0, 6), (6, 8), (8, 10), (10, 12), (12, 15), (15, 99)]
VIEWS = [("front", 0, 60), ("side", 60, 110), ("back", 110, 181)]


def tracks_full(field):
    out = {}
    for item in filter(None, field.split("|")):
        p = item.split(":")
        try:
            tid, cx, cy, w, h = int(p[0]), float(p[1]), float(p[2]), float(p[3]), float(p[4])
        except (ValueError, IndexError):
            continue
        scores = tuple(float(v) for v in p[7:10]) if len(p) >= 10 and p[7] else None
        out[tid] = dict(box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), seen=p[5] == "1", scores=scores)
    return out


def truth_full(field):
    out = {}
    for item in filter(None, field.split("|")):
        p = item.split(":")
        try:
            out[p[0]] = dict(visible=p[1] == "1", box=tuple(float(v) for v in p[2:6]), facing=float(p[6]),
                             covered=float(p[7]), dist=float(p[8]))
        except (ValueError, IndexError):
            continue
    return out


def active_window(vision_csv):
    """(start, end) node-clock seconds of Offboard tracking from the run's node log, or None."""
    node = vision_csv.replace("_vision.csv", ".csv")
    if not os.path.exists(node):
        return None
    ts = [float(r["t_s"]) for r in csv.DictReader(open(node)) if r.get("state") in ("tracking", "lost", "holding")]
    return (ts[0], ts[-1]) if ts else None


def split_runs(paths, target_prefix="target"):
    cells = {}
    ev = {"drop track lost": 0, "drop not target": 0, "lock": 0, "doubt": 0, "wrong stretches >1 s": 0, "runs": 0,
          "tracking s": 0.0, "crossings": 0, "crossings with no lock at the start": 0,
          "crossings with a not-target drop": 0, "crossings with a takeover": 0}

    def add(key, field, dt):
        c = cells.setdefault(key, dict(t=0.0, seen=0.0, on=0.0, wrong=0.0, none=0.0, cls_t=0.0, cls_n=0.0, cls_c=0.0,
                                       cls_s=0.0))
        c["t"] += dt
        for f in field:
            c[f] += dt

    for path in paths:
        win = active_window(path)
        if not win:
            continue
        ev["runs"] += 1
        ev["tracking s"] += win[1] - win[0]
        rows = [r for r in csv.DictReader(open(path)) if win[0] <= float(r["t_s"]) <= win[1]]
        wrong_run = 0.0
        crossing = None                      # (no lock at start, events seen while overlapping)
        for r in rows:
            tr = truth_full(r["truth"])
            tg = next((v for k, v in tr.items() if k.startswith(target_prefix)), None)
            if tg is None:
                continue
            ov = any(iou(tg["box"], v["box"]) > 0 for k, v in tr.items() if not k.startswith(target_prefix))
            if ov and crossing is None:
                crossing = [int(r["locked_id"]) < 0, []]
            if crossing is not None:
                crossing[1].append(r.get("event") or "")
                if not ov:
                    evs = " ".join(crossing[1])
                    ev["crossings"] += 1
                    ev["crossings with no lock at the start"] += crossing[0]
                    ev["crossings with a not-target drop"] += "not target" in evs
                    ev["crossings with a takeover"] += "replaces empty" in evs
                    crossing = None
        for a, b in zip(rows, rows[1:]):
            dt = min(0.5, max(0.0, float(b["t_s"]) - float(a["t_s"])))
            for part in filter(None, (a.get("event") or "").split("; ")):
                if part.startswith("drop") and "track lost" in part:
                    ev["drop track lost"] += 1
                elif part.startswith("drop") and "not target" in part:
                    ev["drop not target"] += 1
                elif part.startswith("lock"):
                    ev["lock"] += 1
                elif part.startswith("doubt"):
                    ev["doubt"] += 1
            truth = truth_full(a["truth"])
            tname = next((n for n in truth if n.startswith(target_prefix)), None)
            if tname is None:
                continue
            tg = truth[tname]
            tracks = tracks_full(a["tracks"])
            lid = int(a["locked_id"])
            # who the lock is on (any figure in the truth, visible or not)
            on_who = None
            if lid in tracks:
                best = max(truth, key=lambda n: iou(tracks[lid]["box"], truth[n]["box"]))
                if iou(tracks[lid]["box"], truth[best]["box"]) >= 0.3:
                    on_who = best
            if on_who is not None and on_who != tname:
                wrong_run += dt
            elif wrong_run > 0:
                ev["wrong stretches >1 s"] += wrong_run > 1.0
                wrong_run = 0.0
            if not tg["visible"] or tg["covered"] >= 0.5:
                continue
            fields = []
            match = [t for t in tracks.values() if t["seen"] and iou(t["box"], tg["box"]) >= 0.3]
            if match:
                fields.append("seen")
                m = max(match, key=lambda t: iou(t["box"], tg["box"]))
                if m["scores"]:
                    fields.append("cls_s")
                    k = max(range(3), key=lambda i: m["scores"][i])
                    fields.append(("cls_t", "cls_n", "cls_c")[k])
            fields.append("on" if on_who == tname else ("wrong" if on_who else "none"))
            d = tg["dist"]
            dbin = next(f"{lo}-{hi} m" if hi < 99 else f">{lo} m" for lo, hi in DIST_BINS if lo <= d < hi)
            view = next(v for v, lo, hi in VIEWS if lo <= tg["facing"] < hi)
            for key in (("all", "all"), ("dist", dbin), ("view", view)):
                add(key, fields, dt)
        if wrong_run > 1.0:
            ev["wrong stretches >1 s"] += 1
    return cells, ev


def split_table(cells):
    lines = ["split | target in view s | seen | on | wrong | none | cls t / n / c (while seen)"]
    order = [("all", "all")] + [("dist", f"{lo}-{hi} m" if hi < 99 else f">{lo} m") for lo, hi in DIST_BINS] + \
        [("view", v) for v, _lo, _hi in VIEWS]
    out = {}
    for key in order:
        c = cells.get(key)
        if not c or c["t"] <= 0:
            continue
        t = c["t"]
        s = c["cls_s"] or 1.0
        row = dict(t=round(t, 1), seen=round(c["seen"] / t, 3), on=round(c["on"] / t, 3), wrong=round(c["wrong"] / t, 3),
                   none=round(c["none"] / t, 3), cls_t=round(c["cls_t"] / s, 3), cls_n=round(c["cls_n"] / s, 3),
                   cls_c=round(c["cls_c"] / s, 3))
        out[key[1]] = row
        lines.append(f"{key[1]} | {t:.0f} | {100 * row['seen']:.0f}% | {100 * row['on']:.0f}% | {100 * row['wrong']:.1f}% | "
                     f"{100 * row['none']:.0f}% | {100 * row['cls_t']:.0f} / {100 * row['cls_n']:.0f} / {100 * row['cls_c']:.0f}%")
    return lines, out


def main():
    if "--split" in sys.argv:
        ap = argparse.ArgumentParser()
        ap.add_argument("--split", action="store_true")
        ap.add_argument("--json")
        ap.add_argument("--target", default="target")
        ap.add_argument("folders", nargs="+")
        a = ap.parse_args()
        result = {}
        for folder in a.folders:
            folder = os.path.expanduser(folder)
            paths = sorted(glob.glob(os.path.join(folder, "**", "run_*_vision.csv"), recursive=True))
            cells, ev = split_runs(paths, a.target)
            lines, table = split_table(cells)
            print(f"== {folder}: {ev['runs']} runs, {ev['tracking s']:.0f} s tracking")
            print("\n".join(lines))
            print("events: " + ", ".join(f"{k} {v:.0f}" if isinstance(v, float) else f"{k} {v}" for k, v in ev.items()
                                         if k not in ("runs", "tracking s")))
            result[folder] = dict(runs=ev["runs"], tracking_s=round(ev["tracking s"], 1), events=ev, split=table)
        if a.json:
            with open(a.json, "w") as f:
                json.dump(result, f, indent=1)
        return
    for folder in sys.argv[1:]:
        folder = os.path.expanduser(folder)
        print(f"== {folder}")
        for path in sorted(glob.glob(os.path.join(folder, "**", "run_*_vision.csv"), recursive=True)):
            on, wrong, unknown, events, spans = review(path)
            stem = os.path.basename(path).replace("_vision.csv", "")
            end = ""
            for txt in glob.glob(os.path.join(folder, "*node_*.txt")):
                body = open(txt, errors="replace").read()
                if stem in body:
                    states = re.findall(r"state (\w+) -> (\w+)(?: \(([^)]*)\))?", body)
                    end = f"{states[-1][1]}" + (f" ({states[-1][2]})" if states and states[-1][2] else "") if states else ""
            spans_txt = "; ".join(f"{s:.1f}-{e:.1f} s on {who}" for s, e, who in spans)
            print(f"{stem}  on target {on:6.1f} s  wrong {wrong:5.1f} s  unmatched {unknown:5.1f} s  end: {end}")
            if spans_txt:
                print(f"    wrong follow: {spans_txt}")
            for e in events:
                print(f"    {e}")


if __name__ == "__main__":
    main()
