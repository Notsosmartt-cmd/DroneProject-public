"""Check a scene's Gazebo copy against the Blender scene it was made from (docs/SIM_PLAN.md, phase 10A, step 3).

Three stages, each a separate run of this file; everything goes to sim/environments/<scene>/check/ (not in git):

  1. In Blender (Windows), reading the scene the way the renders do; nothing is saved to the scene:
       blender -b --disable-autoexec sim/environments/<scene>/scene.blend --python tools/layout_check.py -- [--no-render]
     - 2,000 random points 0.5 to 6 m above the ground in the search box: is any geometry within 0.3 m (102 rays each)?
     - the ground height under each of those points;
     - every trunk in the layout, found again by level rays at 0.7 m across its listed circle from 24 sides and a
       circle fitted to the hits (--trunks-only does just this again and keeps the rest of an earlier run);
     - a sweep at 0.7 m for trunks the layout does not list;
     - five camera poses (the hover above the launch point and four more among the trees): what each pixel shows
       (nothing, ground, a tree, another thing), and a render of the view.
  2. In WSL, with the Gazebo that PX4 uses:
       python3 -I tools/layout_check.py <scene> --gazebo
     builds worlds/scene_<scene>_views.sdf (the layout's shapes, unlit, one colour per kind) with a fixed camera at
     each of the five poses, starts a Gazebo server on its own partition (drawing on the graphics card through
     sim/gazebo/mesa_env.sh, as run_sim.sh does; --software for llvmpipe, how the first checks ran), saves one frame per
     camera and stops the server.
  3. Anywhere (needs numpy; Pillow for the pictures):
       python -I tools/layout_check.py <scene>
     scores the copy against the pass marks and writes check/report.json and the overlay pictures.

Pass marks (the plan's): at most 1% of the points solid in Blender but outside every collision shape of the copy; ground
height within 0.1 m at the median and 0.3 m at worst; each trunk within 0.2 m. For the five views the plan gives no
number; this script asks that at least 95% of the pixels where Blender shows a tree or another listed thing lie
under a shape in Gazebo's frame, and saves the pictures to look at. A world built without its low boxes (--min-box)
is scored on its trees, and the pixels of the other listed things are counted beside that.
"""
import json
import math
import os
import random
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "sim" / "gazebo"))
HFOV = 1.74                       # PX4's mono_cam, radians across
VIEW_W, VIEW_H = 320, 240         # the per-pixel comparison; Gazebo's frames and the renders are twice this
REACH = 0.3
try:
    import bpy
except ImportError:
    bpy = None


def ray_dirs(n=96):
    """Directions spread evenly over the sphere, plus the six axes."""
    out = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        r, a = math.sqrt(1 - z * z), k * math.pi * (3 - math.sqrt(5))
        out.append((r * math.cos(a), r * math.sin(a), z))
    return out


# ============================== stage 1: inside Blender ==============================
def blender_stage():
    import argparse

    import numpy as np
    from mathutils import Vector

    sys.path.insert(0, str(REPO / "sim" / "shirt_render"))
    from env_common import aim, cast, daylight, match_render, new_camera, render_to, setup_cycles
    from env_compose import COMPOSE
    from env_scenes import SCENES
    from make_world import inside_shape, layout_shapes

    ap = argparse.ArgumentParser()
    ap.add_argument("--points", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--no-render", action="store_true", help="skip the five rendered views (the per-pixel maps are still made)")
    ap.add_argument("--trunks-only", action="store_true", help="only find the trunks again; keep the rest of check/blender.json")
    ap.add_argument("--gpu", action="store_true", help="render the views on the graphics card, as the training renders do")
    ap.add_argument("--threads", type=int, default=8, help="processor threads for the rendered views")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    folder = Path(bpy.data.filepath).parent
    name = folder.name
    cfg = SCENES[name]
    layout = json.loads((folder / "layout.json").read_text(encoding="utf-8"))
    out = folder / "check"
    out.mkdir(exist_ok=True)
    start = time.time()
    scene = bpy.context.scene
    scene.frame_set(scene.frame_current)
    if cfg.get("compose"):
        COMPOSE[cfg["compose"]]()
    if cfg["match"]:
        match_render()
    bpy.context.view_layer.update()
    if layout["settings"].get("rules", {}).get("fast_rays"):
        # scenes with hundreds of thousands of instances (Winter Forest): sim/gazebo/fast_rays.py, as the layout was read
        import env_common
        from env_common import volume_only
        from fast_rays import Rays, compare
        rays = Rays(bpy.context.evaluated_depsgraph_get(), lambda o: not (o.hide_render or volume_only(o)))
        agree, differ = compare(rays, env_common.cast, 100, (cfg["x"], cfg["y"], (cfg["z"][0], cfg["z"][1] + 8)), seed=args.seed)
        print(f"CHECK fast rays: {rays.count} instances; {agree} of 100 random rays agree with scene.ray_cast; differ: {differ[:3]}", flush=True)
        cast = rays.cast
    else:
        rays = None
    ground_names = set(cfg["ground"])
    zlo, zhi = cfg["z"]
    rng = random.Random(args.seed)
    tree_sources = {t["source"] for t in layout["trees"]}
    tree_parts = tree_sources | set(layout.get("attached_sources", []))   # branch sprays joined to trunks (Winter Forest)
    box_sources = set(layout["box_sources"])

    def ground_height(x, y):
        """As in sim/gazebo/scene_layout.py: down from under the crowns, down from the top, then up from below (with fast
        rays: straight at the ground objects, from the top first where the layout's rules say ground_from_top)."""
        if rays is not None:
            top_first = layout["settings"].get("rules", {}).get("ground_from_top")
            for z, way in ((zhi + 60, -1), (zlo - 3.0, 1)) if top_first else ((zhi + 2.0, -1), (zhi + 60, -1), (zlo - 3.0, 1)):
                hit = rays.cast((x, y, z), (0, 0, way), (z - (zlo - 3.0) if way < 0 else zhi + 60 - z) + 0.01, only=ground_names)
                if hit:
                    return hit[0].z
            return None
        for z, way, steps in ((zhi + 2.0, -1, 60), (zhi + 60, -1, 120), (zlo - 3.0, 1, 60)):
            for _ in range(steps):
                hit = cast((x, y, z), (0, 0, way), (z - (zlo - 3.0) if way < 0 else zhi + 60 - z) + 0.01)
                if not hit:
                    break
                if hit[2].name in ground_names:
                    return hit[0].z
                z = hit[0].z + way * 0.01
        return None

    # --- random points: is anything within reach?
    dirs = ray_dirs()
    points, off_ground = [], 0
    while len(points) < (0 if args.trunks_only else args.points):
        x, y = rng.uniform(*cfg["x"]), rng.uniform(*cfg["y"])
        g = ground_height(x, y)
        if g is None:
            off_ground += 1
            continue
        z = g + rng.uniform(0.5, 6.0)
        nearest, who = None, None
        for d in dirs:
            hit = cast((x, y, z), d, REACH)
            if hit:
                dist = (hit[0] - Vector((x, y, z))).length
                if nearest is None or dist < nearest:
                    nearest, who = dist, hit[2].name
        points.append([round(x, 3), round(y, 3), round(z, 3), round(g, 3), None if nearest is None else round(nearest, 3), who])
    print(f"CHECK points: {len(points)}, {sum(p[4] is not None for p in points)} with geometry within {REACH} m, "
          f"{off_ground} draws off the ground, {time.time() - start:.0f} s", flush=True)

    # --- every listed trunk, found again by level rays at 0.7 m
    def own_hit(origin, direction, reach, source):
        if rays is not None:                                     # fast rays can skip other objects directly
            hit = rays.cast(origin, direction, reach, only={source})
            return None if hit is None else hit[0]
        o, left = Vector(origin), reach
        for _ in range(30):
            hit = cast(o, direction, left)
            if not hit:
                return None
            if hit[2].name == source:
                return hit[0]
            left -= (hit[0] - o).length + 0.002
            o = hit[0] + Vector(direction) * 0.002
            if left <= 0:
                return None
        return None

    def circle_through(a, b, c):
        d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
        if abs(d) < 1e-9:
            return None
        ux = ((a @ a) * (b[1] - c[1]) + (b @ b) * (c[1] - a[1]) + (c @ c) * (a[1] - b[1])) / d
        uy = ((a @ a) * (c[0] - b[0]) + (b @ b) * (a[0] - c[0]) + (c @ c) * (b[0] - a[0])) / d
        return ux, uy, math.hypot(a[0] - ux, a[1] - uy)

    trunks, pick = [], random.Random(args.seed + 1)
    for tree in layout["trees"]:
        for k, tr in enumerate(tree["trunks"]):
            # level rays across the listed circle from 24 sides, 4 cm apart, so a trunk thinner than the listed radius
            # is still hit; hits outside the listed circle belong to a neighbour (pines stand 0.3 m apart in places)
            size, z, hits = tr["radius"], tree["base_z"] + 0.7, []
            for a in range(24):
                u = (math.cos(a * math.pi / 12), math.sin(a * math.pi / 12))
                for m in range(-int(size / 0.04), int(size / 0.04) + 1):
                    ox_, oy_ = tr["x"] + (size + 0.5) * u[0] - m * 0.04 * u[1], tr["y"] + (size + 0.5) * u[1] + m * 0.04 * u[0]
                    p = own_hit((ox_, oy_, z), (-u[0], -u[1], 0), 2 * size + 1.0, tree["source"])
                    if p is not None and math.hypot(p.x - tr["x"], p.y - tr["y"]) <= size + 0.05:
                        hits.append((p.x, p.y))
            # the circle most hits lie on (two trunks can share the window), then a least-squares fit to those hits
            fit, h = None, np.array(hits)
            if len(h) >= 8:
                best = []
                for _ in range(300):
                    c = circle_through(*h[pick.sample(range(len(h)), 3)])
                    if c is None or not 0.03 <= c[2] <= 1.0:
                        continue
                    on = int((np.abs(np.hypot(h[:, 0] - c[0], h[:, 1] - c[1]) - c[2]) < 0.03).sum())
                    best.append((on, c))
                if best:
                    most = max(b[0] for b in best)
                    on, c = min((b for b in best if b[0] >= max(8, 0.6 * most)),
                                key=lambda b: math.hypot(b[1][0] - tr["x"], b[1][1] - tr["y"]), default=(0, None))
                    if c is not None:
                        near = h[np.abs(np.hypot(h[:, 0] - c[0], h[:, 1] - c[1]) - c[2]) < 0.03]
                        sol = np.linalg.lstsq(np.c_[2 * near, np.ones(len(near))], (near ** 2).sum(axis=1), rcond=None)[0]
                        fit = (float(sol[0]), float(sol[1]), math.sqrt(max(sol[2] + sol[0] ** 2 + sol[1] ** 2, 0)))
                        hits = near.tolist()
            if len(trunks) % 500 == 499:
                print(f"CHECK trunks: {len(trunks) + 1} done, {time.time() - start:.0f} s", flush=True)
            trunks.append({"tree": tree["id"], "trunk": k, "hits": len(hits),
                           "fit": None if fit is None else [round(v, 3) for v in fit],
                           "offset": None if fit is None else round(math.hypot(fit[0] - tr["x"], fit[1] - tr["y"]), 3)})
    found = [t for t in trunks if t["offset"] is not None]
    print(f"CHECK trunks: {len(found)} of {len(trunks)} found again, worst offset "
          f"{max((t['offset'] for t in found), default=0):.3f} m, {time.time() - start:.0f} s", flush=True)
    if args.trunks_only:
        earlier = json.loads((out / "blender.json").read_text(encoding="utf-8"))
        if earlier["layout_made"] != layout["made"]:
            raise SystemExit("check/blender.json is from another layout.json: run the whole stage")
        earlier["trunks"] = trunks
        (out / "blender.json").write_text(json.dumps(earlier, separators=(",", ":")), encoding="utf-8")
        return

    # --- sweep at 0.7 m: a spot with tree geometry on all four sides within 1 m is inside a trunk; is it a listed one?
    listed = [(tr["x"], tr["y"], tr["radius"]) for tree in layout["trees"] for tr in tree["trunks"]]
    g = layout["ground"]
    flat = g["type"] == "plane"
    if flat and not tree_sources:
        x_lo = x_hi = y_lo = y_hi = 0.0
    elif flat:
        xs = [c for tree in layout["trees"] for s in tree["shapes"] for c in (s[1] - s[3], s[1] + s[3])]
        ys = [c for tree in layout["trees"] for s in tree["shapes"] for c in (s[2] - s[3], s[2] + s[3])]
        x_lo, x_hi, y_lo, y_hi = min(xs), max(xs), min(ys), max(ys)
    else:
        x_lo, x_hi, y_lo, y_hi = g["x0"], g["x0"] + (g["nx"] - 1) * g["cell"], g["y0"], g["y0"] + (g["ny"] - 1) * g["cell"]
    step, swept, inside, unlisted = 0.2, 0, 0, []
    for i in range(int((x_hi - x_lo) / step) + 1 if tree_sources else 0):      # a layout without trees has no trunks to miss
        for j in range(int((y_hi - y_lo) / step) + 1):
            x, y = x_lo + i * step, y_lo + j * step
            if flat:
                gz = g["z"]
            else:
                row = g["z"][min(int(round((x - g["x0"]) / g["cell"])), g["nx"] - 1)]
                gz = row[min(int(round((y - g["y0"]) / g["cell"])), g["ny"] - 1)]
                if gz is None:
                    continue
            swept += 1
            sides = 0
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
                hit = cast((x, y, gz + 0.7), d, 1.0)
                if not hit or hit[2].name not in tree_sources:
                    break
                sides += 1
            if sides == 4:
                inside += 1
                if not any(math.hypot(x - c[0], y - c[1]) <= c[2] + 0.2 for c in listed):
                    unlisted.append([round(x, 2), round(y, 2)])
    print(f"CHECK sweep: {swept} spots, {inside} inside a trunk, {len(unlisted)} of those not at a listed trunk, "
          f"{time.time() - start:.0f} s", flush=True)

    # --- five camera poses: the hover above the launch point, then four among the trees
    grown = layout_shapes(layout, REACH)
    ox, oy, oz = layout["frame"]["offset"]
    la = layout["launch"]
    poses = [[la["x"], la["y"], la["z"] + 2.5, 0.0]]
    st = layout["standable"]
    cells = [(st["x0"] + i * st["cell"], st["y0"] + j * st["cell"]) for i in range(st["nx"]) for j in range(st["ny"]) if st["rows"][i][j] == "1"]
    rng.shuffle(cells)
    for x, y in cells:
        if len(poses) == 5:
            break
        gh = ground_height(x, y)
        if gh is None or any(math.hypot(x - p[0], y - p[1]) < 8 for p in poses):
            continue
        z = gh + 2.5
        if any(cast((x, y, z), d, 0.6) for d in dirs[:6]) or any(inside_shape(s, x - ox, y - oy, z - oz) for s in grown):
            continue
        # aim at a trunk 4 to 15 m away; a layout without trees (City) aims at the centre of a box taller than 1.5 m
        targets = listed or [(b[0], b[1], 0.0) for b in layout["boxes"] if b[3] - b[2] > 1.5]
        near = sorted((math.hypot(c[0] - x, c[1] - y), c) for c in targets)
        aim_at = next((c for d, c in near if 4 <= d <= 15), None)
        if aim_at is None:
            continue
        poses.append([round(x, 3), round(y, 3), round(z, 3), round(math.atan2(aim_at[1] - y, aim_at[0] - x), 4)])
    focal = (VIEW_W / 2) / math.tan(HFOV / 2)
    classes = np.zeros((len(poses), VIEW_H, VIEW_W), dtype=np.uint8)   # 0 nothing, 1 ground or unlisted, 2 tree, 3 other listed thing
    for k, (x, y, z, yaw) in enumerate(poses):
        fwd, right = Vector((math.cos(yaw), math.sin(yaw), 0)), Vector((math.sin(yaw), -math.cos(yaw), 0))
        for v in range(VIEW_H):
            for u in range(VIEW_W):
                d = fwd + right * ((u + 0.5 - VIEW_W / 2) / focal) - Vector((0, 0, 1)) * ((v + 0.5 - VIEW_H / 2) / focal)
                hit = cast((x, y, z), d, 600)
                if hit:
                    classes[k, v, u] = 2 if hit[2].name in tree_parts else 3 if hit[2].name in box_sources else 1
        print(f"CHECK view {k} mapped, {time.time() - start:.0f} s", flush=True)
    np.savez_compressed(out / "views_blender.npz", classes=classes)
    print(f"CHECK views: {len(poses)} poses mapped, {time.time() - start:.0f} s", flush=True)
    if not args.no_render:
        if args.gpu:
            setup_cycles(args.samples, VIEW_W * 2, VIEW_H * 2)
        else:                                                    # on the processor: the graphics cards may be busy with Gazebo
            render = scene.render
            render.engine = "CYCLES"
            scene.cycles.device = "CPU"
            scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.denoising_use_gpu = args.samples, True, False
            render.threads_mode, render.threads = "FIXED", args.threads
            render.use_persistent_data = render.use_compositing = render.use_sequencer = render.use_border = render.use_motion_blur = False
            render.resolution_x, render.resolution_y, render.resolution_percentage = VIEW_W * 2, VIEW_H * 2, 100
            render.image_settings.media_type = "IMAGE"
            render.image_settings.file_format, render.image_settings.color_mode = "PNG", "RGB"
            render.film_transparent = False
        if cfg["daylight"]:
            daylight(150.0, 62.0)
        cam = new_camera("check_cam", math.degrees(HFOV))
        scene.camera = cam
        for k, (x, y, z, yaw) in enumerate(poses):
            aim(cam, (x, y, z), (x + math.cos(yaw), y + math.sin(yaw), z))
            render_to(out / f"view_{k}_blender.png")
        print(f"CHECK views rendered, {time.time() - start:.0f} s", flush=True)

    planted = sorted(o.name for o in scene.collection.all_objects
                     if o.type == "MESH" and not o.hide_render and o.name not in ground_names and o.dimensions.z > 3.0 and
                     abs(o.matrix_world.translation.z) < 250)
    (out / "blender.json").write_text(json.dumps({
        "scene": name, "made": time.strftime("%Y-%m-%d %H:%M"), "layout_made": layout["made"], "seed": args.seed, "reach": REACH,
        "points": points, "points_note": "x, y, z, ground under it, distance to the nearest geometry within reach (or null), its object",
        "draws_off_ground": off_ground, "trunks": trunks,
        "sweep": {"step": step, "spots": swept, "inside_a_trunk": inside, "unlisted": unlisted[:500], "unlisted_count": len(unlisted)},
        "poses": poses, "view": [VIEW_W, VIEW_H], "tall_mesh_objects": planted, "rendered": not args.no_render,
        "seconds": round(time.time() - start, 1)}, separators=(",", ":")), encoding="utf-8")
    print(f"CHECK wrote {out / 'blender.json'} in {time.time() - start:.0f} s", flush=True)


# ============================== stage 2: Gazebo's view of the copy (WSL) ==============================
def gazebo_stage(scene):
    import signal
    import subprocess
    import threading

    import make_world

    folder = REPO / "sim" / "environments" / scene
    layout = make_world.load_layout(scene)
    seen = json.loads((folder / "check" / "blender.json").read_text(encoding="utf-8"))
    ox, oy, oz = layout["frame"]["offset"]
    poses = [(x - ox, y - oy, z - oz, yaw) for x, y, z, yaw in seen["poses"]]
    record_file = make_world.WORLD.parent / f"scene_{scene}.json"
    built = json.loads(record_file.read_text(encoding="utf-8")) if record_file.exists() else {"min_box": 0.0, "crowns": "slices"}
    make_world.layout_world(scene, min_box=built["min_box"], crowns=built["crowns"], views=poses, view_size=(VIEW_W * 2, VIEW_H * 2))
    world = make_world.WORLD.parent / f"scene_{scene}_views.sdf"
    env = dict(os.environ, GZ_PARTITION="layoutcheck",
               GZ_SIM_RESOURCE_PATH=str(make_world.MODELS) + ":" + os.environ.get("GZ_SIM_RESOURCE_PATH", ""))
    if "--software" in sys.argv:
        env.update(GALLIUM_DRIVER="llvmpipe", LIBGL_ALWAYS_SOFTWARE="1")
    else:                                    # the AMD card, with the Mesa run_sim.sh uses (sim/gazebo/mesa_env.sh)
        words = subprocess.run(["bash", "-c", f'. "{REPO}/sim/gazebo/mesa_env.sh"; printf "%s\\n" "${{MESA_GPU_ENV[@]}}"'],
                               capture_output=True, text=True, check=True).stdout.splitlines()
        env.update(GALLIUM_DRIVER="d3d12", MESA_D3D12_DEFAULT_ADAPTER_NAME="AMD", **dict(w.split("=", 1) for w in words if "=" in w))
    os.environ["GZ_PARTITION"] = "layoutcheck"
    from gz.msgs10.image_pb2 import Image
    from gz.transport13 import Node

    server = subprocess.Popen(["gz", "sim", "-s", "-r", str(world)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    count, done, lock = [0] * len(poses), threading.Event(), threading.Lock()

    def handler(k):
        def on_image(msg):
            with lock:
                count[k] += 1
                if count[k] == 3:                                # the third frame: everything is loaded by then
                    with open(folder / "check" / f"view_{k}_gazebo.ppm", "wb") as f:
                        f.write(b"P6\n%d %d\n255\n" % (msg.width, msg.height))
                        f.write(msg.data)
                if all(c >= 3 for c in count):
                    done.set()
        return on_image

    node = Node()
    try:
        for k in range(len(poses)):
            if not node.subscribe(Image, f"/views/cam{k}", handler(k)):
                raise SystemExit(f"subscribe failed: /views/cam{k}")
        ok = done.wait(600)
    finally:
        server.send_signal(signal.SIGTERM)
        try:
            server.wait(15)
        except subprocess.TimeoutExpired:
            server.kill()
    print(f"gazebo views: frames per camera {count}" + ("" if ok else " (timed out after 600 s)"))
    if not ok:
        raise SystemExit(1)


# ============================== stage 3: score ==============================
def score(scene):
    import numpy as np

    import make_world

    folder = REPO / "sim" / "environments" / scene
    out = folder / "check"
    layout = make_world.load_layout(scene)
    seen = json.loads((out / "blender.json").read_text(encoding="utf-8"))
    if seen["layout_made"] != layout["made"]:
        raise SystemExit("check/blender.json was made from an older layout.json: run stage 1 again")
    record_file = make_world.WORLD.parent / f"scene_{scene}.json"
    built = json.loads(record_file.read_text(encoding="utf-8")) if record_file.exists() else {"margin": 0.0, "min_box": 0.0, "crowns": "slices"}
    drawn, solid = make_world.scene_shapes(layout, scene, built["margin"], built["min_box"], built["crowns"])
    ground = make_world.LayoutGround(layout)
    ox, oy, oz = layout["frame"]["offset"]
    tree_sources = {t["source"] for t in layout["trees"]} | set(layout.get("attached_sources", []))
    report = {"scene": scene, "made": time.strftime("%Y-%m-%d %H:%M"), "layout_made": layout["made"], "world": built,
              "shapes": len(solid), "reach": seen["reach"]}

    # --- points
    n = len(seen["points"])
    miss, miss_drawn, over, by = 0, 0, 0, {}
    n_solid, level = 0, [0, 0]
    ground_diff, no_ground = [], 0
    for x, y, z, g, dist, who in seen["points"]:
        p = (x - ox, y - oy, z - oz)
        in_solid = any(make_world.inside_shape(s, *p) for s in solid)
        in_drawn = any(make_world.inside_shape(s, *p) for s in drawn)
        if dist is not None:
            n_solid += 1
            miss_drawn += not in_drawn
            if not in_solid:
                miss += 1
                kind = "a tree" if who in tree_sources else "ground" if who in layout["ground"]["objects"] else "another thing (" + who.split(".")[0] + ")"
                by[kind] = by.get(kind, 0) + 1
        elif in_solid:
            over += 1
        if 1.5 <= z - g < 2.5:
            level[0] += 1
            level[1] += not in_solid
        h = ground.height(x - ox, y - oy, real_only=True)
        if h is None:
            no_ground += 1
        else:
            ground_diff.append(abs(h + oz - g))
    ground_diff.sort()
    report["points"] = {"count": n, "solid_in_blender": n_solid, "solid_in_blender_free_in_copy": miss,
                        "percent": round(100 * miss / n, 2), "by_what_blender_hit": by,
                        "same_test_against_the_drawn_sizes": miss_drawn, "percent_drawn": round(100 * miss_drawn / n, 2),
                        "free_in_blender_inside_a_collision_shape": over, "percent_over": round(100 * over / n, 2),
                        "points_1.5_to_2.5_m_up": level[0], "of_those_outside_every_collision_shape": level[1],
                        "percent_free_at_flight_height": round(100 * level[1] / max(level[0], 1), 1),
                        "pass": miss / n <= 0.01}
    report["ground"] = {"compared": len(ground_diff), "layout_has_no_ground_there": no_ground,
                        "median": round(ground_diff[len(ground_diff) // 2], 3), "p95": round(ground_diff[int(len(ground_diff) * 0.95)], 3),
                        "worst": round(ground_diff[-1], 3),
                        "pass": ground_diff[len(ground_diff) // 2] < 0.1 and ground_diff[-1] <= 0.3 and no_ground == 0}

    # --- trunks
    found = [t for t in seen["trunks"] if t["offset"] is not None]
    offsets = sorted(t["offset"] for t in found)
    report["trunks"] = {"listed": len(seen["trunks"]), "found_again": len(found), "not_found": [t["tree"] for t in seen["trunks"] if t["offset"] is None][:40],
                        "median_offset": round(offsets[len(offsets) // 2], 3) if offsets else None, "worst_offset": offsets[-1] if offsets else None,
                        "over_0.2": sum(o > 0.2 for o in offsets), "sweep_spots": seen["sweep"]["spots"],
                        "sweep_inside_a_trunk": seen["sweep"]["inside_a_trunk"], "sweep_not_at_a_listed_trunk": seen["sweep"]["unlisted_count"],
                        "trees_listed": len(layout["trees"]),
                        "tall_objects_in_scene_not_listed": sorted(set(seen["tall_mesh_objects"]) - {t["id"] for t in layout["trees"]} - tree_sources
                                                                   - set(layout["box_sources"])),
                        "pass": (bool(offsets) and len(found) == len(seen["trunks"]) and offsets[-1] <= 0.2 and seen["sweep"]["unlisted_count"] == 0)
                        or (not layout["trees"] and not seen["trunks"])}
    if not layout["trees"]:
        report["trunks"]["note"] = "the layout lists no trees (every object was read as boxes), so there are no trunks to find"

    # --- views
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        Image = None
    views = []
    classes = np.load(out / "views_blender.npz")["classes"]
    for k in range(len(seen["poses"])):
        ppm = out / f"view_{k}_gazebo.ppm"
        if not ppm.exists():
            views.append({"pose": seen["poses"][k], "gazebo_frame": None})
            continue
        raw = ppm.read_bytes()
        head = raw.split(b"\n", 3)
        w, h = (int(v) for v in head[1].split())
        frame = np.frombuffer(head[3], dtype=np.uint8).reshape(h, w, 3)
        shape_full = ((frame[..., 0] > 128) | (frame[..., 2] > 128)) & (frame[..., 1] < 128)
        f = w // VIEW_W
        shape = shape_full.reshape(VIEW_H, f, VIEW_W, f).any(axis=(1, 3))
        ground_px = ((frame[..., 1] > 128) & (frame[..., 0] < 128)).reshape(VIEW_H, f, VIEW_W, f).any(axis=(1, 3))
        # a world built without its low boxes (min_box) is scored on its trees; the other listed things are counted apart
        other = classes[k] == 3
        thing = (classes[k] >= 2) if not built["min_box"] else (classes[k] == 2)
        views.append({"pose": seen["poses"][k], "thing_pixels": int(thing.sum()), "shape_pixels": int(shape.sum()),
                      "things_under_a_shape": round(float((thing & shape).sum() / max(thing.sum(), 1)), 4),
                      "shape_pixels_with_no_thing": round(float((shape & ~(classes[k] >= 2)).sum() / max(shape.sum(), 1)), 4),
                      "other_listed_thing_pixels": int(other.sum()),
                      "of_those_under_a_shape": round(float((other & shape).sum() / max(other.sum(), 1)), 4) if other.any() else None,
                      "ground_pixels_blender": int((classes[k] == 1).sum()), "ground_pixels_gazebo": int(ground_px.sum())})
        if Image:
            picture = out / f"view_{k}_blender.png"
            base = Image.open(picture).convert("RGB") if picture.exists() else Image.fromarray(np.stack([thing * 200] * 3, -1).astype(np.uint8)).resize((w, h))
            edge = shape_full ^ (np.roll(shape_full, 1, 0) & np.roll(shape_full, -1, 0) & np.roll(shape_full, 1, 1) & np.roll(shape_full, -1, 1) & shape_full)
            over = np.array(base.resize((w, h)))
            over[shape_full] = (over[shape_full] * 0.75 + np.array([255, 230, 0]) * 0.25).astype(np.uint8)
            over[edge] = (255, 230, 0)
            both = Image.new("RGB", (w * 2 + 6, h), (255, 255, 255))
            both.paste(Image.fromarray(over), (0, 0))
            both.paste(Image.fromarray(frame), (w + 6, 0))
            both.save(out / f"view_{k}_overlay.png")
    scored = [v for v in views if v.get("thing_pixels")]
    report["views"] = {"poses": views, "note": "pixels at half the frame size; a pose with no thing in view is not counted; things are trees, "
                       "plus the other listed things when the world was built with all its boxes",
                       "pass": len(views) == 5 and all("things_under_a_shape" in v for v in views) and all(v["things_under_a_shape"] >= 0.95 for v in scored)}

    # --- top-down pictures with the layout drawn over them
    top = layout.get("topdown")
    if top and Image:
        for file, name in ((top["file"], "top_overlay.png"), (top.get("cut_file"), "cut_overlay.png")):
            if not file or not (folder / file).exists():
                continue
            img = Image.open(folder / file).convert("RGB")
            px = img.size[0] / top["metres"]

            def at(x, y):
                return (img.size[0] / 2 + (x - top["centre"][0]) * px, img.size[1] / 2 - (y - top["centre"][1]) * px)

            def ring(x, y, r, colour, width=2):
                cx, cy = at(x, y)
                draw.ellipse([cx - r * px, cy - r * px, cx + r * px, cy + r * px], outline=colour, width=width)

            draw = ImageDraw.Draw(img)
            sb = layout["search_box"]
            draw.rectangle([at(sb["x"][0], sb["y"][1]), at(sb["x"][1], sb["y"][0])], outline=(255, 255, 255), width=2)
            for tree in layout["trees"]:
                if tree["crown"] and name == "top_overlay.png":
                    ring(tree["crown"]["x"], tree["crown"]["y"], tree["crown"]["radius"], (255, 230, 0))
                for tr in tree["trunks"]:
                    ring(tr["x"], tr["y"], tr["radius"], (255, 40, 40), 2)
                    ring(tr["x"], tr["y"], tr["radius"] + 0.2, (255, 255, 255), 1)
            cx, cy = at(layout["launch"]["x"], layout["launch"]["y"])
            draw.line([cx - 12, cy, cx + 12, cy], fill=(0, 255, 255), width=3)
            draw.line([cx, cy - 12, cx, cy + 12], fill=(0, 255, 255), width=3)
            img.save(out / name)
    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")

    p, g, t = report["points"], report["ground"], report["trunks"]

    def mark(ok):
        return "PASS" if ok else "FAIL"

    print(f"{scene}: {report['shapes']} shapes, collision shapes larger than the drawn ones by {built['margin']} m")
    print(f"  points   {mark(p['pass'])}  {p['solid_in_blender_free_in_copy']} of {p['count']} solid in Blender but free in the copy "
          f"({p['percent']}%; limit 1%); by what Blender hit: {p['by_what_blender_hit']}; against the drawn sizes {p['percent_drawn']}%; "
          f"free in Blender but inside a collision shape {p['percent_over']}%; {p['percent_free_at_flight_height']}% of the points "
          f"1.5 to 2.5 m up are outside every collision shape")
    print(f"  ground   {mark(g['pass'])}  median {g['median']} m, 95th percentile {g['p95']} m, worst {g['worst']} m over {g['compared']} points "
          f"({g['layout_has_no_ground_there']} where the layout has no ground)")
    print(f"  trunks   {mark(t['pass'])}  {t['found_again']} of {t['listed']} found again, median offset {t['median_offset']} m, worst "
          f"{t['worst_offset']} m, {t['over_0.2']} over 0.2 m; sweep: {t['sweep_inside_a_trunk']} spots inside a trunk, "
          f"{t['sweep_not_at_a_listed_trunk']} not at a listed trunk; tall objects not listed: {t['tall_objects_in_scene_not_listed']}")
    print(f"  views    {mark(report['views']['pass'])}  {'trees' if built['min_box'] else 'things'} under a shape: "
          f"{[v.get('things_under_a_shape') for v in views]} (pixels {[v.get('thing_pixels') for v in views]}); other listed things "
          f"(boxes) under a shape: {[v.get('of_those_under_a_shape') for v in views]} (pixels {[v.get('other_listed_thing_pixels') for v in views]})")
    print(f"  wrote {out / 'report.json'}")


if __name__ == "__main__":
    if bpy is not None and bpy.data.filepath:
        blender_stage()
    elif "--gazebo" in sys.argv:
        gazebo_stage([a for a in sys.argv[1:] if not a.startswith("--")][0])
    else:
        score([a for a in sys.argv[1:] if not a.startswith("--")][0])
