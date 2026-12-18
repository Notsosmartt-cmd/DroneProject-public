"""Version 3 data generator: people in a downloaded scene, rendered from drone viewpoints into one batch of a data pool.

    blender --background --disable-autoexec ../environments/<name>/scene.blend --python env_render.py -- \
        --batch synthetic_data/v3_2026-12-04_evidence_labels/batches/a --stills 200 --seed 101

Writes <batch>/frames/<scene>/still_NNNN.png (the render), id_NNNN.png (identification pass) and meta.json. Never
writes outside its own batch folder (docs/DATA_POOLS.md). Crops and three-way labels are made afterwards by
prepare_v3.py from the identification pass, by the rule in pool.json.

Per still (2026-12-04 design, docs/DATA_QUALITY_SPEC.md):
- scene mix: 18% without the target, 12% the target alone, otherwise 2-6 people including the target;
- cast: ten built MPFB bodies (heights 1.58-1.85 m, both sexes, three builds, two short-sleeved), each with MPFB
  trousers and short hair or the plain cap (no long hair), skin, hair and trouser colours drawn per still;
- roles: the target on a random long-sleeve body; the others the same cloth without print, plain blue long sleeves,
  navy, blue short sleeves or another colour; every top is cut from the same cloth (no fabric shortcut);
- poses: relaxed motion capture (normal, feminine, masculine styles), half facing away from the camera;
- light: a Poly Haven sky by light kind (sun, low sun, overcast), training skies for training scenes and the held-out
  skies for test-only scenes, with camera auto-exposure; AgX view transform;
- camera: 66 degrees, 1536 x 864, 4-18 m from the group, 3-8 m above it;
- split, fixed at render time: test-only scenes are "test"; in training scenes every tenth still is "val".
Version 3.1 options (each changes the generator, so they belong to a version of their own): --no-target 0.25, --weather mix
(weather.py: haze, fog, rain, snow, dawn and dusk, high sun, with their own random stream so a seed gives the same scene in
any weather) and --camera (motion blur, sensor noise, JPEG). The identification pass replaces materials slot by slot
(fixed 2026-12-04; check_id_pass.py).
"""
import argparse
import colorsys
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from env_common import (DOWN, aim, auto_expose, cast, id_pass, match_render, new_camera, render_to,  # noqa: E402
                        setup_cycles, surfaces_below)
from env_compose import COMPOSE  # noqa: E402
from env_compose_v32 import COMPOSE_V32  # noqa: E402
from env_compose_v33 import COMPOSE_V33  # noqa: E402
import accessories  # noqa: E402
import poses as body_states  # noqa: E402
COMPOSE = {**COMPOSE, **COMPOSE_V32, **COMPOSE_V33}
from env_scenes import SCENES  # noqa: E402
from people import TEXTURES, Person  # noqa: E402
from sky_common import Sky, kind_of, pool  # noqa: E402
from render_speed import cull, expose_and_save, thin_grass  # noqa: E402
import camera_model  # noqa: E402
from viewpoints import Flown, Grid, GridV35  # noqa: E402

args = argparse.ArgumentParser()
args.add_argument("--batch", required=True, help="batch folder of a version pool, e.g. synthetic_data/v3_.../batches/a")
args.add_argument("--stills", type=int, default=100)
args.add_argument("--start", type=int, default=0, help="first still number (to extend a batch's scene without overwriting)")
args.add_argument("--seed", type=int, default=101)
args.add_argument("--samples", type=int, default=32)
args.add_argument("--lights", default="sun,low_sun,overcast")
args.add_argument("--styles", default="normal,feminine,masculine,masculinity")
args.add_argument("--weather", default="none", help="none (version 3), mix (weather.KINDS weights) or one kind, e.g. fog; anything but none changes the generator, so it belongs to a new version")
args.add_argument("--no-target", type=float, default=0.18, help="share of stills without the target (version 3: 0.18; 3.1: 0.25); the target alone is the next 0.12")
args.add_argument("--cpu", action="store_true", help="render on the processor instead of the graphics card (for crash tests)")
args.add_argument("--no-persistent", action="store_true", help="render without Cycles persistent data (same images; avoids crashes when weather adds and deletes objects and nodes between renders)")
args.add_argument("--camera", action="store_true", help="bake camera effects (motion blur, sensor noise, JPEG) into stills; changes the generator like --weather")
# render speed options (render_speed.py; version 3.2 on): each changes the images a little, so it belongs to a new version
args.add_argument("--grass", default="1.0", help="share of grass blades and tufts kept (render_speed.thin_grass); 1 = all; lo,hi = drawn per run")
args.add_argument("--cull", type=float, default=0.0, help="Cycles camera culling margin for scattered grass (render_speed.cull); 0 = off")
args.add_argument("--cull-keep", type=float, default=4.0, help="with --cull: grass within this many metres of the camera is never culled")
args.add_argument("--expose-once", action="store_true", help="exposure from the image's own render instead of two previews (render_speed.expose_and_save)")
args.add_argument("--expose-target", type=float, default=0.40, help="centre-weighted mean display brightness the exposure aims at")
# version 3.2 content options (vision track steps 4 and 7-11); --v32 turns all of them on with the speed options
args.add_argument("--v32", action="store_true", help="every version 3.2 option: --grid --camera-model --wouldbe --roles v32 --backlight 0.2 "
                  "--expose-range 0.32,0.48 --fog-colour above_trees --res 1344x1008 --grass 0.3 --cull 0.1 --expose-once")
args.add_argument("--grid", action="store_true", help="camera distance, height and the target's facing from the viewpoint grid (viewpoints.py)")
args.add_argument("--camera-model", action="store_true", help="the AI Camera's lens range and camera effects (camera_model.py) instead of --camera")
args.add_argument("--wouldbe", action="store_true", help="identification pass draws where the print would be on blue and navy look-alikes")
args.add_argument("--roles", default="v3", help="v3 or v32 (adds print_long, more navy)")
args.add_argument("--backlight", type=float, default=0.0, help="share of stills with the sun behind the group as seen from the camera")
args.add_argument("--expose-range", default="", help="lo,hi: exposure target drawn per still from this range instead of --expose-target")
args.add_argument("--fog-colour", default="horizon", help="horizon (3.1) or above_trees (3.2)")
args.add_argument("--res", default="1536x864", help="render size, WIDTHxHEIGHT (3.2: 1344x1008, the AI Camera's 4:3)")
args.add_argument("--scene", default="", help="a composed place (env_scenes.py entry with a 'file') in place of the file's own scene")
args.add_argument("--v33", action="store_true", help="every version 3.2 option plus --states 0.25 --wear 0.35 --bodies and the "
                  "people.py sleeve fixes (texture rows seam to cuff, fitted widening)")
args.add_argument("--v34", action="store_true", help="every version 3.3 option plus the level head (people.HEAD_LEVEL)")
args.add_argument("--v35", action="store_true", help="every version 3.4 option plus version 3.5's (agreed 2026-12-10, rows 1-5 and 7-14 "
                  "of its MANIFEST): --near --flown 0.5 --cutoff 0.15 --sun-weight 0.5 --snow 0.16 --states 0.35 --target-states 0.3 "
                  "--roles v35 --prints 4")
args.add_argument("--near", action="store_true", help="the viewpoint grid with the near band, 1.5-4 m (viewpoints.GridV35; C13)")
args.add_argument("--flown", type=float, default=0.0, help="share of stills whose camera place comes from flown_v35.json (C5)")
args.add_argument("--cutoff", type=float, default=0.0, help="share of stills aimed so the lead person is cut by the picture's edge (C19)")
args.add_argument("--sun-weight", type=float, default=0.0, help="weight of direct sun among the lights (0: version 3.2's 0.35; C16)")
args.add_argument("--snow", type=float, default=0.0, help="weight of snow in --weather mix (0: weather.KINDS's 0.07; C18)")
args.add_argument("--target-states", type=float, default=0.0, help="share of targets posed crouched, bending, sitting or kneeling (C20); "
                  "others keep --states")
args.add_argument("--prints", type=int, default=1, help="how many other prints the print look-alike draws from (make_other_print.py; C22)")
args.add_argument("--states", type=float, default=0.0, help="share of people posed crouched, bending, sitting or kneeling (poses.py)")
args.add_argument("--wear", type=float, default=0.0, help="share of people wearing a cap or beanie and/or carrying a bag (accessories.py)")
args.add_argument("--bodies", action="store_true", help="draw the cast's height, weight, age, muscle, proportions and mix per process")
args.add_argument("--val-every", type=int, default=10, help="in training scenes every Nth still is val (0: none)")
args.add_argument("--split-all", default="", help="val: every still of a training scene is val (a validation batch of its own)")
args.add_argument("--static-casts", action="store_true", help="the camera-spot search casts against one BVH built per process (raycast_bvh.py)")
# ---- version 3.6 (approved by the owner 2026-12-15; wiki plan page data-version-3-6): every option draws from its own stream (stream()), so
# with them off a seed gives exactly the still it gave before
args.add_argument("--v36", action="store_true", help="every version 3.5 option plus version 3.6's: --portrait 12 --lead-roles target:1,print_long:1,"
                  "blue_long_exact:1 --beside 0.25 --cover 0.30, and the look, exposure and folds its paired stills chose (V36_LOOK)")
args.add_argument("--portrait", type=int, default=0, help="N: every second block of N stills is tall, 1008x1344 and 49-55 degrees across (row 6, C24)")
args.add_argument("--lead-roles", default="", help="role:weight,...: in near stills, who the lead person is (row 3, C22); no target then when it is not the target")
args.add_argument("--near-share", type=float, default=-1.0, help="share of stills with a camera place under 4 m (rows 3 and 4; -1: as the grid and the flown table give)")
args.add_argument("--beside", type=float, default=0.0, help="share of the target's stills with a second person close in front of or beside them (row 8, C10)")
args.add_argument("--cover", type=float, default=0.0, help="share of stills with a solid thing in front of one person, any of them alike (row 9, C19)")
args.add_argument("--look", default="", help="AgX look, e.g. 'AgX - Medium High Contrast'; a,b draws one per still (row 7, C25)")
args.add_argument("--fold-mm", default="", help="depth of the cloth's folds in mm, lo,hi drawn per process (row 7; 5.5 until version 3.5)")
args.add_argument("--fold-shade-mm", default="", help="depth of folds shaded in the cloth, mm, lo,hi drawn per process (row 7)")
args.add_argument("--cloth", default="", help="value lo,hi,saturation lo,hi of the shirt's cloth, the target's and both same-cloth look-alikes' alike (row 7)")
args.add_argument("--cover-kind", default="", help="one prop only (paired stills)")
args.add_argument("--cover-want", default="0.10,0.60", help="lo,hi: share of the person's points the prop should hide")
args.add_argument("--no-beside-person", action="store_true", help="paired stills: draw the second person's place, then leave them where they were")
args.add_argument("--jobs", default="", help="job:cards,...: one job a still, dealt from a shuffled deck (version 3.6.2; wiki plan page data-version-process). core: the wearer "
                  "upright, nothing worn, front or side, 4 m or farther, nothing in front, nobody placed beside; close, back, beside, cover, pose: core with that one thing changed; version 3.7: plain (core from every side, a third from behind) "
                  "and follow (the close follow's own view: 1.5-3.5 m behind the wearer, who walks away)")
# ---- version 3.7 (approved by the owner 2026-12-18; wiki plan page data-version-3-7): own streams again, off it changes nothing
args.add_argument("--v37", action="store_true", help="version 3.6's options with --jobs, plus --strangers v37 and the brighter cloth its paired stills chose (V37_LOOK)")
args.add_argument("--cloth-gain", default="", help="lo,hi: the same cloth brighter than --cloth can make it, drawn per person and still, look-alikes alike (row 7, C25)")
args.add_argument("--cloth-most", type=float, default=0.0, help="the most --cloth's value times --cloth-gain may come to; over it, drawn again between 2.0 and this")
args.add_argument("--strangers", default="", help="v37: other people's tops as real ones are, half dark, few blue (row 4, C28); empty: the --roles mix and colours")
args.add_argument("--lead-fixed", action="store_true", help="paired stills: --lead-roles also for the follow job")
args.add_argument("--more-strangers", type=int, default=0, help="this many more people in every plain still that holds a group (row 4); every still without --jobs")
args = args.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
# row 7, from the paired stills of 2026-12-15 (runs/pairs_v3.6, r7_a to r7_j): the look and exposure lift the contrast, the cloth's own
# value and saturation bring it to the real shirt's range; under 0.7 of saturation it turned grey-purple to the eye
V36_LOOK = {"look": "None,AgX - Medium High Contrast", "expose": "0.38,0.55", "fold_shade": "6,16", "cloth": "1.35,1.95,0.72,0.95"}
# row 7, from the paired stills of 2026-12-18 (runs/pairs_v3.7): this gain lifts the cloth by 8 points of brightness (3.6.2 stood at 37%, the real
# shirt at 44%); deeper folds did not widen its light-to-dark range (21 to 19%). The calibration batch: over 2.8 in all the cloth gets paler, not brighter
V37_LOOK = {"cloth": V36_LOOK["cloth"], "fold_shade": "10,20", "cloth_gain": "1.0,1.9", "cloth_most": 2.8}
if args.v37:
    if not args.jobs:
        raise SystemExit("--v37 needs --jobs")
    args.strangers = args.strangers or "v37"
    args.cloth, args.fold_shade_mm = args.cloth or V37_LOOK["cloth"], args.fold_shade_mm or V37_LOOK["fold_shade"]
    args.cloth_gain = args.cloth_gain or V37_LOOK["cloth_gain"]
    args.cloth_most = args.cloth_most or V37_LOOK["cloth_most"]
    args.more_strangers = args.more_strangers or 1
if args.jobs:
    args.v36 = True
if args.jobs:                          # close stills: the wearer leads seven in ten
    args.lead_roles = args.lead_roles or "target:0.70,print_long:0.15,blue_long_exact:0.15"
if args.v36:
    args.v35 = True
    args.portrait = args.portrait or 12
    args.lead_roles = args.lead_roles or "target:1,print_long:1,blue_long_exact:1"
    args.beside, args.cover = args.beside or 0.25, args.cover or 0.30
    args.look, args.fold_shade_mm, args.cloth = args.look or V36_LOOK["look"], args.fold_shade_mm or V36_LOOK["fold_shade"], args.cloth or V36_LOOK["cloth"]
if args.v35:
    args.v34, args.near = True, True
    args.flown = args.flown or 0.5
    args.cutoff = args.cutoff or 0.15
    args.sun_weight = args.sun_weight or 0.5
    args.snow = args.snow or 0.16
    args.states = args.states or 0.35
    args.target_states = args.target_states or 0.3
    args.prints = 4 if args.prints == 1 else args.prints
grass_range = [float(v) for v in str(args.grass).split(",")]
args.grass = random.Random(args.seed + args.start + 15485863).uniform(*grass_range) if len(grass_range) == 2 else grass_range[0]
if args.v34:
    args.v33 = True
if args.v33:
    args.v32, args.bodies = True, True
    args.states = args.states or 0.25
    args.wear = args.wear or 0.35
if args.v32:
    args.grid = args.camera_model = args.wouldbe = args.expose_once = args.static_casts = True
    asked_range = args.expose_range or (V36_LOOK["expose"] if args.v36 else "")
    args.roles, args.backlight, args.expose_range, args.fog_colour, args.res = ("v35" if args.v35 else "v32"), 0.2, "0.32,0.48", "above_trees", "1344x1008"
    args.expose_range = asked_range if (args.v36 or args.look) and asked_range else args.expose_range
    if args.grass == 1.0:
        args.grass = random.Random(args.seed + args.start + 15485863).uniform(0.3, 0.6)
    args.cull = 0.1 if args.cull == 0.0 else args.cull
if args.jobs:                          # version 3.2's own balance of people, light and weather again (finding 213)
    args.roles, args.sun_weight, args.snow = "v32", 0.0, 0.0

import people as _people_module  # noqa: E402
import raycast_bvh as _raycast_module  # noqa: E402
_raycast_module.REPEAT_SHAPE = "stack" if args.v33 else "box"
_people_module.HEAD_LEVEL = bool(args.v34)
_people_module.OTHER_PRINT_VARIANTS = max(1, args.prints)
if args.fold_mm:
    _lo, _hi = (float(v) for v in (args.fold_mm.split(",") * 2)[:2])
    _people_module.FOLD_M = random.Random(args.seed + args.start + 3600011).uniform(_lo, _hi) / 1000
if args.fold_shade_mm:
    _lo, _hi = (float(v) for v in (args.fold_shade_mm.split(",") * 2)[:2])
    _people_module.FOLD_SHADE_M = random.Random(args.seed + args.start + 3600029).uniform(_lo, _hi) / 1000
CLOTH_GAIN = [float(v) for v in args.cloth_gain.split(",")] if args.cloth_gain else None
_people_module.CLOTH_GAIN = bool(CLOTH_GAIN)
CLOTH = [float(v) for v in args.cloth.split(",")] if args.cloth else None
if args.snow:
    import weather as _weather_module
    _weather_module.KINDS["snow"] = args.snow
import env_compose_v32 as _compose32_module  # noqa: E402
_compose32_module.WOODLAND_FIT = bool(args.v33)
if not args.v33:
    _people_module.SLEEVE_UV = "arm"
    _people_module.SLEEVE_GROW_FROM, _people_module.SLEEVE_GROW_TO, _people_module.SLEEVE_CUFF_IN = 0.08, 0.28, 0.016
NAME = args.scene or Path(bpy.data.filepath).parent.name
CFG = SCENES[NAME]
BATCH = (HERE / args.batch).resolve() if not Path(args.batch).is_absolute() else Path(args.batch)
OUT = BATCH / "frames" / NAME
OUT.mkdir(parents=True, exist_ok=True)
META = OUT / "meta.json"
# Several processes may render one scene at once (render_queue.py, each a range of still numbers): each keeps its own
# records in meta_part_<start>.json and rewrites meta.json as the union of every part and the old meta.json.
PART = OUT / f"meta_part_{args.start:04d}.json"
W, H = (int(v) for v in args.res.lower().split("x"))
TALL = bool(args.portrait) and (args.start // args.portrait + sum(map(ord, NAME))) % 2 == 1     # row 6: one shape a process
if TALL:
    W, H = min(W, H), max(W, H)
HFOV_RANGE = (49.0, 55.0) if TALL else None
rng = random.Random(args.seed + args.start)
random.seed(args.seed + args.start)
start = time.time()

scene = bpy.context.scene
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
scene.frame_set(scene.frame_current)
compose_meta = None
if CFG.get("compose"):
    compose_meta = (COMPOSE[CFG["compose"]](args.seed + args.start) if CFG["compose"] in {**COMPOSE_V32, **COMPOSE_V33}
                    else COMPOSE[CFG["compose"]]())
if CFG["match"]:
    match_render()
speed_notes = thin_grass(NAME, args.grass) + cull(NAME, args.cull, args.cull_keep)

SKIN = [(222, 182, 160), (196, 150, 124), (150, 108, 84), (104, 70, 52), (176, 128, 98)]
HAIR = [(22, 17, 14), (46, 30, 22), (112, 76, 44), (150, 120, 80)]
LEGS = [(60, 66, 78), (30, 32, 38), (72, 92, 128), (140, 128, 104), (77, 72, 64), (110, 112, 116), (52, 58, 46), (120, 96, 70)]
BLUES = [(30, 70, 160), (45, 90, 185), (22, 52, 128), (60, 100, 170), (35, 60, 150)]
NAVY = [(20, 28, 60), (28, 36, 72), (24, 30, 50)]
COLOURS = [(24, 24, 26), (206, 205, 200), (128, 130, 134), (150, 34, 36), (40, 84, 52), (196, 160, 40), (186, 170, 140),
           (100, 40, 50), (90, 60, 120), (200, 110, 40), (60, 110, 120), (230, 230, 225)]
# version 3.7, row 4: dark tops are 44% of real strangers and 18% of version 3.6's, blue 3% against 42% (finding 224)
DARK = [(24, 24, 26), (16, 16, 18), (34, 34, 38), (46, 46, 50), (42, 34, 30), (30, 38, 32), (54, 26, 30)]
STRANGERS_V37 = {"long": (["blue_long_exact", "blue_long", "navy_long", "print_long", "color"], [0.02, 0.01, 0.02, 0.02, 0.93]),
                 "short": (["blue_short", "color"], [0.03, 0.97])}
TOPS_V37 = [c for c in COLOURS[1:] if c not in ((90, 60, 120), (60, 110, 120))]      # purple and teal read as blue in shade (calibration batch)
FOLLOW_LEAD = {"target": 0.80, "color": 0.10, "blue_long_exact": 0.05, "print_long": 0.05}      # row 2: strangers from close behind too
CAST = {   # name: height m, gender (0 female, 1 male), weight, sleeves
    "b01": (1.62, 0.0, 0.5, "long"), "b02": (1.70, 0.0, 0.4, "long"), "b03": (1.78, 1.0, 0.5, "long"),
    "b04": (1.85, 1.0, 0.6, "long"), "b05": (1.66, 0.0, 0.7, "long"), "b06": (1.74, 1.0, 0.35, "long"),
    "b07": (1.80, 1.0, 0.65, "long"), "b08": (1.58, 0.0, 0.45, "long"), "b09": (1.76, 1.0, 0.5, "short"),
    "b10": (1.68, 0.0, 0.5, "short"),
}
MPFB_DATA = Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
TROUSERS = ["elvs_male_trouser", "mindfront_male_trousers_1", "mindfront_female_trousers_1", "punkduck_male_classic_jeans",
            "elvs_jeans_straight_leg", "cortu_cargo_pants", "toigo_wool_pants", "mindfront_male_trousers_2"]
SHORT_HAIR = [None, "culturalibre_hair_14", "elvs_short_side_do", "cortu_short_messy_hair", "elvs_grump_hair",
              "littleright_bobcut_hair", "toigo_blunt_bob"]
dress = random.Random(args.seed + 3)
people, outfit = {}, {}
body_rng = random.Random(args.seed + args.start + 7907)
for name, (height, gender, weight, sleeves) in CAST.items():
    pants, hair = dress.choice(TROUSERS), dress.choice(SHORT_HAIR)
    shape = {}
    if args.bodies:
        height = round(height + body_rng.uniform(-0.05, 0.05), 3)
        weight = round(min(0.85, max(0.2, weight + body_rng.uniform(-0.15, 0.15))), 3)
        mix = [body_rng.random() ** 2 for _ in range(3)]
        shape = {"age": round(body_rng.uniform(0.25, 0.75), 3), "muscle": round(body_rng.uniform(0.3, 0.7), 3),
                 "proportions": round(body_rng.uniform(0.35, 0.65), 3),
                 "race": {k: round(v / sum(mix), 3) for k, v in zip(("asian", "caucasian", "african"), mix)}}
    spec = {**shape, "height": height, "gender": gender, "weight": weight, "top": (128, 130, 134), "sleeves": sleeves,
            "skin": SKIN[1], "hair": HAIR[0], "legs": LEGS[0], "shoes": (35, 36, 40),
            "pants_asset": MPFB_DATA / "clothes" / pants / f"{pants}.mhclo"}
    if hair:
        spec["hair_asset"] = MPFB_DATA / "hair" / hair / f"{hair}.mhclo"
    outfit[name] = {"height": height, "gender": gender, "weight": weight, "sleeves": sleeves, "trousers": pants, "hair": hair, **shape}
    people[name] = Person(name, spec)
    people[name].show(False)
LONG = [n for n, c in CAST.items() if c[3] == "long"]
WOULDBE_ROLES = ("blue_long_exact", "blue_long", "navy_long", "blue_short", "print_long")
CODE = {n: k for k, n in enumerate(CAST)}
library = json.loads((HERE / "out" / "mocap_poses.json").read_text())
STYLES = set(args.styles.split(","))
by_kind = {k: [p for p in library["poses"] if p["kind"] == k and p["clip"].split("_")[2] in STYLES] for k in ("walk", "turn", "stand")}
STAND_POSES = by_kind["stand"] or [p for p in library["poses"] if p["kind"] == "stand"]
build_seconds = round(time.time() - start, 1)
bpy.context.view_layer.update()

TOP = CFG["z"][1] + 60
sky = Sky(scene)
setup_cycles(args.samples, W, H)
if args.no_persistent:
    scene.render.use_persistent_data = False
if args.cpu:
    scene.cycles.device = "CPU"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 10
scene.view_settings.view_transform, scene.view_settings.look = "AgX", "None"
cam = new_camera("v3_cam")
scene.camera = cam
if TALL:
    cam.data.sensor_fit = "HORIZONTAL"        # the view angle is the width's, also when the picture is taller than wide
weather = None
wrng = random.Random(args.seed + args.start + 7919)   # weather has its own random stream: the same seed gives the same scene in any weather
if args.weather != "none" or args.camera or args.camera_model:
    from weather import OVERCAST_ONLY, Weather
    Weather.fog_colour_mode = args.fog_colour
    weather = Weather(scene, cam, sky, W, H)
crng = random.Random(args.seed + args.start + 104729)    # the camera model's own stream (lens, exposure, effects)
grid = (GridV35(args.seed) if args.near else Grid(args.seed)) if args.grid else None
flown = Flown(HERE / "flown_v35.json", args.seed + args.start) if args.flown else None
vrng = random.Random(args.seed + args.start + 2750159)   # version 3.5's own stream: flown places, cut-offs, prints, target states
expose_range = [float(v) for v in args.expose_range.split(",")] if args.expose_range else None


def stream(tag, i):
    """Version 3.6: a random stream for one option and one still, so a paired still changes in that option alone."""
    return random.Random(f"v36/{args.seed}/{NAME}/{i}/{tag}")


DECK = [k for k, n in (x.split(":") for x in args.jobs.split(",")) for _ in range(int(n))] if args.jobs else []
if set(DECK) - {"core", "close", "back", "beside", "cover", "pose", "plain", "follow"}:
    raise SystemExit(f"unknown job in {args.jobs}")


def deal(i):
    """This still's job (None without --jobs): every len(DECK) stills hold exactly the deck, in an order of their own."""
    if not DECK:
        return None
    cards = list(DECK)
    stream("deck", i // len(DECK)).shuffle(cards)
    return cards[i % len(DECK)]


def shares(job):
    """What is switched on in this still. lead_: for the lead person (the wearer when there is one), the others keep the plain key."""
    if job is None:
        return {"near": args.near_share, "flown": args.flown, "states": args.states, "lead_states": args.target_states or args.states, "wear": args.wear,
                "lead_wear": args.wear, "cutoff": args.cutoff, "beside": args.beside, "cover": args.cover}
    s = dict.fromkeys(("flown", "states", "lead_states", "wear", "lead_wear", "cutoff", "beside", "cover", "near"), 0.0)
    if job == "close":
        s |= {"near": 1.0, "cutoff": 0.25}
    elif job == "follow":                          # no cut aimed at: at this distance the frame cuts the feet by itself
        s["near"] = 1.0
    elif job == "beside":
        s["beside"] = 9.0                          # always, when the still holds the wearer and a second person
    elif job == "cover":
        s["cover"] = 1.0
    return s


LOOKS = [v.strip() for v in args.look.split(",")] if args.look else []
LEAD = {k: float(v) for k, v in (x.split(":") for x in args.lead_roles.split(","))} if args.lead_roles else {}
occluders = None
if args.cover:
    from occluders import Occluders
    occluders = Occluders()


if args.static_casts:                # the search's rays from one tree built now; the labels' rays (project) stay as they were
    from raycast_bvh import StaticCaster
    _static = StaticCaster()
    search_cast, search_below = (_static.cast, _static.surfaces_below) if _static.built_ok else (cast, surfaces_below)
    print("STATIC CASTS", _static.stats, flush=True)
else:
    search_cast, search_below = cast, surfaces_below


def ground_at(x, y, near=None):
    for point, normal, obj in search_below(x, y, TOP):
        if obj.name in CFG["ground"] and CFG["z"][0] <= point.z <= CFG["z"][1] and normal.z > 0.85:
            if near is None or abs(point.z - near) < 0.8:
                return point.z
    return None


def standable(x, y, near=None):
    z = ground_at(x, y, near)
    if z is None or search_cast((x, y, z + CFG["gap"]), (0, 0, 1), 2.15 - CFG["gap"]):
        return None
    if CFG["open_sky"] and search_cast((x, y, z + 2.2), (0, 0, 1), 60):
        return None
    for k in range(8):
        a = k * math.pi / 4
        if any(search_cast((x, y, z + h), (math.cos(a), math.sin(a), 0), 0.4) for h in (0.8, 1.5)):
            return None
    return z


def clear_line(origin, target, slack=0.3):
    d = Vector(target) - Vector(origin)
    return search_cast(origin, d, d.length - slack) is None


def good_frame(eye, target):
    aim(cam, eye, target)
    top_right, bottom_right, bottom_left, _ = cam.data.view_frame(scene=scene)
    close = 0
    for u in (0.02, 0.18, 0.34, 0.5, 0.66, 0.82, 0.98):
        for v in (0.02, 0.26, 0.5, 0.74, 0.98):
            point = bottom_left.lerp(bottom_right, u) + (top_right - bottom_right) * v
            direction = (cam.matrix_world @ point - eye).normalized()
            hit = search_cast(eye, direction, 600)
            if hit is None and direction.z < -0.02:
                return False
            close += hit is not None and (hit[0] - eye).length < 1.5
    return close <= 1


def find_view(dist_range=(4, 18), height_range=(3, 8), tries=4000):
    for attempt in range(tries):
        x, y = random.uniform(*CFG["x"]), random.uniform(*CFG["y"])
        z = standable(x, y)
        if z is None:
            continue
        around = [ground_at(x + 1.5 * math.cos(k * math.pi / 3), y + 1.5 * math.sin(k * math.pi / 3), z) for k in range(6)]
        if sum(g is not None and abs(g - z) < 0.6 for g in around) < 4:
            continue
        for _ in range(25):
            azimuth, distance, height = random.uniform(-math.pi, math.pi), random.uniform(*dist_range), random.uniform(*height_range)
            eye = Vector((x + distance * math.cos(azimuth), y + distance * math.sin(azimuth), z + height))
            below = search_cast(eye, DOWN, 30)
            if below is None or (eye - below[0]).length < 1.5:
                continue
            if any(search_cast(eye, d, 0.6) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))):
                continue
            side = Vector((-math.sin(azimuth), math.cos(azimuth), 0))
            marks = [Vector((x, y, z + 1.1)), Vector((x, y, z + 1.6))] + [Vector((x, y, z + 1.2)) + side * s for s in (-1.5, 1.5)]
            seen = [clear_line(eye, m) for m in marks]
            if seen[0] and sum(seen) >= 3:
                target = Vector((x, y, z + random.uniform(0.7, 1.2)))
                if good_frame(eye, target):
                    return Vector((x, y, z)), eye, azimuth, target, attempt
    return None


def place(names, focus, azimuth, distance):
    side, towards = Vector((-math.sin(azimuth), math.cos(azimuth), 0)), Vector((math.cos(azimuth), math.sin(azimuth), 0))
    spots = {}
    for name in names:
        for _ in range(200):
            spread = min(distance, 10)
            offset = side * random.uniform(-0.45, 0.45) * spread + towards * random.uniform(-0.35, 0.25) * spread
            x, y = focus.x + offset.x, focus.y + offset.y
            if any(math.dist((x, y), other[:2]) < 0.7 for other in spots.values()):
                continue
            z = standable(x, y, focus.z)
            if z is not None:
                spots[name] = (x, y, z)
                break
    return spots


def project(name):
    """Full projected box (hidden parts included), distance and ray-cast visible share for one person."""
    person = people[name]
    dg = bpy.context.evaluated_depsgraph_get()
    pts, probes = [], []
    for obj in (person.top, person.under, *getattr(person, "extras", [])):
        ev = obj.evaluated_get(dg)
        co = np.empty(len(ev.data.vertices) * 3)
        ev.data.vertices.foreach_get("co", co)
        m = np.array(ev.matrix_world)
        world = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        pts.append(world)
        probes.extend(world[random.sample(range(len(world)), 40)])
    pts = np.vstack(pts)
    uvw = np.array([world_to_camera_view(scene, cam, Vector(p)) for p in pts[::4]])
    if (uvw[:, 2] <= 0).any():
        return None
    xs, ys = uvw[:, 0] * W, (1 - uvw[:, 1]) * H
    box = [max(0.0, xs.min()), max(0.0, ys.min()), min(float(W), xs.max()), min(float(H), ys.max())]
    if box[2] - box[0] < 3 or box[3] - box[1] < 6:
        return None
    seen = sum(probe_visible(name, p) for p in probes)
    return {"box_full": [round(float(b), 1) for b in box], "visible_raycast": round(seen / len(probes), 2),
            "distance_m": round(float((Vector(person.rig.location) - cam.location).length), 2)}


_people_tree = None          # per still, with --static-casts (raycast_bvh.PeopleCaster)


def probe_visible(name, p):
    """Does a ray from the camera to point p on person `name` reach that person first? With the static tree: no scene
    surface before the person, and the first person the ray meets is `name`; otherwise scene.ray_cast as before."""
    d = Vector(p) - cam.location
    reach = d.length + 0.3
    if _people_tree is None:
        h = cast(cam.location, d, reach)
        return bool(h and h[2].get("person") == name)
    who, dist = _people_tree.first_person(cam.location, d, reach)
    if who != name:
        return False
    hit = search_cast(cam.location, d, reach)
    return hit is None or (hit[0] - cam.location).length > dist


def read_json(path):
    for _ in range(20):                       # another process may be replacing it this instant
        try:
            return json.loads(path.read_text())
        except (OSError, ValueError):
            time.sleep(0.2)
    return None


def write_json(path, data):
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, indent=1))
    for _ in range(50):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:               # a reader has it open (Windows)
            time.sleep(0.2)
    raise RuntimeError(f"could not replace {path}")


def all_records():
    """Every still recorded for this scene so far: the old meta.json plus every process's part file."""
    images, runs = {}, []
    for f in [META, *sorted(OUT.glob("meta_part_*.json"))]:
        d = read_json(f) if f.exists() else None
        if d:
            images.update({m["file"]: m for m in d["images"]})
            runs += d.get("runs", [])
    return images, runs


own = read_json(PART) if PART.exists() else None
meta = own["images"] if own else []
done = set(all_records()[0])
failed = 0
for i in range(args.start, args.start + args.stills):
    stem = f"still_{i:04d}"
    if stem in done:
        continue
    if CFG["use"] == "testing":
        split = "test"
    elif args.split_all == "val":
        split = "val"
    elif args.split_all == "train":
        split = "train"
    else:
        split = "val" if args.val_every and i % args.val_every == args.val_every - 1 else "train"
    t = time.time()
    X = {k: stream(k, i) for k in ("near", "lead", "beside", "cover", "cut", "look", "job")}
    job = deal(i)
    S = shares(job)
    if job == "pose":                              # a bent or sitting body, or something worn: one of the two
        S |= {"lead_states": 1.0, "states": 0.35} if X["job"].random() < 0.5 else {"lead_wear": 1.0, "wear": 0.35}
    cell = None
    if args.camera_model:
        hfov = crng.uniform(*(HFOV_RANGE or camera_model.HFOV))
        cam.data.angle = math.radians(hfov)
    if grid:
        view = None
        use_flown = flown is not None and vrng.random() < S["flown"]
        want_near = None if S["near"] < 0 else X["near"].random() < S["near"]
        for k in range(6):          # a cell whose camera place cannot be found here gives way to the next cell
            cell = flown.cell(i + k * 7919) if use_flown and k < 4 else grid.cell(i + k * 7919)
            for j in range(1, 400):     # rows 3 and 4: a near still, or not, as drawn
                if want_near is None or (cell["distance_m"][0] < 4) == want_near:
                    break
                cell = flown.cell(i) if use_flown else grid.cell(i + k * 7919 + j)
            if job == "close":      # the near band is measured along the ground, 1.5-4 m, with the camera 1.5-3.5 m up: up to 5.3 m
                cell = {**cell, "distance_m": (1.5, 3.2), "height_m": (1.5, 2.6)}       # in a straight line; here at most about 4
            elif job == "follow":   # version 3.7, row 2: the follow flies 2.5 m behind at 2 m up
                cell = {**cell, "distance_m": (1.5, 3.5), "height_m": (1.5, 2.6)}
            view = find_view(cell["distance_m"], cell["height_m"], tries=200)
            if view is not None:
                break
            print("CELL FAILED", i, cell["index"], flush=True)
        if view is None:            # no cell fits this scene here: fall back to version 3.1's draw (recorded as no cell)
            cell = None
            view = find_view()
    else:
        view = find_view()
    if view is None:
        failed += 1
        print("NO VIEW", i, flush=True)
        continue
    focus, eye, azimuth, target_pt, attempts = view
    for person in people.values():
        person.show(False)
    r = rng.random()
    has_target = r >= args.no_target
    if r < args.no_target:
        group = rng.sample(list(CAST), rng.randint(1, 5))
    elif r < args.no_target + 0.12:
        group = [rng.choice(LONG)]
    else:
        lead = rng.choice(LONG)
        group = [lead] + rng.sample([n for n in CAST if n != lead], rng.randint(1, 5))
    if job == "beside" and len(group) < 2:         # this job needs a second person
        group.append(X["job"].choice([n for n in CAST if n not in group]))
    if args.more_strangers and len(group) > 1 and job in (None, "plain") and args.strangers != "roles":
        spare = [n for n in CAST if n not in group]
        group += stream("more", i).sample(spare, min(args.more_strangers, len(spare)))
    near_still = bool(cell) and cell["distance_m"][0] < 4
    lead_role = None
    if LEAD and near_still:                    # row 3: in near stills the lead is the wearer, another print or the plain cloth
        who_leads = FOLLOW_LEAD if job == "follow" and not args.lead_fixed else LEAD
        lead_role = X["lead"].choices(list(who_leads), list(who_leads.values()))[0]
        has_target = lead_role == "target"
        if group[0] not in LONG:
            swap = next((n for n in group if n in LONG), None) or X["lead"].choice(LONG)
            group = [swap] + [n for n in group if n != swap]
    spots = place(group, focus, azimuth, (eye - focus).length)
    if lead_role and group[0] in spots:        # the lead stands at the drawn distance, not somewhere in the group
        for _ in range(60):
            x, y = focus.x + X["lead"].uniform(-0.3, 0.3), focus.y + X["lead"].uniform(-0.3, 0.3)
            z = standable(x, y, focus.z)
            if z is not None and all(math.dist((x, y), s[:2]) >= 0.7 for n, s in spots.items() if n != group[0]):
                spots[group[0]] = (x, y, z)
                break
    beside = None
    multi = [n for n in group[1:] if n in spots]
    if S["beside"] and has_target and group[0] in spots and multi:
        if X["beside"].random() < S["beside"] * (1 - args.no_target) / max(0.05, 1 - args.no_target - 0.12):      # over the stills that hold a second person
            tx, ty, tz = spots[group[0]]
            flat = Vector((eye.x - tx, eye.y - ty, 0))
            toward, across = flat.normalized(), Vector((-flat.y, flat.x, 0)).normalized()
            mover = next((n for n in multi if n in LONG), multi[0])
            for _ in range(60):
                d, s = X["beside"].uniform(0.45, 1.2), X["beside"].uniform(0.0, 0.45) * X["beside"].choice((-1, 1))
                if math.hypot(d, s) < 0.6 or flat.length - d < 1.2:
                    continue
                x, y = tx + toward.x * d + across.x * s, ty + toward.y * d + across.y * s
                z = standable(x, y, tz)
                if z is None or any(math.dist((x, y), q[:2]) < 0.6 for n, q in spots.items() if n not in (mover, group[0])):
                    continue
                beside = {"body": mover, "in_front_m": round(d, 2), "aside_m": round(s, 2), "lookalike": mover in LONG and X["beside"].random() < 1 / 3}
                if not args.no_beside_person:
                    spots[mover] = (x, y, z)
                break
    target_body = group[0] if has_target and group[0] in spots else None
    roles, poses, looks_of = {}, {}, {}
    for name, (x, y, z) in spots.items():
        person = people[name]
        person.show(True)
        colours = {"skin": rng.choice(SKIN), "hair": rng.choice(HAIR), "legs": rng.choice(LEGS)}
        if name == target_body:
            role = "target"
            person.restyle("target", shirt=(rng.uniform(0.9, 1.2), rng.uniform(0.85, 1.0), 0.5), **colours)
        elif CAST[name][3] == "long" and args.roles == "v35":    # C15 and C22: more of the plain cloth and of other prints
            role = rng.choices(["blue_long_exact", "blue_long", "navy_long", "print_long", "color"], [0.28, 0.14, 0.16, 0.18, 0.24])[0]
        elif CAST[name][3] == "long" and args.roles == "v32":
            role = rng.choices(["blue_long_exact", "blue_long", "navy_long", "print_long", "color"], [0.24, 0.16, 0.18, 0.12, 0.30])[0]
        elif CAST[name][3] == "long":
            role = rng.choices(["blue_long_exact", "blue_long", "navy_long", "color"], [0.30, 0.18, 0.12, 0.40])[0]
        else:
            role = rng.choices(["blue_short", "color"], [0.40, 0.60])[0]
        srole = None
        if args.strangers == "v37" and name != target_body:          # row 4: from a stream of its own, after the draws above
            srole = stream(f"stranger {name}", i)
            role = srole.choices(*STRANGERS_V37[CAST[name][3]])[0]
        if name == group[0] and lead_role not in (None, "target"):
            role = lead_role
        elif beside and beside["lookalike"] and name == beside["body"]:
            role = X["beside"].choice(["print_long", "blue_long_exact"])
        person.wouldbe = args.wouldbe and role in WOULDBE_ROLES
        if role == "print_long":
            person.restyle("print_long", shirt=(rng.uniform(0.9, 1.2), rng.uniform(0.85, 1.0), 0.5),
                           print_variant=vrng.randint(1, args.prints) if args.prints > 1 else 1, **colours)
        elif role == "blue_long_exact":
            person.restyle("blue_long_exact", shirt=(rng.uniform(0.9, 1.2), rng.uniform(0.85, 1.0), 0.5), **colours)
        elif role in ("blue_long", "blue_short"):
            person.restyle("color", top=rng.choice(BLUES), grain=rng.uniform(0.5, 1.0), **colours)
        elif role == "navy_long":
            person.restyle("color", top=rng.choice(NAVY), grain=rng.uniform(0.5, 1.0), **colours)
        elif role == "color":
            tops = COLOURS if srole is None else DARK if srole.random() < 0.55 else TOPS_V37
            person.restyle("color", top=(srole or rng).choice(tops), grain=rng.uniform(0.4, 1.0), **colours)
        if CLOTH and role in ("target", "print_long", "blue_long_exact"):
            c = stream(f"cloth {name}", i)
            for k in person.controls:
                k["shade"].inputs["Value"].default_value = c_value = c.uniform(CLOTH[0], CLOTH[1]) if k is person.controls[0] else c_value
                k["shade"].inputs["Saturation"].default_value = c_sat = c.uniform(CLOTH[2], CLOTH[3]) if k is person.controls[0] else c_sat
            h_, s_, v_ = colorsys.rgb_to_hsv(*(v / 255 for v in _people_module.RIB_BLUE))       # the collar and cuffs go with the cloth
            c_gain = 1.0
            if CLOTH_GAIN:
                g = stream(f"cloth gain {name}", i)
                c_gain = g.uniform(*CLOTH_GAIN)
                if args.cloth_most and c_value * c_gain > args.cloth_most:
                    c_gain = g.uniform(2.0, args.cloth_most) / c_value
                for k in person.controls:
                    k["gain"].default_value = (c_gain,) * 3
            rib = tuple(255 * v for v in colorsys.hsv_to_rgb(h_, s_ * c_sat, min(1.0, v_ * math.sqrt(c_value * c_gain))))
            person.paint["rib"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*_people_module.linear(rib), 1)
        roles[name] = role
        looks_of[name] = colours
        toward_cam = math.degrees(math.atan2(eye.y - y, eye.x - x)) + 90             # heading 0 faces -Y
        if cell and name == group[0]:      # the lead person (the target when there is one) faces as the grid cell says
            turn = rng.uniform(*cell["heading_deg"])          # heading_to_camera_deg = turn (0 faces the camera)
            if lead_role not in (None, "target") and X["lead"].random() < 1 / 3:      # a third where the sleeve is only just readable
                turn = X["lead"].uniform(60, 120) * X["lead"].choice((-1, 1))
            if job in ("back", "follow"):
                turn = X["job"].uniform(120, 180) * X["job"].choice((-1, 1))
            elif job == "plain":                   # version 3.7, row 1: every side, as the grid cell says (a third from behind)
                pass
            elif job and abs(((turn + 180) % 360) - 180) >= 120:
                turn = X["job"].uniform(-119, 119)
        else:
            turn = rng.choices([180, 90, -90, 0], [0.45, 0.15, 0.15, 0.25])[0] + rng.uniform(-35, 35)
        kind = rng.choice(["walk", "turn", "walk", "stand"])
        chosen = rng.choice(by_kind[kind])
        if job == "follow" and name == group[0] and kind != "walk":       # the wearer walks away from the drone
            kind, chosen = "walk", X["job"].choice(by_kind["walk"])
        srng = random.Random(args.seed + args.start + 7919 * i + 104729 * CODE[name] + 17)
        worn = []
        state_share = S["lead_states"] if name == (group[0] if job else target_body) else S["states"]
        if state_share and srng.random() < state_share:
            kind = srng.choice(body_states.STATES)
            base = srng.choice(STAND_POSES)
            person.mocap(body_states.make(kind, srng, base["p"], library["joints"]), library["joints"])
            clip = f'procedural from {base["clip"]}@{base["frame"]}'
        else:
            person.mocap(chosen["p"], library["joints"])
            clip = f'{chosen["clip"]}@{chosen["frame"]}'
        wear_share = S["lead_wear"] if job and name == group[0] else S["wear"]
        if wear_share and srng.random() < wear_share:
            if srng.random() < 0.5:
                worn.append(srng.choice(["cap", "cap", "beanie"]))
            if not worn or srng.random() < 0.6:
                worn.append(srng.choice(["backpack", "strap", "handbag"]))
            for w_kind in worn:
                accessories.wear(person, w_kind, srng)
        accessories.show(person, set(worn))
        poses[name] = {"clip": clip, "kind": kind, "worn": worn,
                       "heading_to_camera_deg": round(((turn + 180) % 360) - 180, 1)}     # 0 faces the camera, 180 back to it
        person.stand_on_ground((x, y), toward_cam + turn)
        person.rig.location.z += z
    if job == "follow" and group[0] in spots:      # the camera looks down 15 to 35 degrees, the lead's chest within 12 of the middle
        lx, ly, lz = spots[group[0]]
        flat_m = math.hypot(lx - eye.x, ly - eye.y)
        chest = math.degrees(math.atan2(eye.z - (lz + 1.2), flat_m))
        down = min(35.0, max(15.0, chest + X["job"].uniform(-4, 12)))
        looks = Vector((lx, ly, eye.z - flat_m * math.tan(math.radians(down))))
        if good_frame(eye, looks):
            target_pt = looks
    aim(cam, eye, target_pt)
    cutoff = None
    if S["cutoff"] and group[0] in spots and vrng.random() < S["cutoff"]:
        # C19: aim so the lead person is cut by the picture's edge (left, right or bottom), as the close follow sees them
        lx, ly, lz = spots[group[0]]
        lead = Vector((lx, ly, lz + 0.9))
        to_lead = lead - eye
        side = Vector((-to_lead.y, to_lead.x, 0)).normalized()
        edge = vrng.choice(["left", "right", "bottom"])
        if args.portrait and X["cut"].random() < 0.25:
            edge = "top"
        half_h = math.tan(cam.data.angle / 2) * to_lead.length
        half_v = half_h * H / W
        if edge == "bottom":
            shifted = lead + Vector((0, 0, 1)) * half_v * vrng.uniform(0.5, 0.9)     # the feet, then the legs off the bottom
        elif edge == "top":
            shifted = lead - Vector((0, 0, 1)) * half_v * X["cut"].uniform(0.5, 0.85)    # the head, then the shoulders off the top
        else:
            shifted = lead + side * (1 if edge == "left" else -1) * half_h * vrng.uniform(0.75, 1.05)   # a third to a whole side off
        if good_frame(eye, shifted):
            target_pt, cutoff = shifted, edge
        aim(cam, eye, target_pt)
    bpy.context.view_layer.update()
    covered = None
    if occluders:
        occluders.hide()
        if X["cover"].random() < S["cover"]:         # row 9: any person alike, so a prop is no sign of the wearer
            who = group[0] if job and group[0] in spots and X["job"].random() < 0.6 else X["cover"].choice(list(spots))
            dg = bpy.context.evaluated_depsgraph_get()
            pts = []
            for ob in (people[who].top, people[who].under):
                ev = ob.evaluated_get(dg)
                vs = ev.data.vertices
                pts += [ev.matrix_world @ vs[k].co for k in X["cover"].sample(range(len(vs)), 80)]
            covered = occluders.put(X["cover"], eye, pts, ground_at, args.cover_kind or None, tuple(float(v) for v in args.cover_want.split(",")))
            if covered:
                covered["body"] = who
                bpy.context.view_layer.update()
    if LOOKS:
        scene.view_settings.look = X["look"].choice(LOOKS)
    wkind = (weather.pick(wrng, args.weather) if args.weather != "none" else "clear") if weather else None
    light_w = [args.sun_weight, (1 - args.sun_weight) * 0.5, (1 - args.sun_weight) * 0.5] if args.sun_weight else [0.35, 0.35, 0.30]
    sky_kind = rng.choices(args.lights.split(","), light_w[:len(args.lights.split(","))])[0]
    sky_name = rng.choice(pool(sky_kind, "testing" if split == "test" else "training"))
    if wkind in (OVERCAST_ONLY if weather else ()):         # from the weather's own stream, so the scene stream is untouched
        sky_kind = "overcast"
        sky_name = wrng.choice(pool(sky_kind, "testing" if split == "test" else "training"))
    sun_az = rng.uniform(0, 360)
    backlit = args.backlight > 0 and crng.random() < args.backlight
    if backlit:                      # the sun behind the group as the camera sees it (world azimuth: 0 = sun toward -Y, 90 = +X)
        sun_az = (math.degrees(azimuth) - 90 + crng.uniform(-30, 30)) % 360
    sun_el = sky.use(sky_name, sun_az)
    wmeta = weather.apply(wkind, wrng, sky_name, sun_az, split) if weather else None
    if wmeta and "sun_elevation" in wmeta:
        sun_el = wmeta["sun_elevation"]
    scene.view_settings.exposure = 0.0
    target_brightness = crng.uniform(*expose_range) if expose_range else args.expose_target
    exposure = None if args.expose_once else auto_expose(OUT / f"_meter_{args.start:04d}.png", target=target_brightness)
    if args.static_casts and _static.built_ok:
        from raycast_bvh import PeopleCaster
        _people_tree = PeopleCaster([o for n in spots for o in people[n].objects] + ([occluders.obj[covered["prop"]]] if covered else []))
    people_meta = []
    for name in spots:
        p = project(name)
        if p is None:
            continue
        people_meta.append({"body": name, "code": CODE[name], "role": roles[name], "target": roles[name] == "target",
                            **p, **poses[name], "colours": looks_of[name]})
    search = round(time.time() - t, 1)
    t = time.time()
    if args.expose_once:
        exposure = expose_and_save(OUT / f"{stem}.png", OUT / f"_meter_{args.start:04d}.png", target=target_brightness)
    else:
        render_to(OUT / f"{stem}.png")
    cmeta = None
    if args.camera_model:
        cmeta = camera_model.apply(OUT / f"{stem}.png", camera_model.draw(crng, kind_of(sky_name), wkind, W, hfov))
    elif weather and args.camera:
        wmeta["camera_effects"] = weather.camera_effects(OUT / f"{stem}.png", wrng)
    seconds = round(time.time() - t, 2)
    t = time.time()
    if weather:
        with weather.suspended():
            ids, area, printed = id_pass([(CODE[n], people[n]) for n in spots], OUT / f"id_{i:04d}.png", TEXTURES)
        for item in people_meta:
            item["transmittance"] = weather.transmittance(item["distance_m"], wmeta)
        weather.clear()
    else:
        ids, area, printed = id_pass([(CODE[n], people[n]) for n in spots], OUT / f"id_{i:04d}.png", TEXTURES)
    if covered:                                # the same pass without the prop: how much of the person it hides
        prop = occluders.obj[covered["prop"]]
        prop.hide_render = True
        bare = OUT / f"_bare_{args.start:04d}.png"
        all_ids, _, _ = id_pass([(CODE[n], people[n]) for n in spots], bare, TEXTURES)
        bare.unlink(missing_ok=True)
        for item in people_meta:
            full = int((all_ids == item["code"]).sum())
            item["cover"] = round(1 - int((ids == item["code"]).sum()) / full, 3) if full else 0.0
            item["cover_prop"] = covered["prop"]
    for item in people_meta:
        mine = ids == item["code"]
        n = int(mine.sum())
        item["pixels"] = n
        if n:
            ys, xs = np.nonzero(mine)
            item["box_visible"] = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
            item["area_px"] = int((area & mine).sum())
            item["print_px"] = int((printed & mine).sum())
    id_seconds = round(time.time() - t, 2)
    meta.append({"file": stem, **({"job": job} if job else {}), "split": split, "scene": NAME, "scene_use": CFG["use"], "has_target": target_body is not None,
                 "sky": sky_name, "light": kind_of(sky_name), "sun_azimuth": round(sun_az, 1), "sun_elevation": sun_el,
                 "exposure_stops": exposure, "camera": [round(v, 2) for v in eye], "focus": [round(v, 2) for v in focus],
                 "camera_height_m": round(eye.z - focus.z, 2), "people": people_meta, "search_attempts": attempts,
                 "search_seconds": search, "seconds": seconds, "id_seconds": id_seconds, **({"weather": wmeta} if wmeta else {}),
                 **({"camera_model": cmeta} if cmeta else {}), **({"cell": cell} if cell else {}),
                 "backlit": backlit, **({"shape": "portrait" if TALL else "landscape"} if args.portrait else {}), **({"beside": beside} if beside else {}),
                 **({"covered": covered} if covered else {}), **({"look": scene.view_settings.look} if LOOKS else {}),
                 **({"lead_role": lead_role} if lead_role else {}), **({"cutoff": cutoff} if args.cutoff else {}), "expose_target": round(target_brightness, 3), "fov_deg": round(math.degrees(cam.data.angle), 2)})
    print("V3", NAME, stem, split, len(spots), "people", "target" if target_body else "no target", sky_name, seconds, id_seconds, flush=True)
    run = {"start": args.start, "stills": args.stills, "seed": args.seed, "rng_seed": args.seed + args.start, "pid": os.getpid(),
           "device": bpy.context.scene.get("render_device", "")}
    write_json(PART, {"runs": [run], "images": meta})
    images, runs = all_records()
    write_json(META, {"scene": NAME, "scene_use": CFG["use"], "batch": BATCH.name, "seed": args.seed,
                      "samples": args.samples, "lights": args.lights, "width": W, "height": H, "fov_deg": 66,
                      "view_transform": "AgX", "textures": str(TEXTURES), "cast": outfit, "styles": args.styles,
                      "build_seconds": build_seconds, "failed_views": failed,
                      "composed": compose_meta,
                      "v33": {"on": args.v33, "states": args.states, "wear": args.wear, "bodies": args.bodies,
                              "sleeve_uv": _people_module.SLEEVE_UV, "sleeve_grow": [_people_module.SLEEVE_GROW_FROM, _people_module.SLEEVE_GROW_TO],
                              "sleeve_cuff_in": _people_module.SLEEVE_CUFF_IN, "val_every": args.val_every, "split_all": args.split_all,
                              "repeat_shape": _raycast_module.REPEAT_SHAPE, "woodland_fit": _compose32_module.WOODLAND_FIT,
                              "v34": args.v34, "head_level": _people_module.HEAD_LEVEL},
                      "v35": {"on": args.v35, "near": args.near, "flown": args.flown, "cutoff": args.cutoff, "sun_weight": args.sun_weight,
                              "snow": args.snow, "target_states": args.target_states, "prints": args.prints},
                      "v36": {"on": args.v36, "jobs": args.jobs, "portrait": args.portrait, "lead_roles": args.lead_roles, "near_share": args.near_share, "beside": args.beside,
                              "cover": args.cover, "look": args.look, "fold_mm": round(_people_module.FOLD_M * 1000, 2), "fold_shade_mm": round(_people_module.FOLD_SHADE_M * 1000, 2), "cloth": args.cloth, "expose_range": args.expose_range},
                      "v37": {"on": args.v37, "strangers": args.strangers, "more_strangers": args.more_strangers, "cloth_gain": args.cloth_gain, "cloth_most": args.cloth_most},
                      "v32": {"grid": args.grid, "camera_model": args.camera_model, "wouldbe": args.wouldbe, "roles": args.roles,
                              "backlight": args.backlight, "expose_range": args.expose_range, "fog_colour": args.fog_colour, "res": args.res},
                      "speed": {"grass": args.grass, "cull": args.cull, "cull_keep_m": args.cull_keep, "expose_once": args.expose_once,
                                "expose_target": args.expose_target, "changed": speed_notes},
                      "runs": sorted({r["start"]: r for r in runs}.values(), key=lambda r: r["start"]),
                      "images": [images[k] for k in sorted(images)]})
(OUT / f"_meter_{args.start:04d}.png").unlink(missing_ok=True)
print("DONE", NAME, len(meta), "stills", failed, "failed", round(time.time() - start, 1), "s", flush=True)
