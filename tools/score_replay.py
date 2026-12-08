"""Compare detector models on identical footage: how well do the replayed tracks cover the target?

    python3 -I tools/score_replay.py <flight vision log> <replay vision log> [<flight vision log> <replay vision log> ...]

A flight with `record_video = clip.avi` writes the raw frames and a vision log (`run_<stamp>_vision.csv`) holding every
figure's true box per frame and the frame's place in the recording (`rec_index`). `vision_replay` then runs any detector
over the clip and writes its own vision log (tracks per frame). This puts them together, frame for frame:

  hit          a track box with a detection on it overlaps the target's true box (IoU >= 0.3)
  recall       hits among frames where the truth has the target in view and not covered (`visible`)
  gaps         time between consecutive hits, anywhere (hidden, out of view, missed): the node stops when no box is seen
               for 3 s, so gaps over 3 s are the failures that matter; gaps over 2 s are the near misses
  stray boxes  detections that match no figure at all (IoU < 0.1 with every true box), per 1,000 frames

The clips are from the Gazebo flights, so they say how a model copes with the hiding box, the crossing figure and the
small distant target; they do not say how it does on real people.
"""
import sys

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from score_vision import boxes_iou, load_vision  # noqa: E402

TARGET = "target_blue"


def frames_by_rec(path):
    import csv
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["rec_index"] not in ("", "-1"):
                out[int(r["rec_index"])] = r
    return out


def score(flight_log, replay_log):
    from score_vision import parse_tracks, parse_truth
    truth_rows = frames_by_rec(flight_log)
    replay = load_vision(replay_log)
    import csv
    seqs = [int(r["seq"]) for r in csv.DictReader(open(replay_log, newline=""))]
    hit_times, visible, hits_visible, frames, stray = [], 0, 0, 0, 0
    first_t = last_t = None
    for fr, seq in zip(replay, seqs):
        row = truth_rows.get(seq)
        if row is None:
            continue
        truth = parse_truth(row["truth"])
        t = fr["stamp"]
        first_t = t if first_t is None else first_t
        last_t = t
        frames += 1
        target = truth.get(TARGET)
        matched = [tr["box"] for tr in fr["tracks"] if tr["matched"]]
        hit = bool(target) and any(boxes_iou(target["box"], b) >= 0.3 for b in matched)
        if hit:
            hit_times.append(t)
        if target and target["visible"] and target["covered"] < 0.5:
            visible += 1
            hits_visible += hit
        stray += sum(1 for b in matched if all(boxes_iou(b, f["box"]) < 0.1 for f in truth.values()))
    gaps = [b - a for a, b in zip(hit_times, hit_times[1:])]
    if hit_times:
        gaps += [hit_times[0] - first_t, last_t - hit_times[-1]]  # before the first and after the last hit
    return dict(frames=frames, recall=hits_visible / visible if visible else float("nan"),
                longest=max(gaps, default=float("nan")), over2=sum(g > 2.0 for g in gaps),
                over3=sum(g > 3.0 for g in gaps), stray=1000.0 * stray / max(1, frames), seconds=last_t - first_t)


def main():
    args = sys.argv[1:]
    if len(args) < 2 or len(args) % 2:
        sys.exit(__doc__)
    tot = dict(frames=0, over2=0, over3=0, stray=0.0, rec=[], longest=0.0, seconds=0.0)
    for flight, replay in zip(args[::2], args[1::2]):
        s = score(flight, replay)
        tot["frames"] += s["frames"]
        tot["over2"] += s["over2"]
        tot["over3"] += s["over3"]
        tot["rec"].append(s["recall"])
        tot["longest"] = max(tot["longest"], s["longest"])
        tot["seconds"] += s["seconds"]
        tot["stray"] += s["stray"] * s["frames"] / 1000.0
    print(f"{tot['frames']} frames ({tot['seconds']:.0f} s): recall {100 * sum(tot['rec']) / len(tot['rec']):.1f}% "
          f"(per clip {', '.join(f'{100 * r:.1f}' for r in tot['rec'])}), longest gap {tot['longest']:.2f} s, "
          f"gaps over 2 s: {tot['over2']}, over 3 s: {tot['over3']}, stray boxes {1000 * tot['stray'] / tot['frames']:.1f} per 1,000 frames")


if __name__ == "__main__":
    main()
