"""Check video test scenarios before rendering (docs/VIDEO_TEST_PLAN.md, steps 2 and 3).

    python scenario_check.py scenarios/videotest_v1

For every scenario: plans the people and the drone camera (video_motion.plan_clip) and checks that people stay at least
0.5 m apart, that the target's chest is inside the frame (66 degrees, 1536 x 864) for at least 70% of the clip (not
required for clips named leave_return or no_target), and that the camera keeps within 3 m/s and 2 m/s^2. Exit code 1 if
any check fails.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

from video_motion import CHEST_M, Clips, plan_clip

HERE = Path(__file__).resolve().parent
W, H, FOV = 1536, 864, math.radians(66)


def in_frame(eye, look, point):
    f = np.array(look) - np.array(eye)
    f /= np.linalg.norm(f)
    right = np.cross(f, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, f)
    v = np.array(point) - np.array(eye)
    z = v @ f
    if z <= 0:
        return False
    fx = (W / 2) / math.tan(FOV / 2)
    x, y = fx * (v @ right) / z, fx * (v @ up) / z
    return abs(x) < W / 2 and abs(y) < H / 2


def main():
    folder = Path(sys.argv[1])
    clips = Clips(HERE / "out" / "motion_clips.json")
    failed = False
    for path in sorted(folder.glob("*.json")):
        sc = json.loads(path.read_text())
        people, cam = plan_clip(sc, clips)
        ids = list(people)
        n = len(cam.eye)
        min_gap = min((float(np.linalg.norm(np.subtract(people[a].frames[f]["xy"], people[b].frames[f]["xy"])))
                       for f in range(n) for i, a in enumerate(ids) for b in ids[i + 1:]), default=None)
        target = next((p["id"] for p in sc["people"] if p["role"] == "target"), None)
        seen = (np.mean([in_frame(cam.eye[f], cam.look[f], [*people[target].frames[f]["xy"], CHEST_M]) for f in range(n)])
                if target else None)
        need_view = sc["name"] not in ("leave_return", "no_target")
        problems = []
        if min_gap is not None and min_gap < 0.5:
            problems.append(f"people {min_gap:.2f} m apart")
        if need_view and seen is not None and seen < 0.7:
            problems.append(f"target in frame {seen:.0%}")
        if cam.max_speed > 3.0 or cam.max_acc > 2.0:
            problems.append(f"camera {cam.max_speed:.1f} m/s, {cam.max_acc:.1f} m/s^2")
        failed |= bool(problems)
        print(f"{sc['name']:17s} {sc['scene']:15s} {sc['weather']:6s} {n:4d} frames  people {len(ids)}  "
              f"closest {'-' if min_gap is None else f'{min_gap:.2f} m'}  target in frame {'-' if seen is None else f'{seen:.0%}'}  "
              f"camera {cam.max_speed:.1f} m/s {cam.max_acc:.1f} m/s2  {'FAIL: ' + '; '.join(problems) if problems else 'ok'}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
