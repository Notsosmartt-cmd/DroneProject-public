"""Finish a rendered video test clip (docs/VIDEO_TEST_PLAN.md, step 4): join the per-run truth parts, check that every
frame is there and that identities hold, encode the video, and draw a check sheet.

    python video_finish.py SET_DIR/clips/<clip> [--no-video]

Writes truth.json (plan, scenario and one record per frame), clip.mp4 (H.264, CRF 18, for watching; tests read the frames),
check_sheet.jpg (10 frames spread through the clip with every person's visible box: green target, red not target, yellow
can't tell, with id and label) and clip.json (frame count, render times, labels by person). Exits with an error if a frame
is missing or a person's identity is inconsistent (role or body changing between frames).
"""
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np

FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe"
COLOUR = {"target": (60, 200, 60), "not_target": (60, 60, 230), "cant_tell": (0, 210, 240)}


def main():
    clip = Path(sys.argv[1]).resolve()
    plan = json.loads((clip / "plan.json").read_text())
    scenario = json.loads((clip / "scenario.json").read_text())
    frames = {}
    for part in sorted(clip.glob("truth_part_*.json")):
        for r in json.loads(part.read_text())["frames"]:
            frames[r["frame"]] = r
    n = plan["frames"]
    missing = [f for f in range(n) if f not in frames or not (clip / "frames" / f"frame_{f:05d}.png").exists()
               or not (clip / "id" / f"id_{f:05d}.png").exists()]
    if missing:
        raise SystemExit(f"{clip.name}: {len(missing)} frames missing, first {missing[:10]}")
    who = defaultdict(set)
    for r in frames.values():
        for p in r["people"]:
            who[p["id"]].add((p["role"], p["body"], p["code"]))
    bad = {k: v for k, v in who.items() if len(v) != 1}
    if bad:
        raise SystemExit(f"{clip.name}: identity changes between frames: {bad}")
    records = [frames[f] for f in range(n)]
    (clip / "truth.json").write_text(json.dumps({"plan": plan, "scenario": scenario, "frames": records}, indent=0))

    picks = np.linspace(0, n - 1, 10).round().astype(int)
    tiles = []
    for f in picks:
        img = cv2.imread(str(clip / "frames" / f"frame_{f:05d}.png"))
        for p in frames[f]["people"]:
            if "box_visible" not in p:
                continue
            x0, y0, x1, y1 = p["box_visible"]
            c = COLOUR[p["label"]]
            cv2.rectangle(img, (x0, y0), (x1, y1), c, 3)
            cv2.putText(img, f"{p['id']} {p['label']} {p['heading_to_camera_deg']:.0f}", (x0, max(20, y0 - 8)), 0, 0.8, c, 2)
        cv2.putText(img, f"frame {f}  {f / plan['fps']:.1f} s", (12, 36), 0, 1.1, (255, 255, 255), 2)
        tiles.append(cv2.resize(img, (768, 432)))
    sheet = np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, 10, 2)])
    cv2.imwrite(str(clip / "check_sheet.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])

    if "--no-video" not in sys.argv:
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(plan["fps"]), "-i", str(clip / "frames" / "frame_%05d.png"),
                        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(clip / "clip.mp4")], check=True)
    labels = {pid: dict(Counter(p["label"] for r in records for p in r["people"] if p["id"] == pid)) for pid in who}
    render = [r["render_seconds"] + r["id_seconds"] for r in records]
    summary = {"clip": clip.name, "scene": plan["scene"], "frames": n, "fps": plan["fps"], "seconds": round(n / plan["fps"], 2),
               "sky": plan["sky"], "weather": plan["weather"].get("kind"), "place": plan["place"],
               "frame_seconds_median": round(float(np.median(render)), 2), "frame_seconds_total": round(float(np.sum(render)), 1),
               "labels by person (frames)": labels, "tests": scenario.get("tests")}
    (clip / "clip.json").write_text(json.dumps(summary, indent=1))
    print("FINISHED", json.dumps(summary))


if __name__ == "__main__":
    main()
