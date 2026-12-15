"""Short courses for starts and crossings that the follow course never had (problems F8, L4, F3; 2026-12-12).

    python -I sim/gazebo/course_worlds.py

Each is the textured follow world with the wearer on another path and nobody else in it:
  shirt_course_far    walks in from 35 m, facing the drone, to 6 m, turns and walks out again (F8: the start from far away)
  shirt_course_face   stands 4 m ahead facing the drone for 150 s, then walks off (L4: the start face to face)
  shirt_course_cross  from 5 m ahead walks 8 m left, 16 m right and back, at 1.3 m/s (F3: straight across the picture)
The drone starts at the origin facing +x. Output: sim/gazebo/worlds/shirt_course_*.sdf.
"""
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_world import actor_xml, timeline_waypoints  # noqa: E402
from mpfb_figures import mpfb_actors  # noqa: E402

COURSES = {
    "far": [("start", 35.0, 0.0, math.pi), ("stand", math.pi, 2.0), ("walk", [(35.0, 0.0), (6.0, 0.0)], 1.0), ("stand", math.pi, 2.0),
            ("walk", [(6.0, 0.0), (35.0, 0.0)], 1.0), ("face", math.pi)],
    "face": [("start", 4.0, 0.0, math.pi), ("stand", math.pi, 150.0), ("walk", [(4.0, 0.0), (20.0, 0.0)], 1.0), ("stand", 0.0, 4.0),
             ("walk", [(20.0, 0.0), (4.0, 0.0)], 1.0), ("face", math.pi)],
    "cross": [("start", 5.0, 0.0, 0.0), ("stand", 0.0, 8.0), ("walk", [(5.0, 0.0), (5.0, 8.0)], 1.3), ("walk", [(5.0, 8.0), (5.0, -8.0)], 1.3),
              ("walk", [(5.0, -8.0), (5.0, 0.0)], 1.3), ("face", 0.0)],
}

base = (HERE / "worlds" / "shirt_follow_mpfb_textured.sdf").read_text(encoding="utf-8")
blocks = list(re.finditer(r"    <actor name=.*?</actor>", base, flags=re.S))
for name, steps in COURSES.items():
    wps, period = timeline_waypoints(steps)
    new = mpfb_actors(actor_xml("target_blue", "actor_blue", wps, period), "mpfb")
    text = base[:blocks[0].start()] + new + base[blocks[-1].end():]
    text = text.replace('<world name="shirt_follow_mpfb_textured">', f'<world name="shirt_course_{name}">', 1)
    out = HERE / "worlds" / f"shirt_course_{name}.sdf"
    out.write_text(text, encoding="utf-8", newline="\n")
    print(f"{out.name}: {period:.0f} s a lap, {text.count('<actor ')} walker")
