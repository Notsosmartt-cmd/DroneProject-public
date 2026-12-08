"""Draw the node's boxes on a recorded run afterwards: the recording stays raw, the drawing is done on the PC.

    python -I tools/overlay_run.py <run>_vision.csv <recording.avi> <out.mp4> [--truth]

The node records the frames it processed (record_video = path.avi) and logs, for each, the recording's frame number
(rec_index), every track's box and evidence score, and the lock. This tool puts them back together:
  green box       the locked person (evidence score shown)
  red box         the lock is on a track that has no box in this frame (hidden; predicted position)
  grey boxes      other tracks (track number and evidence)
  thin yellow     the simulation's true boxes (--truth; simulation runs only)
Drawing afterwards keeps the Pi's CPU for the detector in flight, and the clean video can be looked at again with
other settings or used for labelling.
"""
import argparse
import csv
import sys

import cv2


def parse_tracks(cell):
    out = []
    for item in filter(None, cell.split("|")):
        p = item.split(":")
        cx, cy, w, h = (float(v) for v in p[1:5])
        out.append((int(p[0]), (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), p[5] == "1", float(p[6])))
    return out


def parse_truth(cell):
    out = []
    for item in filter(None, cell.split("|")):
        p = item.split(":")
        out.append((p[0], tuple(float(v) for v in p[2:6])))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vision_csv")
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--truth", action="store_true")
    a = ap.parse_args()

    rows = {}
    with open(a.vision_csv, newline="") as f:
        for r in csv.DictReader(f):
            if r["rec_index"] not in ("", "-1"):
                rows[int(r["rec_index"])] = r
    cap = cv2.VideoCapture(a.video)
    if not cap.isOpened():
        sys.exit(f"cannot open {a.video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out = cv2.VideoWriter(a.out, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    i = 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        r = rows.get(i)
        if r:
            locked = int(r["locked_id"])
            if a.truth:
                for _name, (x1, y1, x2, y2) in parse_truth(r["truth"]):
                    cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 220, 255), 1)
            for tid, (x1, y1, x2, y2), matched, ev in parse_tracks(r["tracks"]):
                if tid == locked:
                    colour = (0, 200, 0) if matched else (0, 0, 230)
                    thick = 3
                else:
                    if not matched:
                        continue
                    colour, thick = (160, 160, 160), 1
                cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), colour, thick)
                cv2.putText(img, f"{tid} {ev:+.1f}", (int(x1), max(12, int(y1) - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                            colour, 1, cv2.LINE_AA)
            label = f"t {float(r['stamp_s']):.2f}  " + (f"locked {locked}" if locked >= 0 else "searching")
            if r["event"]:
                label += f"  [{r['event']}]"
            cv2.putText(img, label, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
        out.write(img)
        i += 1
    out.release()
    print(f"wrote {a.out}: {i} frames, {len(rows)} with log rows")


if __name__ == "__main__":
    main()
