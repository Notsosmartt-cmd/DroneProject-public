"""The clips of video test set 2 as videos for vision_replay (tools/video2_pairs.sh), as tools/score_video_node.sh makes them: every frame, 15 a second.
    python tools/video2_clips.py OUT_DIR"""
import glob
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2

SET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sim/shirt_render/synthetic_data/videotest_v2_2026-12-10_goal_follow/clips")
out = sys.argv[1] + "/videos"
os.makedirs(out, exist_ok=True)


def make(clip):
    to = f"{out}/{clip}.avi"
    frames = sorted(glob.glob(f"{SET}/{clip}/frames/frame_*.png"))
    h, w = cv2.imread(frames[0]).shape[:2]
    v = cv2.VideoWriter(to + ".part.avi", cv2.VideoWriter_fourcc(*"MJPG"), 15, (w, h))
    for f in frames:
        v.write(cv2.imread(f))
    v.release()
    os.replace(to + ".part.avi", to)
    return f"{clip}: {len(frames)} frames, {w} x {h}"


with ThreadPoolExecutor(4) as ex:
    print("\n".join(ex.map(make, sorted(os.listdir(SET)))))
