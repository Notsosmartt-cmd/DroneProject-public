"""Do the two person finders see the same? Two vision logs of one clip, every picture worked (video_realtime=false), compared track by track.

    python -I tools/sim_detector/check_same.py LOG_PROCESSOR_vision.csv LOG_CARD_vision.csv"""
import csv
import sys


def read(f):
    return {r["seq"]: r for r in csv.DictReader(open(f)) if r.get("tracks") is not None}


def boxes(r):
    return {q[0]: [float(x) for x in q[1:5]] for q in (t.split(":") for t in (r["tracks"] or "").split("|")) if len(q) > 5 and q[5] == "1"}


a, b = read(sys.argv[1]), read(sys.argv[2])
both = [k for k in a if k in b]
worst, n, other = [], 0, 0
for k in both:
    p, q = boxes(a[k]), boxes(b[k])
    other += set(p) != set(q) or a[k]["n_det"] != b[k]["n_det"]
    for i in set(p) & set(q):
        n += 1
        worst.append(max(abs(x - y) for x, y in zip(p[i], q[i])))
worst.sort()
print(f"{len(both)} pictures (of {len(a)} and {len(b)}): another number of people found or other tracks in {other}; {n} boxes, apart by {worst[n // 2]:.0f} px in the middle, "
      f"{worst[n * 99 // 100]:.0f} in 99%, {worst[-1]:.0f} at most" if n else "nothing to compare")
