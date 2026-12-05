"""Summarise a Pi benchmark run and score its person detections against the reviewed labels of the shirt video.

    python -I tools/pi_bench/score_bench.py <results_dir> <labels/index.csv> [--video v2416] [--clip-start 53]

The benchmark clip is the person stretch of v2416 starting at --clip-start seconds; benchmark frame n (1-based,
counting warm-up) is clip frame n-1 at 30 fps. Labelled frames every 0.5 s: 'target' = wearer in view (box reviewed),
'missed' = in view but the stock detector missed it at 1280 px, 'out_of_view' = nobody in view.
"""
import argparse
import csv
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("results")
ap.add_argument("labels")
ap.add_argument("--video", default="v2416")
ap.add_argument("--clip-start", type=float, default=53.0)
ap.add_argument("--fps", type=float, default=30.0)
a = ap.parse_args()

labels = [r for r in csv.DictReader(open(a.labels)) if r["video"] == a.video]
res = Path(a.results)
rows = []
for summ in sorted(res.glob("*_summary.json")):
    s = json.loads(summ.read_text())
    frames = {int(r["frame"]): r for r in csv.DictReader(open(res / f"{s['model']}_frames.csv"))}
    lo, hi = min(frames), max(frames)
    hit = {"target": [0, 0], "missed": [0, 0], "out_of_view": [0, 0]}
    for lab in labels:
        n = round((float(lab["t_s"]) - a.clip_start) * a.fps) + 1
        if lab["status"] in hit and lo <= n <= hi:
            hit[lab["status"]][1] += 1
            hit[lab["status"]][0] += int(frames[n]["persons"]) > 0
    rows.append((s, hit))

print("| Model | Input | FPS | Median ms | p95 ms | Max ms | Inference ms | Peak °C | Min MHz | Wearer found (labelled in view) | Found when 1280 px missed | Boxes with nobody in view |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for s, h in rows:
    t, m, o = h["target"], h["missed"], h["out_of_view"]
    print(f"| {s['model'].split('_')[0]} | {s['imgsz']} | {s['fps_detect_only']} | {s['detect_ms_median']} | {s['detect_ms_p95']} | "
          f"{s['detect_ms_max']} | {s['infer_ms_median']} | {s['temp_c_max']} | {s['arm_mhz_min']} | "
          f"{t[0]}/{t[1]} ({100 * t[0] / max(t[1], 1):.0f}%) | {m[0]}/{m[1]} | {o[0]}/{o[1]} |")
s0 = rows[0][0]
print(f"\nFrames per run: {s0['frames']} after {s0['warmup']} warm-up; video read median {s0['read_ms_median']} ms; "
      f"threads {s0['threads']}; throttle flags seen: {sorted({f for s, _ in rows for f in s['throttled_flags_seen']})}")
