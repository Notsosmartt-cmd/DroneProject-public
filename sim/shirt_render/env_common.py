"""Shared helpers for putting people into a downloaded environment scene."""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

DOWN = Vector((0, 0, -1))


def match_render():
    """Make the viewport, which ray casts see, hold what the render holds. Changes memory only, never the file.

    Several downloaded scenes show fewer trees or grass in the viewport (an "Is Viewport" node),
    which would let a person be labelled visible while a rendered tree hides them."""
    changed = 0
    for group in bpy.data.node_groups:
        for node in [n for n in group.nodes if n.bl_idname == "GeometryNodeIsViewport"]:
            constant = group.nodes.new("FunctionNodeInputBool")
            constant.boolean = False
            for link in list(node.outputs[0].links):
                group.links.new(constant.outputs[0], link.to_socket)
            group.nodes.remove(node)
            changed += 1
    for obj in bpy.data.objects:
        obj.hide_viewport = obj.hide_render
        for mod in obj.modifiers:
            mod.show_viewport = mod.show_render
            if mod.type in ("SUBSURF", "MULTIRES"):
                mod.levels = mod.render_levels
        for system in obj.particle_systems:
            system.settings.display_percentage = 100
            system.settings.child_percent = system.settings.rendered_child_count
    for collection in bpy.data.collections:
        collection.hide_viewport = collection.hide_render
    bpy.context.view_layer.update()
    return changed


def daylight(azimuth, elevation, strength=0.6, sun_energy=3.5):
    """Replace a scene's own sky with a plain daytime sky and a sun (for scenes saved at dusk)."""
    scene = bpy.context.scene
    world = bpy.data.worlds.get("test_sky")
    if world is None:
        world = bpy.data.worlds.new("test_sky")
        world.use_nodes = True
        scene.world = world
        sun = bpy.data.objects.new("test_sun", bpy.data.lights.new("test_sun", "SUN"))
        scene.collection.objects.link(sun)
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.45, 0.65, 1.0, 1.0)
    background.inputs["Strength"].default_value = strength
    sun = bpy.data.objects["test_sun"]
    sun.data.energy, sun.data.color = sun_energy, (1.0, 0.96, 0.9)
    sun.rotation_euler = (math.radians(90 - elevation), 0, math.radians(azimuth))


def person_mask(path):
    """Render only what shows of the people, as an alpha mask; the surroundings cut holes in it.

    Used to check ray-cast labels against the render itself."""
    scene = bpy.context.scene
    held, hidden = [], []
    for obj in bpy.data.objects:
        if obj.get("person") is not None or obj.type in ("CAMERA", "LIGHT"):
            continue
        if volume_only(obj) and not obj.hide_render:
            obj.hide_render = True
            hidden.append(obj)
        elif not obj.is_holdout:
            obj.is_holdout = True
            held.append(obj)
    samples, denoise = scene.cycles.samples, scene.cycles.use_denoising
    scene.cycles.samples, scene.cycles.use_denoising = 4, False
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    render_to(path)
    image = bpy.data.images.load(str(path))
    width, height = image.size
    pixels = np.empty(width * height * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    scene.cycles.samples, scene.cycles.use_denoising = samples, denoise
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = "RGB"
    for obj in held:
        obj.is_holdout = False
    for obj in hidden:
        obj.hide_render = False
    return pixels.reshape(height, width, 4)[::-1, :, 3] > 0.5


def volume_only(obj, cache={}):
    """Fog and mist boxes: nothing to stand on and nothing that blocks a view."""
    if obj.name not in cache:
        mats = [s.material for s in obj.material_slots if s.material and s.material.node_tree]
        outs = [n for m in mats for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output]
        cache[obj.name] = bool(outs) and all(o.inputs["Volume"].is_linked and not o.inputs["Surface"].is_linked for o in outs)
    return cache[obj.name]


def cast(origin, direction, distance=1e4):
    """First solid, rendered surface along a ray: (point, normal, object) or None."""
    scene = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    origin, direction = Vector(origin), Vector(direction).normalized()
    left = distance
    for _ in range(40):
        hit, point, normal, _, obj, _ = scene.ray_cast(dg, origin, direction, distance=left)
        if not hit:
            return None
        original = obj.original
        if not (original.hide_render or volume_only(original)):
            return point, normal, original
        left -= (point - origin).length + 0.002
        origin = point + direction * 0.002
        if left <= 0:
            return None
    return None


def surfaces_below(x, y, top, depth=12):
    """All surfaces under (x, y) from the top downwards."""
    found, z = [], top
    for _ in range(depth):
        hit = cast((x, y, z), DOWN)
        if not hit:
            break
        found.append(hit)
        z = hit[0].z - 0.01
    return found


def setup_cycles(samples, width, height):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    # SHIRT_RENDER_DEVICE (added 2026-12-09): OPTIX (default, the RTX 5060 Ti) or HIP (the RX 6700 XT), so extra render
    # processes can run on the second card (docs/RENDER_SPEED_PLAN.md step 4). The device used is printed and recorded.
    device = os.environ.get("SHIRT_RENDER_DEVICE", "OPTIX").upper()
    prefs.compute_device_type = device
    if hasattr(prefs, "use_hiprt"):                  # AMD hardware ray tracing (experimental), with SHIRT_HIPRT=1
        prefs.use_hiprt = device == "HIP" and os.environ.get("SHIRT_HIPRT") == "1"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == device
    used = [d.name for d in prefs.devices if d.use]
    if not used:
        raise RuntimeError(f"no {device} device found for Cycles")
    print("RENDER DEVICE", device, used, "hiprt", getattr(prefs, "use_hiprt", None), "denoiser", getattr(scene.cycles, "denoiser", "?"), flush=True)
    scene["render_device"] = f"{device}{' + HIP-RT' if getattr(prefs, 'use_hiprt', False) and device == 'HIP' else ''}: {', '.join(used)}"
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.denoising_use_gpu = True
    scene.render.use_persistent_data = True
    scene.render.use_compositing = False
    scene.render.use_sequencer = False
    scene.render.use_border = False
    scene.render.use_motion_blur = False
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False


def new_camera(name, fov_degrees=66.0):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    cam.data.angle = math.radians(fov_degrees)
    cam.data.clip_end = 2000.0
    bpy.context.scene.collection.objects.link(cam)
    return cam


def aim(cam, position, target):
    cam.location = Vector(position)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()


def render_to(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def auto_expose(path, target=0.40, rounds=2):
    """Camera auto-exposure stand-in: a quick quarter-size preview (8 samples) is metered, centre-weighted, and the
    view exposure is set so mean display brightness comes near `target` (0.40 is about the real window video's median
    brightness, 101 of 255). Returns the exposure in stops. Clamped to -3..+5 stops."""
    scene = bpy.context.scene
    keep = scene.render.resolution_percentage, scene.cycles.samples, scene.cycles.use_denoising
    scene.render.resolution_percentage, scene.cycles.samples, scene.cycles.use_denoising = 25, 8, False
    for _ in range(rounds):
        render_to(path)
        image = bpy.data.images.load(str(path))
        w, h = image.size
        px = np.empty(w * h * 4, dtype=np.float32)
        image.pixels.foreach_get(px)
        bpy.data.images.remove(image)
        rgb = px.reshape(h, w, 4)[..., :3]
        luma = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        weight = np.ones_like(luma)
        weight[h // 4:3 * h // 4, w // 4:3 * w // 4] = 3.0
        mean = float((luma * weight).sum() / weight.sum())
        step = math.log2(target / max(mean, 1e-3)) * 2.2          # display brightness goes roughly as light^(1/2.2)
        scene.view_settings.exposure = float(np.clip(scene.view_settings.exposure + step, -3.0, 5.0))
        if abs(step) < 0.15:
            break
    scene.render.resolution_percentage, scene.cycles.samples, scene.cycles.use_denoising = keep
    return round(scene.view_settings.exposure, 2)


# ---------- identification pass: who is where, which pixels are print-bearing cloth, which are print ----------
ID_STEP = 20                                  # person k is drawn with red level (k + 1) * ID_STEP (8-bit, display)


def _srgb_to_linear(d):
    return d / 12.92 if d <= 0.04045 else ((d + 0.055) / 1.055) ** 2.4


def _code_material(name, red, area, print_image=None, print_on=0.0):
    """Flat emission: R = person code, G = print-bearing area flag, B = print (white print on the shirt texture)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    for n in list(nodes):
        nodes.remove(n)
    out, emit, comb = nodes.new("ShaderNodeOutputMaterial"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeCombineColor")
    comb.inputs[0].default_value, comb.inputs[1].default_value, comb.inputs[2].default_value = red, area, 0.0
    if print_image is not None and print_on > 0:
        uv, tex, bw, rng = (nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeTexImage", "ShaderNodeRGBToBW", "ShaderNodeMapRange"))
        tex.image = print_image
        links.new(uv.outputs["UV"], tex.inputs["Vector"])
        links.new(tex.outputs["Color"], bw.inputs["Color"])
        links.new(bw.outputs["Val"], rng.inputs["Value"])
        rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = 0.25, 0.35   # white print vs blue cloth (linear)
        rng.clamp = True
        links.new(rng.outputs["Result"], comb.inputs[2])
    emit.inputs["Strength"].default_value = 1.0
    links.new(comb.outputs["Color"], emit.inputs["Color"])
    links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def id_pass(shown, path, textures):
    """Render the identification pass for the people shown and decode it.

    shown: list of (code, person) with code 0..11; the person's role decides whether its print counts.
    Returns (ids, area, printed): ids is an int map (-1 = no person), area and printed boolean maps."""
    scene = bpy.context.scene
    keep = {"samples": scene.cycles.samples, "denoise": scene.cycles.use_denoising, "filter": scene.cycles.filter_width,
            "adaptive": scene.cycles.use_adaptive_sampling, "view": scene.view_settings.view_transform,
            "look": scene.view_settings.look, "exposure": scene.view_settings.exposure, "gamma": scene.view_settings.gamma,
            "dither": scene.render.dither_intensity}
    held, hidden, swapped, made = [], [], [], []
    persons = {p.name for _, p in shown}
    for obj in bpy.data.objects:
        if obj.type in ("CAMERA", "LIGHT") or obj.get("person") in persons:
            continue
        if obj.get("person") is not None:                     # people not in this still are hidden already
            continue
        if volume_only(obj) and not obj.hide_render:
            obj.hide_render = True
            hidden.append(obj)
        elif not obj.is_holdout:
            obj.is_holdout = True
            held.append(obj)
    images = {}
    for code, person in shown:
        red = _srgb_to_linear((code + 1) * ID_STEP / 255)
        body = _code_material(f"_id_{person.name}_body", red, 0.0)
        made.append(body)
        # print channel: the shirt's print for the target; with person.wouldbe (version 3.2 look-alikes) where the shirt's
        # print would be on that person's top, so the label can ask whether a print could have been read there
        is_target = 1.0 if (person.is_target or getattr(person, "wouldbe", False)) else 0.0
        for obj in person.objects:
            if obj.type != "MESH":
                continue
            old = list(obj.data.materials)
            swapped.append((obj, old))
            if obj == person.top:
                new = []
                for slot, area in (("torso_front", 1.0), ("torso_back", 0.0), ("sleeve_L", 1.0), ("sleeve_R", 1.0)):
                    if slot not in images:
                        images[slot] = bpy.data.images.load(str(textures / f"{slot}.png"), check_existing=True)
                    m = _code_material(f"_id_{person.name}_{slot}", red, area, images[slot], is_target if area else 0.0)
                    made.append(m)
                    new.append(m)
            else:
                new = [body] * max(1, len(old))
            # Replace slot by slot. materials.clear() would reset every face to slot 0, which put the front panel (and
            # its heart print) on the whole shirt and broke trousers, in this pass and in every render after it
            # (found 2026-12-04; version 3 batches calib and a were rendered with that fault).
            for k, m in enumerate(new):
                if k < len(obj.data.materials):
                    obj.data.materials[k] = m
                else:
                    obj.data.materials.append(m)
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.filter_width = 1, False, 0.01
    scene.cycles.use_adaptive_sampling = False
    scene.view_settings.view_transform, scene.view_settings.look = "Standard", "None"
    scene.view_settings.exposure, scene.view_settings.gamma = 0.0, 1.0
    scene.render.dither_intensity = 0.0
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    try:
        render_to(path)
    finally:
        for obj, old in swapped:
            for k, m in enumerate(old):
                obj.data.materials[k] = m
            while len(obj.data.materials) > len(old):          # a slot added for an object that had none
                obj.data.materials.pop(index=len(obj.data.materials) - 1)
        for m in made:
            bpy.data.materials.remove(m)
        for obj in held:
            obj.is_holdout = False
        for obj in hidden:
            obj.hide_render = False
        scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.filter_width = keep["samples"], keep["denoise"], keep["filter"]
        scene.cycles.use_adaptive_sampling = keep["adaptive"]
        scene.view_settings.view_transform, scene.view_settings.look = keep["view"], keep["look"]
        scene.view_settings.exposure, scene.view_settings.gamma = keep["exposure"], keep["gamma"]
        scene.render.dither_intensity = keep["dither"]
        scene.render.film_transparent = False
        scene.render.image_settings.color_mode = "RGB"
    return decode_id(path)


def decode_id(path):
    image = bpy.data.images.load(str(path))
    w, h = image.size
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    bpy.data.images.remove(image)
    px = (px.reshape(h, w, 4)[::-1] * 255 + 0.5).astype(np.int32)
    k = np.rint(px[..., 0] / ID_STEP).astype(np.int32) - 1
    ids = np.where((px[..., 3] > 127) & (np.abs(px[..., 0] - (k + 1) * ID_STEP) <= 4) & (k >= 0), k, -1)
    return ids, (px[..., 1] > 127) & (ids >= 0), (px[..., 2] > 127) & (ids >= 0)
