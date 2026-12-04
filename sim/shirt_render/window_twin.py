"""A rough copy of the 2026-12-03 window footage: the target shirt alone on a lawn, filmed from a window.

    blender --background --python window_twin.py -- --out twin/real --scenes 80 --seed 7
    (set SHIRT_TEXTURES to pick the shirt textures; the same seed gives the same scenes)

Approximates IMG_2415 (side yard): grass, a white rail fence, a white house wall, trees casting shade, early
afternoon December sun (about 32 degrees up, an estimate for the latitude), camera 4-5 m up looking down, portrait
1080 x 1920 with a 22 degree horizontal view and the camera 9-12 m back (estimate: the phone zoomed about 2x;
a first try at 44 degrees and 2-4 m looked down far more steeply than the real footage). One person wears the
target shirt: walking, standing or arms out, facing any way.
Optional --hair and --pants put MPFB pack assets on the person, and --mocap poses it from the Bandai Namco
library built by mocap_poses.py (walk or turn for "walk", a standing frame for "stand" and under "arms out").
Writes raw/*.png and meta.json with the view of the
shirt (front, side, back) worked out from the heading and the camera position.
The hazy glass of IMG_2416 is added afterwards by twin_score.py, not rendered.
"""
import argparse
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from people import Person, linear, material  # noqa: E402

args = argparse.ArgumentParser()
args.add_argument("--out", default="twin/run")
args.add_argument("--scenes", type=int, default=80)
args.add_argument("--seed", type=int, default=7)
args.add_argument("--samples", type=int, default=32)
args.add_argument("--hair", help="MPFB hair asset name, e.g. punkduck_alpha7_curly (default: the plain scalp cap)")
args.add_argument("--pants", help="MPFB trousers asset name, e.g. elvs_male_trouser (default: tight legs)")
args.add_argument("--legs", default="150,140,124", help="trouser / legs colour R,G,B (sRGB 0-255)")
args.add_argument("--sky", default="lamp", help="lamp (sun lamp + flat sky), sunny or overcast (a Poly Haven sky picked per "
                  "scene), or one Poly Haven sky id")
args.add_argument("--ground", default="noise", help="noise (two-colour noise), lawn (a Poly Haven ground texture picked per scene, "
                  "tinted to the real lawn), or one texture id")
args.add_argument("--sun-az", default="150,210", help="sun azimuth range in degrees (0 = sun toward -Y, behind the camera; "
                  "270 = camera's left); the same random draw is spread over this range")
args.add_argument("--styles", default="all", help="motion styles to use, comma-separated (e.g. normal,feminine,masculine,"
                  "masculinity: relaxed walking; 'active' and 'youthful' swing the arms high), or all")
args.add_argument("--save-blend", help="build the first scene, save it as this .blend for viewing in Blender, and stop")
args.add_argument("--mocap", help="pose library from mocap_poses.py (default: the scripted walk)")
args = args.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
random.seed(args.seed)
picker = random.Random(args.seed + 1)          # pose choices on their own stream, so scenes match runs without --mocap
AZ = tuple(float(x) for x in args.sun_az.split(","))

OUT = HERE / args.out
RAW = OUT / "raw"
RAW.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920

bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene
MPFB_DATA = Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
LEGS = tuple(int(c) for c in args.legs.split(","))
spec = {"height": 1.70, "gender": 0.5, "top": (128, 130, 134), "sleeves": "long",
        "skin": (150, 108, 84), "hair": (22, 17, 14), "legs": LEGS, "shoes": (30, 30, 34)}
if args.hair:
    spec["hair_asset"] = MPFB_DATA / "hair" / args.hair / f"{args.hair}.mhclo"
if args.pants:
    spec["pants_asset"] = MPFB_DATA / "clothes" / args.pants / f"{args.pants}.mhclo"
person = Person("t", spec)
library = json.loads(Path(args.mocap).read_text()) if args.mocap else None
STYLES = None if args.styles == "all" else set(args.styles.split(","))
by_kind = {k: [p for p in library["poses"] if p["kind"] == k and (STYLES is None or p["clip"].split("_")[2] in STYLES)]
           for k in ("walk", "turn", "stand")} if library else {}
person.restyle("target", shirt=(1.0, 1.0, 0.5), skin=(150, 108, 84), hair=(22, 17, 14), legs=LEGS, shoes=(30, 30, 34))

# ground: lawn
POLYHAVEN = HERE.parent / "environments" / "polyhaven"
# Poly Haven ground textures: size of one tile (m), and a tint taking the texture's median colour to the real lawn's
# (IMG_2415 grass after the fitted camera: hue 88, saturation 51%, brightness 34%; the textures are drier, hue 34-44)
GROUND = {"forrest_ground_01": 2.0, "grass_ground": 2.51, "leafy_grass": 2.0, "sparse_grass": 2.0, "brown_mud_leaves_01": 1.3}
LAWNS = ["forrest_ground_01", "grass_ground", "leafy_grass"]
from sky_common import GROUND_LIGHT, LIGHT, SKIES, rotation_for  # noqa: E402  (shared with env_test.py, env_grid.py)
SUNNY = LIGHT["low_sun"]                                     # sun 27-34 degrees up, like the December afternoon footage
OVERCAST = LIGHT["overcast"]
looks = random.Random(args.seed + 2)                   # sky and ground choices on their own stream: scenes stay the same

bpy.ops.mesh.primitive_plane_add(size=200)
ground = bpy.context.object


def noise_lawn():
    gmat = material("lawn", (80, 120, 40))
    nodes, links = gmat.node_tree.nodes, gmat.node_tree.links
    geo, noise, ramp = nodes.new("ShaderNodeNewGeometry"), nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeValToRGB")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 9.0, 14.0
    links.new(geo.outputs["Position"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*linear((44, 78, 22)), 1), (*linear((118, 150, 60)), 1)
    return gmat, None


def texture_lawn(tex):
    """Poly Haven PBR ground: colour (tinted), roughness, normal and height (as bump), with large soft patches so the
    2 m tiles do not repeat visibly. Returns the material and its tint node (hue, saturation, value inputs)."""
    folder = POLYHAVEN / "textures" / tex
    mat = bpy.data.materials.new(f"ground_{tex}")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    coord, mapping = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1 / GROUND[tex],) * 3
    links.new(coord.outputs["Object"], mapping.inputs["Vector"])

    def image(kind, colour):
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(folder / f"{tex}_{kind}_2k.jpg"), check_existing=True)
        if not colour:
            node.image.colorspace_settings.name = "Non-Color"
        links.new(mapping.outputs["Vector"], node.inputs["Vector"])
        return node

    diff, rough, nor, disp = image("diff", True), image("rough", False), image("nor_gl", False), image("disp", False)
    tint = nodes.new("ShaderNodeHueSaturation")
    links.new(diff.outputs["Color"], tint.inputs["Color"])
    patches, mix = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeMix")
    patches.inputs["Scale"].default_value = 0.25
    links.new(coord.outputs["Object"], patches.inputs["Vector"])
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    sockets = {x.identifier: x for x in mix.inputs}
    sockets["Factor_Float"].default_value = 0.35
    links.new(tint.outputs["Color"], sockets["A_Color"])
    links.new(patches.outputs["Color"], sockets["B_Color"])
    links.new(next(o for o in mix.outputs if o.identifier == "Result_Color"), bsdf.inputs["Base Color"])
    links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    nmap, bump = nodes.new("ShaderNodeNormalMap"), nodes.new("ShaderNodeBump")
    links.new(nor.outputs["Color"], nmap.inputs["Color"])
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.4, 0.01
    links.new(disp.outputs["Color"], bump.inputs["Height"])
    links.new(nmap.outputs["Normal"], bump.inputs["Normal"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat, (tint, mapping)


# hue shift, saturation and brightness per texture, set with light_check.py against IMG_2415 (2026-12-04): the real
# lawn is a deep green, about as dark on camera as the navy shirt
TINT = {"forrest_ground_01": (0.62, 1.5, 0.23), "grass_ground": (0.63, 1.6, 0.32), "leafy_grass": (0.635, 1.5, 0.22),
        "sparse_grass": (0.63, 1.1, 1.0), "brown_mud_leaves_01": (0.5, 1.0, 0.9)}
if args.ground == "noise":
    lawns = {"noise": noise_lawn()}
else:
    lawns = {t: texture_lawn(t) for t in (LAWNS if args.ground == "lawn" else [args.ground])}
    for t, (mat, (tint, _)) in lawns.items():
        tint.inputs["Hue"].default_value, tint.inputs["Saturation"].default_value, tint.inputs["Value"].default_value = TINT[t]
ground.data.materials.append(next(iter(lawns.values()))[0])

white = material("white_paint", (215, 214, 208), rough=0.6)
def box(size, loc, rot=0.0, mat=white):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.scale, o.location, o.rotation_euler = size, loc, (0, 0, rot)
    o.data.materials.append(mat)
    return o

# white three-rail fence along a slanted line behind the person, and a house wall beyond it
fence = []
for k in range(9):
    x = -8 + 2 * k
    fence.append(box((0.12, 0.12, 1.3), (x, 3.0 + 0.25 * x, 0.65)))
    for z in (0.35, 0.7, 1.05):
        fence.append(box((2.0, 0.04, 0.12), (x + 1, 3.0 + 0.25 * (x + 1), z), math.atan(0.25)))
siding = material("siding", (226, 226, 222), rough=0.7)
wall = box((14, 0.3, 6), (2, 7.5, 3), math.atan(0.25), siding)
# trees out of view that cast shade on the lawn
leaf = material("leaf", (52, 78, 34), rough=1.0)
crowns = []
for k in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=2.2)
    crowns.append(bpy.context.object)
    crowns[-1].data.materials.append(leaf)

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
scene.collection.objects.link(sun)
scene.world = bpy.data.worlds.new("sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes["Background"]
if args.sky != "lamp":                                 # a Poly Haven sky lights the scene; its own sun casts the shadows
    wn, wl = scene.world.node_tree.nodes, scene.world.node_tree.links
    env, env_map, env_coord = wn.new("ShaderNodeTexEnvironment"), wn.new("ShaderNodeMapping"), wn.new("ShaderNodeTexCoord")
    wl.new(env_coord.outputs["Generated"], env_map.inputs["Vector"])
    wl.new(env_map.outputs["Vector"], env.inputs["Vector"])
    wl.new(env.outputs["Color"], sky.inputs["Color"])
    sky_pool = SUNNY if args.sky == "sunny" else OVERCAST if args.sky == "overcast" else [args.sky]
    sky_images = {k: bpy.data.images.load(str(POLYHAVEN / "hdris" / f"{k}_4k.hdr"), check_existing=True) for k in sky_pool}
    sun.hide_render = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.sensor_fit = "HORIZONTAL"
cam.data.angle = math.radians(22)
scene.collection.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
scene.cycles.device = "GPU"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.denoising_use_gpu = True
scene.render.use_persistent_data = True
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = W, H


def arms_out(p, raise_deg):
    """Arms raised sideways from the rest A-pose; about 40 degrees brings them level (checked by eye in a render)."""
    for side, sign in (("L", 1), ("R", -1)):
        p._turn(f"upperarm01.{side}", Matrix.Rotation(math.radians(-sign * raise_deg), 3, "Y"))
        p._turn(f"lowerarm01.{side}", Matrix.Rotation(math.radians(-6), 3, "X"))


meta = []
for i in range(args.scenes):
    # light: early-afternoon December sun, some haze in the sky
    elevation, draw = random.uniform(28, 36), random.uniform(150, 210)
    azimuth = AZ[0] + (draw - 150) / 60 * (AZ[1] - AZ[0])
    sun.rotation_euler = Euler((math.radians(90 - elevation), 0, math.radians(azimuth)))
    sun.data.energy, sun.data.color, sun.data.angle = random.uniform(3.0, 4.2), (1.0, 0.95, 0.88), math.radians(0.6)
    sky.inputs["Color"].default_value = (*random.choice([(0.45, 0.62, 1.0), (0.55, 0.66, 0.9)]), 1)
    sky.inputs["Strength"].default_value = random.uniform(0.45, 0.8)
    sky_name = ground_name = None
    if args.sky != "lamp":
        sky_name = looks.choice(sky_pool)
        light, sun_el, sun_u = SKIES[sky_name]
        env.image = sky_images[sky_name]
        sky.inputs["Strength"].default_value = GROUND_LIGHT / light
        env_map.inputs["Rotation"].default_value = (0, 0, rotation_for(sun_u, azimuth))    # the sky's sun at the chosen azimuth
        elevation = sun_el
    if args.ground != "noise":
        ground_name = looks.choice(list(lawns))
        mat, (_, mapping) = lawns[ground_name]
        ground.data.materials[0] = mat
        mapping.inputs["Location"].default_value = (looks.uniform(0, 10), looks.uniform(0, 10), 0)
        mapping.inputs["Rotation"].default_value = (0, 0, looks.uniform(0, 2 * math.pi))
    for c in crowns:                                   # high and to the sides, never round the camera
        c.location = (random.choice([-1, 1]) * random.uniform(4, 10), random.uniform(-12, 2), random.uniform(6, 9))
    pose = random.choices(["walk", "stand", "arms_out"], [0.55, 0.25, 0.20])[0]
    clip = None
    step = (random.random(), random.uniform(0.75, 1.1)) if pose == "walk" else None   # drawn either way: same scenes
    if library:                                        # motion capture: walking or turning, else standing
        kind = picker.choice(["walk", "turn"]) if pose == "walk" else "stand"
        chosen = picker.choice(by_kind[kind])
        person.mocap(chosen["p"], library["joints"])
        clip = f'{chosen["clip"]}@{chosen["frame"]}'
    elif pose == "walk":
        person.walk(*step)
    else:
        person.walk(0.0, 0.0)
    if pose == "arms_out":
        arms_out(person, random.uniform(32, 48))
    spot = (random.uniform(-1.5, 1.5), random.uniform(-0.5, 1.5))
    heading = random.uniform(-180, 180)
    person.stand_on_ground(spot, heading)
    height, back_off = random.uniform(4.0, 5.0), random.uniform(9.0, 12.0)
    cam.location = Vector((spot[0] + random.uniform(-3.0, 3.0), spot[1] - back_off, height))
    aim = Vector((spot[0] + random.uniform(-0.3, 0.3), spot[1] + random.uniform(-0.2, 0.4), random.uniform(0.5, 1.0)))
    cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
    # which side of the shirt faces the camera: 0 = front, 180 = back
    facing = Vector((math.sin(math.radians(heading)), -math.cos(math.radians(heading)), 0))
    to_cam = Vector((cam.location.x - spot[0], cam.location.y - spot[1], 0)).normalized()
    angle = math.degrees(facing.angle(to_cam))
    view = "front" if angle < 60 else "back" if angle > 120 else "side"
    if args.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.save_blend).resolve()))
        print("SAVED", args.save_blend)
        break
    stem = f"twin_{i:04d}"
    scene.render.filepath = str(RAW / f"{stem}.png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    meta.append({"file": stem, "pose": pose, "heading": round(heading, 1), "view_angle": round(angle, 1), "view": view,
                 "camera_height_m": round(height, 2), "distance_m": round((cam.location - Vector((*spot, 1.0))).length, 2),
                 "sun_elevation": round(elevation, 1), "sun_azimuth": round(azimuth, 1), "sky": sky_name, "ground": ground_name,
                 "mocap": clip, "seconds": round(time.time() - t, 2)})
    print("TWIN", i, view, pose, meta[-1]["seconds"], flush=True)
(OUT / "meta.json").write_text(json.dumps({"width": W, "height": H, "seed": args.seed, "hair": args.hair, "pants": args.pants, "legs": LEGS, "sky": args.sky, "ground": args.ground, "sun_az": AZ,
                                          "mocap": args.mocap, "styles": args.styles, "images": meta}, indent=1))
print("DONE")
