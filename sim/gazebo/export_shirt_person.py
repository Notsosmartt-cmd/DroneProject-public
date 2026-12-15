"""MPFB people as Gazebo walking figures (docs/SIM_PLAN.md phase 10, step 7): the shirt wearer and a few others built
the way the renders build them (sim/shirt_render/people.py), each exported as a skinned COLLADA figure with a looping
walk and a standing idle, into sim/gazebo/models/<model>/.

    # Windows (Git Bash), from the repo; Blender on the processor, one job at a time
    "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --disable-autoexec \
        --python sim/gazebo/export_shirt_person.py -- --figure shirt [--size 1024] [--triangles 12000]

Two stages in one command. Stage 1 runs in Blender 5.3 (MPFB 2 lives there): build the person, join it into one mesh,
thin it to --triangles, bake every material's colour (no light) into one --size image, drop the face, finger and toe
bones (weights to the nearest kept bone, at most 4 bones a vertex), add a root bone 1 m above the feet, key the walk and
the idle, and write glTF. Stage 2 is started from stage 1 in Blender 4.2 (Blender 5 has no COLLADA export): read each
glTF, write meshes/walk.dae and meshes/stand.dae, model.config, model.sdf and figure.json (height and width, for
tools/actor_truth.py and tools/truth_bridge.py).

The figure is laid out like Gazebo's stock actor: the root bone ("actor_root") at the origin, 1 m above the feet, the
body facing +x. So a waypoint 1 m above the ground (as make_world.py writes them) stands it on the ground. The walk
is a Bandai Namco motion-capture loop (sim/shirt_render/out/motion_clips.json, played by Person.mocap) with its forward
travel kept on the root bone along +x, scaled to this body's leg length, so Gazebo's interpolate_x plays the legs in
step with the path. The idle is a slow sway between two nearby standing poses (out/mocap_poses.json).

Figures (FIGURES below): shirt (the target: the owner's shirt with the photo textures, plain khaki trousers, the
people.py spec the camera-grid renders use) and others in the renders' roles: lookalike (the same cloth and shade
without the print, "blue_long_exact"), blue (a plain blue short-sleeved top, "blue_short"), red (another colour,
"color"), printlook (the same cloth with another white print, "print_long"). Output folders: actor_shirt,
actor_mpfb_lookalike, actor_mpfb_blue, actor_mpfb_red, actor_mpfb_print. Intermediate glTF in
<model>/build/ (git-ignored). Starts from Blender's empty start-up scene; no scene file is opened or saved.
"""
import argparse
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import bpy

REPO = Path(__file__).resolve().parents[2]
BLENDER_42 = Path(r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe")
MODELS = REPO / "sim" / "gazebo" / "models"
CLIPS = REPO / "sim" / "shirt_render" / "out" / "motion_clips.json"
POSES = REPO / "sim" / "shirt_render" / "out" / "mocap_poses.json"
ROOT_UP = 1.0                         # the root bone sits this far above the feet (Gazebo's stock actor: hips about 1 m)
KEEP_UNDER = {"head": False, "wrist": False, "foot": False}   # bones below these are merged into them

# name: (model folder, Person spec without the asset paths, trousers, restyle role, restyle keywords)
# Bodies, colours and trousers are drawn from people.py's renders (env_video.py / env_render.py CAST, SKIN, HAIR,
# LEGS, BLUES, TROUSERS); fixed here so every export of a figure is the same.
FIGURES = {
    "shirt": ("actor_shirt",
              {"height": 1.70, "gender": 0.5, "top": "target", "sleeves": "long", "skin": (150, 108, 84),
               "hair": (22, 17, 14), "legs": (77, 72, 64), "shoes": (30, 30, 34)},
              "elvs_male_trouser", "target", {"shirt": (1.0, 1.0, 0.5)}),
    "lookalike": ("actor_mpfb_lookalike",
                  {"height": 1.78, "gender": 1.0, "weight": 0.5, "top": (128, 130, 134), "sleeves": "long",
                   "skin": (196, 150, 124), "hair": (46, 30, 22), "legs": (30, 32, 38), "shoes": (35, 36, 40)},
                  "punkduck_male_classic_jeans", "blue_long_exact", {"shirt": (1.05, 0.95, 0.5)}),
    # print look-alike (problem S14, 2026-12-11): the same blue cloth with another white print, the look-alike the
    # classifiers accept most often (role print_long, make_other_print.py's first print)
    "printlook": ("actor_mpfb_print",
                  {"height": 1.75, "gender": 1.0, "weight": 0.55, "top": (128, 130, 134), "sleeves": "long",
                   "skin": (180, 136, 110), "hair": (40, 28, 20), "legs": (32, 34, 40), "shoes": (35, 36, 40)},
                  "punkduck_male_classic_jeans", "print_long", {"shirt": (1.0, 1.0, 0.5)}),
    "blue": ("actor_mpfb_blue",
             {"height": 1.76, "gender": 1.0, "weight": 0.5, "top": (128, 130, 134), "sleeves": "short",
              "skin": (222, 182, 160), "hair": (112, 76, 44), "legs": (110, 112, 116), "shoes": (35, 36, 40)},
             "mindfront_male_trousers_1", "color", {"top": (45, 90, 185), "grain": 0.8}),
    "red": ("actor_mpfb_red",
            {"height": 1.80, "gender": 1.0, "weight": 0.65, "top": (128, 130, 134), "sleeves": "long",
             "skin": (104, 70, 52), "hair": (22, 17, 14), "legs": (52, 58, 46), "shoes": (35, 36, 40)},
            "cortu_cargo_pants", "color", {"top": (150, 34, 36), "grain": 0.8}),
}

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--figure", choices=sorted(FIGURES), default="shirt")
ap.add_argument("--size", type=int, default=1024, help="baked colour image, pixels a side")
ap.add_argument("--triangles", type=int, default=12000, help="thin the joined mesh to about this many triangles")
ap.add_argument("--clip", default="dataset-2_walk_normal_018", help="walk clip in motion_clips.json (66-frame loop)")
ap.add_argument("--idle-s", type=float, default=4.0, help="length of the standing idle loop, seconds")
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--stage", choices=("build", "dae"), default="build" if bpy.app.version[0] >= 5 else "dae")
ap.add_argument("--no-dae", action="store_true", help="stage 1 only")
args = ap.parse_args(argv)
MODEL = FIGURES[args.figure][0]
OUT = MODELS / MODEL
BUILD = OUT / "build"
start = time.time()


def log(msg):
    print(f"FIGURE [{time.time() - start:6.1f} s] {msg}", flush=True)


def select_only(objs, active=None):
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = active or objs[0]


# =====================================================================================================================
def stage_build():
    from mathutils import Matrix, Vector
    sys.path.insert(0, str(REPO / "sim" / "shirt_render"))
    import people
    from people import Person
    random.seed(1)
    BUILD.mkdir(parents=True, exist_ok=True)
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    scene = bpy.context.scene
    mpfb_data = Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
    _model, spec, trousers, role, look = FIGURES[args.figure]
    spec = dict(spec, pants_asset=mpfb_data / "clothes" / trousers / f"{trousers}.mhclo")
    person = Person(args.figure, spec)
    person.show(True)
    person.restyle(role, **look)
    log(f"built {args.figure} (people.HEAD_LEVEL={people.HEAD_LEVEL}): "
        f"{[(o.name, len(o.data.polygons)) for o in person.objects if o.type == 'MESH']}")
    rig = person.rig
    meshes = [o for o in person.objects if o.type == "MESH" and not o.hide_render]
    for o in [o for o in person.objects if o.type == "MESH" and o.hide_render]:
        bpy.data.objects.remove(o, do_unlink=True)

    # ---------- rest pose, transforms applied: armature space = metres, body facing -y ----------
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion, pb.location = (1, 0, 0, 0), (0, 0, 0)
    bpy.context.view_layer.update()
    select_only([rig] + meshes, rig)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in meshes:
        if o.data.shape_keys:
            select_only([o])
            bpy.ops.object.shape_key_remove(all=True, apply_mix=True)

    # ---------- one mesh ----------
    body = person.under if person.under in meshes else meshes[0]
    select_only(meshes, body)
    bpy.ops.object.join()
    fig = body
    fig.name = f"{args.figure}_figure"
    for m in list(fig.modifiers):
        if m.type != "ARMATURE":
            fig.modifiers.remove(m)
    before = sum(len(p.vertices) - 2 for p in fig.data.polygons)
    if before > args.triangles:
        dec = fig.modifiers.new("thin", "DECIMATE")
        dec.ratio = args.triangles / before
        select_only([fig])
        while fig.modifiers[0] != dec:
            bpy.ops.object.modifier_move_up(modifier=dec.name)
        bpy.ops.object.modifier_apply(modifier=dec.name)
    after = sum(len(p.vertices) - 2 for p in fig.data.polygons)
    log(f"joined {len(meshes)} meshes: {before} -> {after} triangles, {len(fig.data.vertices)} vertices")

    # ---------- bake colour into one image through a new UV map ----------
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 2
    scene.render.threads_mode, scene.render.threads = "FIXED", args.threads
    scene.render.bake.use_pass_direct = scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    render_uv = next((u for u in fig.data.uv_layers if u.active_render), None)
    bake_uv = fig.data.uv_layers.new(name="bake")
    fig.data.uv_layers.active = bake_uv
    if render_uv:
        render_uv.active_render = True             # the materials keep reading their own map; the bake writes into "bake"
    select_only([fig])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    img = bpy.data.images.new(f"{MODEL}_colour", args.size, args.size)
    for slot in fig.material_slots:
        mat = slot.material
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = img
        for n in mat.node_tree.nodes:
            n.select = False
        node.select = True
        mat.node_tree.nodes.active = node
    t = time.time()
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_clear=True, margin=6)
    img.filepath_raw, img.file_format = str(BUILD / f"{img.name}.png"), "PNG"
    img.save()
    plain = bpy.data.materials.new(f"{MODEL}_baked")
    plain.use_nodes = True
    bsdf = next(n for n in plain.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tex = plain.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    plain.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    fig.data.materials.clear()
    fig.data.materials.append(plain)
    for u in [u for u in fig.data.uv_layers if u.name != "bake"]:
        fig.data.uv_layers.remove(u)
    fig.data.uv_layers["bake"].active = fig.data.uv_layers["bake"].active_render = True
    log(f"baked colour into {img.name}.png ({args.size} px) in {time.time() - t:.1f} s")

    # ---------- fewer bones: face, fingers and toes merged into head, wrists and feet ----------
    bones = rig.data.bones
    keep = set()
    for b in bones:
        anc = b.parent
        dropped = False
        while anc is not None:
            if anc.name.split(".")[0] in KEEP_UNDER:
                dropped = True
                break
            anc = anc.parent
        if not dropped:
            keep.add(b.name)

    def kept(name):
        b = bones[name]
        while b.name not in keep:
            b = b.parent
        return b.name

    groups = {g.index: g.name for g in fig.vertex_groups}
    for name in keep:
        if name not in fig.vertex_groups:
            fig.vertex_groups.new(name=name)
    vg = fig.vertex_groups
    for v in fig.data.vertices:
        acc = {}
        for g in v.groups:
            gname = groups[g.group]
            if gname in bones and g.weight > 0:
                k = kept(gname)
                acc[k] = acc.get(k, 0.0) + g.weight
        top = sorted(acc.items(), key=lambda kv: -kv[1])[:4]
        total = sum(w for _k, w in top) or 1.0
        for g in list(v.groups):
            vg[groups[g.group]].remove([v.index])
        for k, w in top:
            vg[k].add([v.index], w / total, "REPLACE")
    for g in [g for g in fig.vertex_groups if g.name not in keep]:
        fig.vertex_groups.remove(g)
    # ---------- the root bone: 1 m above the feet, parent of the rig's roots ----------
    dg = bpy.context.evaluated_depsgraph_get()
    low = min(v.co.z for v in fig.evaluated_get(dg).data.vertices)
    select_only([rig])
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    for name in [b.name for b in eb if b.name not in keep]:
        eb.remove(eb[name])
    tops = [b for b in eb if b.parent is None]
    root = eb.new("actor_root")
    root.head, root.tail = (0, 0, low + ROOT_UP), (0, 0, low + ROOT_UP + 0.15)
    root.use_deform = True
    for b in tops:
        b.parent = root
        b.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    fig.vertex_groups.new(name="actor_root")
    for b in rig.data.bones:
        b.use_deform = True
    select_only([rig, fig], rig)
    rig.location = (0, 0, -(low + ROOT_UP))
    bpy.context.view_layer.update()
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    rig.name = MODEL
    rig.data.name = MODEL
    rest = rig.data.bones
    leg_m = (rest["upperleg01.L"].head_local - rest["foot.L"].head_local).length
    height = max(v.co.z for v in fig.data.vertices) - min(v.co.z for v in fig.data.vertices)
    log(f"{len(rest)} bones kept; leg {leg_m:.3f} m, height {height:.3f} m, feet at "
        f"{min(v.co.z for v in fig.data.vertices):.3f}")

    # ---------- poses: clip points turned to face +x (Person.mocap turns the hips onto them) ----------
    clips = json.loads(CLIPS.read_text())
    joints = clips["joints"]
    J = {n: i for i, n in enumerate(joints)}

    def turn(points):                     # clip facing -y -> facing +x: (x, y, z) -> (-y, x, z)
        return [(-p[1], p[0], p[2]) for p in points]

    feet_idx = [v.index for v in fig.data.vertices
                if any(g.weight > 0.3 and fig.vertex_groups[g.group].name.startswith("foot") for g in v.groups)]
    pbs = rig.pose.bones
    rootpb = pbs["actor_root"]
    rootpb.rotation_mode = "QUATERNION"

    def lowest_foot():
        bpy.context.view_layer.update()
        ev = fig.evaluated_get(bpy.context.evaluated_depsgraph_get())
        return min(ev.data.vertices[i].co.z for i in feet_idx)

    def key(frame):
        for pb in pbs:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)

    widths = []

    def measure():
        ev = fig.evaluated_get(bpy.context.evaluated_depsgraph_get())
        ys = [v.co.y for v in ev.data.vertices]
        widths.append(max(ys) - min(ys))

    def new_action():
        if rig.animation_data:
            rig.animation_data.action = None
        rig.animation_data_clear()

    def name_action(name):
        act = rig.animation_data.action
        act.name = name
        for other in [a for a in bpy.data.actions if a != act]:
            bpy.data.actions.remove(other)

    scene.render.fps = 30
    gltf_kw = dict(export_format="GLTF_SEPARATE", use_selection=True, export_animations=True, export_skins=True,
                   export_apply=False, export_yup=True, export_def_bones=True, export_force_sampling=True,
                   export_frame_range=True, export_animation_mode="ACTIVE_ACTIONS", export_image_format="AUTO",
                   export_morph=False)

    # walk: the clip's loop window, forward travel on the root along +x (scaled to this body's legs)
    clip = next(c for c in clips["walk"] if c["name"] == args.clip)
    frames, prog, loop = clip["frames"], clip["progress"], clip["loop"]
    n = len(frames) - loop
    clip_leg = sum(math.dist(f[J["UpperLeg_L"]], f[J["Foot_L"]]) for f in frames) / len(frames)
    scale = leg_m / clip_leg
    hips = [turn([frames[loop + k][J["Hips"]]])[0] for k in range(n)]
    mean_x, mean_y = sum(h[0] for h in hips) / n, sum(h[1] for h in hips) / n
    stride = clip["loop_gain"] * scale
    new_action()
    for k in range(n + 1):
        f = loop + (k % n)
        person.mocap(turn(frames[f]), joints)
        x = (prog[f] - prog[loop] if k < n else clip["loop_gain"]) * scale + (hips[k % n][0] - mean_x) * scale
        y = (hips[k % n][1] - mean_y) * scale
        rest_rot = rest["actor_root"].matrix_local.to_3x3()
        rootpb.location = rest_rot.inverted() @ Vector((x, y, 0.0))
        z = -ROOT_UP - lowest_foot()
        rootpb.location = rest_rot.inverted() @ Vector((x, y, z))
        key(k + 1)
        if k % 6 == 0:
            measure()
    name_action("walk")
    scene.frame_start, scene.frame_end = 1, n + 1
    scene.frame_set(1)
    select_only([rig, fig], rig)
    bpy.ops.export_scene.gltf(filepath=str(BUILD / "walk.gltf"), **gltf_kw)
    log(f"walk: {args.clip}, {n} frames a loop ({n / 30:.2f} s), {stride:.3f} m a loop (clip {clip['loop_gain']} m x "
        f"leg scale {scale:.3f}), {stride / (n / 30):.2f} m/s as captured")

    # idle: sway between two nearby standing poses of the same style as the grid renders' (env_grid.py STAND)
    lib = json.loads(POSES.read_text())
    stands = [p for p in lib["poses"] if p["kind"] == "stand" and p["clip"].split("_")[2] == "normal"]
    a = stands[0]

    def gap(p, q):
        return sum(math.dist(u, v) for u, v in zip(p["p"], q["p"])) / len(p["p"])

    b = min((p for p in stands if gap(p, a) > 0.015), key=lambda p: gap(p, a))
    m = int(round(args.idle_s * 30))
    new_action()
    for k in range(m + 1):
        s = 0.5 - 0.5 * math.cos(2 * math.pi * k / m)
        pts = [tuple(u[i] + s * (v[i] - u[i]) for i in range(3)) for u, v in zip(a["p"], b["p"])]
        person.mocap(turn(pts), lib["joints"])
        rootpb.location = (0, 0, 0)
        z = -ROOT_UP - lowest_foot()
        rootpb.location = rest["actor_root"].matrix_local.to_3x3().inverted() @ Vector((0, 0, z))
        key(k + 1)
    name_action("stand")
    scene.frame_start, scene.frame_end = 1, m + 1
    scene.frame_set(1)
    select_only([rig, fig], rig)
    bpy.ops.export_scene.gltf(filepath=str(BUILD / "stand.gltf"), **gltf_kw)
    log(f"stand: {a['clip']}@{a['frame']} <-> {b['clip']}@{b['frame']} (mean joint gap {gap(a, b):.3f} m), "
        f"{m} frames")
    info = {"model": MODEL, "figure": args.figure, "role": role, "look": {k: list(v) if isinstance(v, tuple) else v for k, v in look.items()},
            "spec": {k: (list(v) if isinstance(v, tuple) else v) for k, v in spec.items() if k != "pants_asset"},
            "trousers": trousers, "height_m": round(height, 3), "width_m": round(max(widths), 3), "leg_m": round(leg_m, 3),
            "root_above_feet_m": ROOT_UP, "triangles": after, "texture_px": args.size, "bones": len(rest),
            "walk": {"clip": args.clip, "frames": n, "loop_m": round(stride, 3)},
            "stand": {"poses": [f"{a['clip']}@{a['frame']}", f"{b['clip']}@{b['frame']}"], "seconds": args.idle_s},
            "made": time.strftime("%Y-%m-%d %H:%M"), "script": "sim/gazebo/export_shirt_person.py"}
    (BUILD / "figure.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    log(f"stage 1 done: {BUILD}")
    if not args.no_dae:
        cmd = [str(BLENDER_42), "-b", "--disable-autoexec", "--factory-startup", "--python", __file__, "--",
               "--figure", args.figure, "--stage", "dae"]
        log("stage 2: " + " ".join(cmd))
        env = {k: v for k, v in os.environ.items() if k != "OCIO"}     # Blender 5.3's colour config is too new for 4.2
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        for line in (r.stdout + r.stderr).splitlines():
            if line.startswith("FIGURE") or "rror" in line:
                print("  " + line, flush=True)
        if r.returncode != 0:
            sys.exit(f"stage 2 failed ({r.returncode})")


# =====================================================================================================================
def stage_dae():
    meshes = OUT / "meshes"
    meshes.mkdir(parents=True, exist_ok=True)
    info = json.loads((BUILD / "figure.json").read_text())
    for png in BUILD.glob("*.png"):
        shutil.copyfile(png, meshes / png.name)
    for kind in ("walk", "stand"):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.render.fps = 30                             # before the import: glTF keys are in seconds
        bpy.ops.import_scene.gltf(filepath=str(BUILD / f"{kind}.gltf"))
        arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        mesh = next(o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers))
        for o in [o for o in bpy.data.objects if o.type == "MESH" and o != mesh]:
            bpy.data.objects.remove(o, do_unlink=True)        # the importer's bone-shape sphere
        arm.name = MODEL                                  # the same joint names in both files
        acts = list(bpy.data.actions)
        if arm.animation_data and arm.animation_data.action is None and acts:
            arm.animation_data.action = acts[0]
        act = arm.animation_data.action
        scene.frame_start, scene.frame_end = int(act.frame_range[0]), int(act.frame_range[1])
        scene.frame_set(scene.frame_start)
        log(f"{kind}: imported {[(o.name, o.type, tuple(round(v, 3) for v in o.matrix_world.to_translation()), tuple(round(v, 3) for v in o.matrix_world.to_euler()), tuple(round(v, 3) for v in o.matrix_world.to_scale())) for o in bpy.data.objects]}, "
            f"actions {[(a.name, tuple(a.frame_range)) for a in acts]}")
        for o in bpy.data.objects:                     # identity object transforms: the joints carry everything
            o.select_set(o.type in ("ARMATURE", "MESH"))
        bpy.context.view_layer.objects.active = arm
        for img in bpy.data.images:
            if img.source == "FILE":
                img.filepath = str(meshes / Path(img.filepath).name)
        for o in bpy.data.objects:
            o.select_set(o in (arm, mesh))
        dae = meshes / f"{kind}.dae"
        # keep_flat_curves: Person.mocap swings spine04, spine02, neck02 and neck03 onto the same line as the bone above
        # them, which leaves each with a constant bend relative to its parent. Without this flag the exporter drops every
        # bone whose pose does not change over the action (22 of 39), Gazebo falls back to their rest matrices and the
        # walking figure leans forward about 33 degrees (found 2026-12-09; tools/figure_pose_check.py measures it).
        bpy.ops.wm.collada_export(filepath=str(dae), selected=True, include_armatures=True, include_animations=True,
                                  include_all_actions=False, export_animation_type_selection="sample", sampling_rate=1,
                                  keep_keyframes=False, keep_flat_curves=True, apply_modifiers=False, deform_bones_only=True,
                                  use_texture_copies=False, export_global_forward_selection="Y",
                                  export_global_up_selection="Z", triangulate=True, limit_precision=True)
        text = dae.read_text(encoding="utf-8")
        # keep_flat_curves also writes a constant (identity) animation for the armature object itself, first in the
        # file. Gazebo then takes that node as the skeleton's root for interpolate_x, the walk loop's forward travel on
        # actor_root is no longer taken out, and the figure runs up to 1.5 m ahead of or behind its scripted path
        # (seen 2026-12-09 17:40 against tools/actor_truth.py). Drop that one block.
        text, n_obj = re.subn(rf'\s*<animation id="{MODEL}_Animation_{MODEL}_transform"[^>]*>.*?</animation>', "",
                              text, count=1, flags=re.S)
        log(f"{kind}: removed {n_obj} armature-object animation")
        # texture paths: just the file name, next to the .dae
        for png in BUILD.glob("*.png"):
            text = text.replace(str(meshes / png.name).replace("\\", "/"), png.name)
            text = text.replace(str(meshes / png.name), png.name)
            text = text.replace("file:///" + png.name, png.name).replace("file://" + png.name, png.name)
        dae.write_text(text, encoding="utf-8", newline="\n")
        log(f"wrote {dae} ({dae.stat().st_size / 1e6:.1f} MB)")
    shutil.copyfile(BUILD / "figure.json", OUT / "figure.json")
    note = {"shirt": "the owner's shirt (photo textures), khaki trousers"}.get(info["figure"], f"role {info['role']}")
    (OUT / "model.config").write_text(f"""<?xml version="1.0"?>
<model>
  <name>{MODEL}</name>
  <version>1.0</version>
  <sdf version="1.9">model.sdf</sdf>
  <description>MPFB person ({note}) built by sim/gazebo/export_shirt_person.py --figure {info['figure']} from
    sim/shirt_render/people.py; walk: Bandai Namco Research motion dataset clip {info['walk']['clip']}.</description>
</model>
""", encoding="utf-8", newline="\n")
    (OUT / "model.sdf").write_text(f"""<?xml version="1.0"?>
<sdf version="1.9">
  <!-- Reference only: make_world.py writes each actor into the world itself (skin walk.dae, animations walking and
       standing). A waypoint 1 m above the ground stands the figure on the ground, as for Gazebo's stock actor. -->
  <actor name="{MODEL}">
    <skin><filename>model://{MODEL}/meshes/walk.dae</filename><scale>1.0</scale></skin>
    <animation name="walking"><filename>model://{MODEL}/meshes/walk.dae</filename><interpolate_x>true</interpolate_x></animation>
    <animation name="standing"><filename>model://{MODEL}/meshes/stand.dae</filename></animation>
    <script><loop>true</loop><auto_start>true</auto_start>
      <trajectory id="0" type="walking">
        <waypoint><time>0</time><pose>0 0 1 0 0 0</pose></waypoint>
        <waypoint><time>4</time><pose>4 0 1 0 0 0</pose></waypoint>
      </trajectory>
      <trajectory id="1" type="standing">
        <waypoint><time>0</time><pose>4 0 1 0 0 0</pose></waypoint>
        <waypoint><time>4</time><pose>4 0 1 0 0 3.1416</pose></waypoint>
      </trajectory>
    </script>
  </actor>
</sdf>
""", encoding="utf-8", newline="\n")
    log(f"stage 2 done: {OUT}")


if args.stage == "build":
    stage_build()
else:
    stage_dae()
