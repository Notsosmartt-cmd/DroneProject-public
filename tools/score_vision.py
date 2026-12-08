"""Score phase 6 runs against the simulation's truth (SIM_PLAN phase 6 step 7).

    python3 -I tools/score_vision.py [--detection] [--min-s 120] run_<stamp>.csv [...]

Reads each node log (run_<stamp>.csv) and its vision log (run_<stamp>_vision.csv, written by the node's vision
pipeline). The vision log holds, per processed frame, every track (box, evidence, identity scores) and every
figure's true box from tools/truth_bridge.py.

--detection: the detector check only (does it find Gazebo's figures?): per figure, the share of frames in which a
  track box overlaps its true box (IoU >= 0.5, and >= 0.3), by the figure's size in the image; boxes on nothing.

Otherwise, per run (from the first frame in Offboard):
  centred      |error_x| <= 0.4 in every tracking step after lock-on (lock-on: first within --lock-band of
               centre; after a gap of 1 s or more the same rule again); gaps are allowed as long as the node never
               stops (gaps are the hiding test's business)
  lock s       Offboard start to the first lock on the target
  wrong        frames locked on a figure other than the target (locked box matched to its true box)
  switches     stretches of 1 s or more locked on another figure (shorter ones happen mid-crossing, when the
               nearer figure's box covers the target's); a run passes with none
  crossings    times the crosser's true box overlapped the target's (and how many ended still locked on the target)
  backs        stretches of at least 8 s with the target's back to the camera (facing > 110 deg), and how many the
               lock held through on the same track
  gaps         times the locked target was unseen, the longest, and how many were re-seen within 3 s
  box error    median distance from the locked box centre to the target's true box centre, px
  latency      frame arrival to command sent, median and 95th percentile, ms
"""
import argparse
import csv
import os
import statistics


def boxes_iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def parse_tracks(cell):
    out = []
    for item in filter(None, cell.split("|")):
        p = item.split(":")
        tid, cx, cy, w, h, matched, ev = int(p[0]), *map(float, p[1:5]), p[5] == "1", float(p[6])
        out.append(dict(id=tid, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), matched=matched, e=ev,
                        scores=tuple(float(v) for v in p[7:10]) if p[7] else None))
    return out


def parse_truth(cell):
    out = {}
    for item in filter(None, cell.split("|")):
        p = item.split(":")
        out[p[0]] = dict(visible=p[1] == "1", box=tuple(map(float, p[2:6])), facing=float(p[6]), covered=float(p[7]))
    return out


def load_vision(path):
    frames = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            frames.append(dict(t=float(r["t_s"]), stamp=float(r["stamp_s"]), rx=float(r["rx_s"]),
                               locked=int(r["locked_id"]), seen=r["locked_seen"] == "1", event=r["event"],
                               tracks=parse_tracks(r["tracks"]), truth=parse_truth(r["truth"]),
                               detect_ms=float(r["detect_ms"])))
    return frames


def figure_of(box, truth, min_iou=0.3):
    best, best_v = None, min_iou
    for name, f in truth.items():
        v = boxes_iou(box, f["box"])
        if v >= best_v:
            best, best_v = name, v
    return best


def detection_report(frames, target):
    bands = [(0, 60), (60, 100), (100, 160), (160, 10000)]
    stats = {}
    false_boxes = 0
    for fr in frames:
        matched = [t["box"] for t in fr["tracks"] if t["matched"]]
        used = set()
        for name, f in fr["truth"].items():
            if not f["visible"] or f["covered"] > 0.5:
                continue
            h = f["box"][3] - f["box"][1]
            band = next(b for b in bands if b[0] <= h < b[1])
            ious = [boxes_iou(f["box"], m) for m in matched]
            best = max(ious, default=0.0)
            if ious and best >= 0.3:
                used.add(ious.index(best))
            s = stats.setdefault((name, band), [0, 0, 0])
            s[0] += 1
            s[1] += best >= 0.5
            s[2] += best >= 0.3
        false_boxes += sum(1 for i, m in enumerate(matched) if i not in used and figure_of(m, fr["truth"], 0.1) is None)
    print(f"{'figure':16} {'box height px':>14} {'frames':>7} {'IoU>=0.5':>9} {'IoU>=0.3':>9}")
    for (name, band), (n, a, b) in sorted(stats.items(), key=lambda kv: (kv[0][0] != target, kv[0])):
        print(f"{name:16} {band[0]:>6}-{band[1] if band[1] < 10000 else '':<7} {n:>7} {100 * a / n:>8.1f}% {100 * b / n:>8.1f}%")
    print(f"track boxes on no figure: {false_boxes} in {len(frames)} frames")


def node_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def score_run(node_csv, target, lock_band, band, min_s):
    vis_csv = node_csv[:-4] + "_vision.csv"
    rows = node_rows(node_csv)
    frames = load_vision(vis_csv)
    active = [r for r in rows if r["state"] in ("tracking", "lost", "holding", "stopped")]
    if not active:
        return dict(run=os.path.basename(node_csv), ok=False, why="never in Offboard")
    t_start = float(active[0]["t_s"])
    frames = [fr for fr in frames if fr["t"] >= t_start]

    # Which figure is locked in each frame
    locked_fig = []
    for fr in frames:
        name = None
        if fr["locked"] >= 0:
            tr = next((t for t in fr["tracks"] if t["id"] == fr["locked"]), None)
            if tr and tr["matched"]:
                name = figure_of(tr["box"], fr["truth"]) or "nothing"
            else:
                name = "unseen"
        locked_fig.append(name)
    first_lock = next((fr["t"] for fr, n in zip(frames, locked_fig) if n == target), None)
    wrong = sum(1 for n in locked_fig if n not in (None, target, "unseen", "nothing"))
    # A switch: locked on another figure for at least 1 s in a row. Shorter stretches happen mid-crossing, when the
    # nearer figure's box covers the target's; they are counted as wrong frames only.
    switches, run_start = 0, None
    for fr, n in zip(frames + [None], locked_fig + [None]):
        other = n not in (None, target, "unseen", "nothing")
        if other and run_start is None:
            run_start = fr["t"]
        elif not other and run_start is not None:
            end = fr["t"] if fr else frames[-1]["t"]
            switches += end - run_start >= 1.0
            run_start = None

    # Crossings: the crosser's true box overlapping the target's
    crossings, crossings_kept, inside = 0, 0, False
    for i, fr in enumerate(frames):
        tb = fr["truth"].get(target)
        others = [f for n, f in fr["truth"].items() if n != target]
        over = bool(tb) and any(boxes_iou(tb["box"], o["box"]) > 0.05 and o["visible"] and tb["visible"] for o in others)
        if over and not inside:
            crossings += 1
            inside = True
            lock_before = fr["locked"]
        elif not over and inside:
            inside = False
            # kept if still locked on the same track and it is the target once seen again (next 1 s)
            later = [n for f2, n in zip(frames[i:], locked_fig[i:]) if f2["t"] - fr["t"] < 1.0 and n not in (None, "unseen")]
            crossings_kept += fr["locked"] == lock_before and lock_before >= 0 and (not later or later[0] == target)

    # Back views of at least 8 s
    backs, backs_held, start = 0, 0, None
    for i, fr in enumerate(frames + [None]):
        back = fr is not None and target in fr["truth"] and fr["truth"][target]["facing"] > 110
        if back and start is None:
            start = i
        elif not back and start is not None:
            seg = frames[start:i]
            if seg[-1]["t"] - seg[0]["t"] >= 8.0:
                backs += 1
                ids = {f["locked"] for f in seg}
                backs_held += len(ids) == 1 and seg[0]["locked"] >= 0 and locked_fig[start] in (target, "unseen")
            start = None

    # Gaps in the locked target being seen (after the first lock)
    gaps, gap_t0, longest, regained = 0, None, 0.0, 0
    for fr, n in zip(frames, locked_fig):
        if first_lock is None or fr["t"] < first_lock:
            continue
        if n != target and gap_t0 is None:
            gap_t0 = fr["t"]
        elif n == target and gap_t0 is not None:
            d = fr["t"] - gap_t0
            gaps += 1
            longest = max(longest, d)
            regained += d < 3.0
            gap_t0 = None

    # Box error against the true target
    errs = []
    for fr, n in zip(frames, locked_fig):
        if n == target:
            tr = next(t for t in fr["tracks"] if t["id"] == fr["locked"])
            tb = fr["truth"][target]["box"]
            errs.append(((tr["box"][0] + tr["box"][2] - tb[0] - tb[2]) ** 2 / 4
                         + (tr["box"][1] + tr["box"][3] - tb[1] - tb[3]) ** 2 / 4) ** 0.5)

    # Centred, from the node log. The window opens when the target is first within lock_band of centre (the phase 5
    # lock-on rule); after a gap of 1 s or more (hidden, out of view) it opens again the same way, since the target
    # comes back where it walked to while the drone hovered.
    lock_i = next((i for i, r in enumerate(active) if r["state"] == "tracking" and abs(float(r["error_x"])) <= lock_band), None)
    tracking = [r for r in active[lock_i:]] if lock_i is not None else []
    ex, settling, last_seen_t = [], False, None
    for r in tracking:
        t = float(r["t_s"])
        if r["state"] != "tracking":
            continue
        if last_seen_t is not None and t - last_seen_t >= 1.0:
            settling = True
        last_seen_t = t
        e = abs(float(r["error_x"]))
        if settling and e <= lock_band:
            settling = False
        if not settling:
            ex.append(e)
    dur = float(tracking[-1]["t_s"]) - float(tracking[0]["t_s"]) if tracking else 0.0
    stopped = any(r["state"] == "stopped" for r in active)
    lat = sorted((float(r["command_sent_s"]) - float(r["capture_s"])) * 1000 for r in active
                 if r["state"] == "tracking" and r["command_sent_s"] and r["capture_s"])
    worst = max(ex) if ex else float("nan")
    why = []
    if dur < min_s:
        why.append(f"only {dur:.0f} s")
    if stopped:
        why.append("stopped")
    if ex and worst > band:
        why.append(f"worst {worst:.2f}")
    if switches:
        why.append(f"{switches} switches")
    ok = not why
    return dict(run=os.path.basename(node_csv), ok=ok, why=", ".join(why) or "pass", dur=dur,
                lock_s=(first_lock - t_start) if first_lock else float("nan"), worst=worst,
                mean=statistics.mean(ex) if ex else float("nan"), wrong=wrong, switches=switches,
                crossings=crossings, crossings_kept=crossings_kept, backs=backs, backs_held=backs_held,
                gaps=gaps, gaps_regained=regained, longest_gap=longest,
                box_err=statistics.median(errs) if errs else float("nan"),
                lat50=lat[len(lat) // 2] if lat else float("nan"), lat95=lat[int(0.95 * (len(lat) - 1))] if lat else float("nan"),
                det_ms=statistics.median(fr["detect_ms"] for fr in frames) if frames else float("nan"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--detection", action="store_true")
    ap.add_argument("--target", default="target_blue")
    ap.add_argument("--min-s", type=float, default=120.0)
    ap.add_argument("--band", type=float, default=0.4)
    ap.add_argument("--lock-band", type=float, default=0.25)
    ap.add_argument("csv", nargs="+")
    a = ap.parse_args()
    if a.detection:
        frames = []
        for p in a.csv:
            frames += load_vision(p if p.endswith("_vision.csv") else p[:-4] + "_vision.csv")
        detection_report(frames, a.target)
        return
    res = [score_run(p, a.target, a.lock_band, a.band, a.min_s) for p in a.csv]
    hdr = ("run", "result", "s", "lock s", "worst", "mean", "wrong", "switch", "cross kept", "backs held",
           "gaps <3 s", "longest", "box err", "lat ms 50/95", "det ms")
    print(" | ".join(hdr))
    for r in res:
        if "dur" not in r:
            print(f"{r['run']} | {r['why']}")
            continue
        print(f"{r['run']} | {r['why']} | {r['dur']:.0f} | {r['lock_s']:.1f} | {r['worst']:.2f} | {r['mean']:.2f} | "
              f"{r['wrong']} | {r['switches']} | {r['crossings_kept']}/{r['crossings']} | {r['backs_held']}/{r['backs']} | "
              f"{r['gaps_regained']}/{r['gaps']} | {r['longest_gap']:.1f} | {r['box_err']:.0f} | "
              f"{r['lat50']:.0f}/{r['lat95']:.0f} | {r['det_ms']:.1f}")
    done = [r for r in res if "dur" in r]
    print(f"passed {sum(r['ok'] for r in done)} of {len(res)}; crossings kept {sum(r['crossings_kept'] for r in done)}"
          f"/{sum(r['crossings'] for r in done)}; backs held {sum(r['backs_held'] for r in done)}/{sum(r['backs'] for r in done)}; "
          f"gaps re-seen within 3 s {sum(r['gaps_regained'] for r in done)}/{sum(r['gaps'] for r in done)}; "
          f"switches {sum(r['switches'] for r in done)}")


if __name__ == "__main__":
    main()
