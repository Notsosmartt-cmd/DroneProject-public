"""Detector recall of the target by distance, from saved video-test runs (vision track step 14).

For every frame where the clip's truth shows the target (video_eval's own visibility rule, frames.json target_visible),
the target counts as found when video_eval matched a track to it (target_track set). Distance is the truth's
camera-to-target distance of that frame. Prints recall per distance band for each run folder given.

    python -I tools/audit/recall_by_distance.py RUN_DIR [RUN_DIR ...]      (run dirs under sim/shirt_render/runs/)
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

SR = Path(__file__).resolve().parents[2] / "sim" / "shirt_render"
VSET = SR / "synthetic_data" / "videotest_v1_2026-12-05_first_set"
BANDS = [(0, 6), (6, 8), (8, 10), (10, 12), (12, 15), (15, 30)]


def band(d):
    return next(f"{a}-{b} m" for a, b in BANDS if a <= d < b)


def main():
    for arg in sys.argv[1:]:
        run = SR / "runs" / arg
        hit, seen = defaultdict(int), defaultdict(int)
        fog_hit, fog_seen = 0, 0
        for d in sorted(p for p in run.iterdir() if (p / "frames.json").exists()):
            truth = json.loads((VSET / "clips" / d.name / "truth.json").read_text())
            dist = {f["frame"]: next((p["distance_m"] for p in f["people"] if p.get("target")), None) for f in truth["frames"]}
            fog = truth["scenario"].get("weather") == "fog" if isinstance(truth.get("scenario"), dict) else False
            for fr in json.loads((d / "frames.json").read_text()):
                if not fr.get("target_visible") or dist.get(fr["frame"]) is None:
                    continue
                b = band(dist[fr["frame"]])
                seen[b] += 1
                hit[b] += fr.get("target_track") is not None
                if fog:
                    fog_seen += 1
                    fog_hit += fr.get("target_track") is not None
        s = json.loads((run / "summary.json").read_text())
        cells = "  ".join(f"{b}: {hit[b] / seen[b]:.0%} of {seen[b]}" for b in [band(a + 0.01) for a, _ in BANDS] if seen[b])
        det = s.get("detector") or ""
        det = "stock" if not det or det.endswith("yolo11n.pt") else Path(det).parent.parent.name
        print(f"{arg:44s} detector {det} "
              f"at {s['imgsz']} px | {cells} | fog clips {fog_hit / max(1, fog_seen):.0%} of {fog_seen}")


if __name__ == "__main__":
    main()
