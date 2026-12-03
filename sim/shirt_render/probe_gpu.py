"""Time one fixed scene under different card settings, to see where the time goes.

    blender --background --python probe_gpu.py -- --device HIP --tag amd

Every frame re-poses five walking people, as the data renders do. For each setting it
records wall time and the processor time used by this Blender process during the render.
"""
import argparse
import json
import math
import random
import statistics as st
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from people import Person, material  # noqa: E402

args = argparse.ArgumentParser()
args.add_argument("--device", required=True, choices=["OPTIX", "CUDA", "HIP"])
args.add_argument("--hiprt", type=int, default=0)
args.add_argument("--tag", required=True)
args.add_argument("--loop", type=int, default=0, help="if set, render this many frames at 32 samples only")
args.add_argument("--nodenoise", action="store_true")
args = args.parse_args(sys.argv[sys.argv.index("--") + 1:])
random.seed(0)

bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene
people = []
for i, (height, top) in enumerate([(1.78, "target"), (1.72, (14, 45, 112)), (1.68, (150, 34, 36)), (1.84, (128, 130, 134)), (1.66, (24, 24, 26))]):
    people.append(Person(f"p{i}", {"height": height, "gender": float(i % 2 == 0), "top": top, "sleeves": "long",
                                   "skin": (150, 104, 82), "hair": (32, 23, 18), "legs": (60, 66, 78), "shoes": (35, 36, 40)}))
bpy.ops.mesh.primitive_plane_add(size=300)
bpy.context.object.data.materials.append(material("ground", (100, 110, 70)))
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.rotation_euler = 3.4, (math.radians(45), 0, math.radians(-30))
scene.collection.objects.link(sun)
scene.world = bpy.data.worlds.new("sky")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.45, 0.65, 1.0, 1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.angle = math.radians(66)
cam.location = Vector((0, -8, 4))
cam.rotation_euler = (Vector((0, 0, 1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = args.device
if hasattr(prefs, "use_hiprt"):
    prefs.use_hiprt = bool(args.hiprt)
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == args.device
used = [d.name for d in prefs.devices if d.use]
scene.cycles.device = "GPU"
scene.render.use_persistent_data = True
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.image_settings.compression = 15


def frame(n, save=False):
    t = time.perf_counter()
    for i, p in enumerate(people):
        p.walk(n * 0.13 + i * 0.2)
        p.stand_on_ground((-3 + 1.5 * i + 0.05 * (n % 7), 0.6 * (i % 3)), 90 + 30 * i)
    pose = time.perf_counter() - t
    scene.render.filepath = str(HERE / "bench" / f"probe_{args.tag}.png")
    t, c = time.perf_counter(), time.process_time()
    bpy.ops.render.render(write_still=save)
    return time.perf_counter() - t, time.process_time() - c, pose


def measure(samples, denoise, count=6, save=False):
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = False       # every setting does the same amount of tracing
    scene.cycles.use_denoising = denoise != "off"
    scene.cycles.denoising_use_gpu = denoise == "gpu"
    runs = [frame(n, save) for n in range(count + 1)][1:]       # the first frame loads kernels
    wall, cpu, pose = (st.median(r[k] for r in runs) for k in range(3))
    return {"samples": samples, "denoise": denoise, "saved": save, "wall_s": round(wall, 3), "cpu_s": round(cpu, 3),
            "cpu_threads": round(cpu / wall, 1), "pose_s": round(pose, 3)}


(HERE / "bench").mkdir(exist_ok=True)
out = HERE / "bench" / f"probe_{args.tag}.json"
if args.loop:
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.denoising_use_gpu = 32, not args.nodenoise, True
    scene.cycles.use_adaptive_sampling = False
    frame(0)
    log = []
    for n in range(1, args.loop + 1):
        wall, cpu, pose = frame(n, True)
        log.append((time.time(), wall, cpu, pose))
        out.write_text(json.dumps({"device": used, "loop": log}))
else:
    results = [measure(1, "off"), measure(32, "off"), measure(256, "off"), measure(32, "gpu"), measure(32, "cpu"),
               measure(32, "gpu", save=True)]
    out.write_text(json.dumps({"device": used, "hiprt": args.hiprt, "results": results}, indent=1))
    print("PROBE", json.dumps({"device": used, "hiprt": args.hiprt}))
    for r in results:
        print("PROBE", json.dumps(r))
print("PROBE DONE")
