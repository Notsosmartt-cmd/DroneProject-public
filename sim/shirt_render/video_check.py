"""Check the video motion and camera on a real MPFB person (docs/VIDEO_TEST_PLAN.md, steps 1 and 3).

    blender --background --python video_check.py -- SCENARIO.json OUT_DIR [--render] [--seconds S]

Builds one person in the printed shirt on an empty ground, plays the scenario's first person frame by frame (video_motion
Walker) and measures foot slide on the posed skeleton: a walking foot counts as planted while its toe end moves sideways
under 0.5 m/s, and slide is the distance it covers while planted. With --render, also
renders small frames (640 x 360, 16 samples) from the scenario's drone camera and encodes them with ffmpeg to check.mp4.
Prints VIDEO_CHECK with the numbers; pass: median planted-toe movement within 1.5 cm of the source clips' own (3.5-5 cm per
step from heel-to-toe roll; motion_clips.py data) and the camera within its limits.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from env_common import aim, new_camera, render_to, setup_cycles  # noqa: E402
from people import Person  # noqa: E402
from video_motion import Clips, plan_clip  # noqa: E402

FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe"


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    do_render = "--render" in argv
    seconds = float(argv[argv.index("--seconds") + 1]) if "--seconds" in argv else None
    scenario = json.loads(Path(argv[0]).read_text())
    if seconds:
        scenario["seconds"] = seconds
    out = Path(argv[1])
    (out / "frames").mkdir(parents=True, exist_ok=True)
    for o in list(bpy.data.objects):
        if o.type == "MESH":
            bpy.data.objects.remove(o)
    scene = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=80)
    ground = bpy.context.object
    mat = bpy.data.materials.new("ground")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.25, 0.3, 0.2, 1)
    ground.data.materials.append(mat)
    world = bpy.data.worlds.new("check_world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    scene.world = world
    sun = bpy.data.lights.new("check_sun", "SUN")
    sun.energy = 3
    sun_obj = bpy.data.objects.new("check_sun", sun)
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (0.7, 0.2, 0.8)
    mpfb = Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
    spec = {"height": 1.70, "gender": 0.0, "weight": 0.5, "top": (128, 130, 134), "sleeves": "long", "skin": (196, 150, 124),
            "hair": (46, 30, 22), "legs": (60, 66, 78), "shoes": (35, 36, 40),
            "pants_asset": mpfb / "clothes" / "elvs_male_trouser" / "elvs_male_trouser.mhclo"}
    person = Person("walker", spec)
    person.show(True)
    person.restyle("target")
    clips = Clips(HERE / "out" / "motion_clips.json")
    rest = person.rig.data.bones
    scenario["people"][0]["leg_m"] = (rest["upperleg01.L"].head_local - rest["foot.L"].head_local).length * person.rig.matrix_world.to_scale()[0]
    people, cam_path = plan_clip(scenario, clips)
    track = people[scenario["people"][0]["id"]].frames
    if do_render:
        setup_cycles(16, 640, 360)
        cam = new_camera("check_cam")
        scene.camera = cam
    feet = {"L": [], "R": []}
    for f, fr in enumerate(track):
        person.mocap(fr["points"], clips.joints)
        person.stand_on_ground(fr["xy"], fr["heading"])
        for s in "LR":
            pb = person.rig.pose.bones[f"foot.{s}"]
            feet[s].append(tuple(person.rig.matrix_world @ pb.tail))
        if do_render:
            aim(cam, cam_path.eye[f], cam_path.look[f])
            render_to(out / "frames" / f"frame_{f:05d}.png")
    # planted-foot slide: a walking foot counts as planted while it moves sideways under 0.5 m/s; slide is the distance it
    # covers while planted (a planted foot should not move at all)
    L, R = np.array(feet["L"]), np.array(feet["R"])
    fps = scenario["fps"]
    slides, walking = [], np.array([fr["kind"] == "walk" for fr in track])
    for P in (L, R):
        step = np.r_[np.inf, np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1)]
        planted = (step * fps < 0.5) & walking
        start = None
        for i, p in enumerate(list(planted) + [False]):
            if p and start is None:
                start = i
            elif not p and start is not None:
                if i - start >= 2:
                    slides.append(float(step[start + 1:i].sum()))
                start = None
    result = {"leg_m": round(scenario["people"][0]["leg_m"], 3), "frames": len(track), "steps_measured": len(slides),
              "slide_cm_median": round(float(np.median(slides)) * 100, 1) if slides else None,
              "slide_cm_90th": round(float(np.percentile(slides, 90)) * 100, 1) if slides else None,
              "camera_max_speed": round(cam_path.max_speed, 2), "camera_acc_99th": round(cam_path.max_acc, 2)}
    if do_render:
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(scenario["fps"]), "-i", str(out / "frames" / "frame_%05d.png"),
                        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out / "check.mp4")], check=False)
        result["video"] = str(out / "check.mp4")
    print("VIDEO_CHECK", json.dumps(result))


main()
