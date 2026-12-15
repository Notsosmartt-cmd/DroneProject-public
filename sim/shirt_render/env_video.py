"""Simulated video test clips: render one scenario into a video test set, frame by frame, with per-frame truth
(docs/VIDEO_TEST_PLAN.md, step 4).

    blender --background --disable-autoexec ../environments/<scene>/scene.blend --python env_video.py -- \
        SCENARIO.json --set synthetic_data/videotest_v1_2026-12-05_first_set (--plan | --frames START COUNT)
        [--samples 32] [--shutter 0.15] [--seconds S]

--plan (once per clip, before any frames): finds a place in the scene where every person's path, the props and the drone
  camera fit (ground under every path point, no walls in the way, the camera clear of obstacles with the watched person
  in sight for at least 85% of the clip), draws the sky and the people's colours, sets the weather, meters the exposure every
  2 s, and writes clips/<name>/plan.json and a copy of the scenario. Nothing is rendered into the clip yet.
--frames START COUNT: renders frames START.. (skipping finished ones) into clips/<name>/frames/frame_NNNNN.png, the
  identification pass into id/id_NNNNN.png, and the per-frame truth into truth_part_<START>.json. Several runs may render
  one clip at once (each a frame range; video_queue.py).
video_finish.py joins the parts into truth.json, encodes clip.mp4 and draws a labelled check sheet.

Flight playback (docs/SIM_PLAN.md phase 10 step 8, phase 10A step 7): --flight FLIGHT.json in place of the scenario
plays back a Gazebo flight logged by tools/flight_log.py in the scene the Gazebo copy was made from:

    blender --background --disable-autoexec ../environments/grass_trees/scene.blend --python env_video.py -- \
        --flight ../flights/<name>/flight.json --set ../flights/<name>/render (--plan | --frames START COUNT)

The camera stands where the logged drone's camera was (Gazebo position + the layout's frame offset; aim along the
drone's view, roll not kept), with the drone camera's lens and picture size (1.74 rad across, 1280 x 960, as Gazebo's
x500_mono_cam). Each walking figure becomes a person on its logged path (the target figure wears the shirt: role
"target"; the others plain tops), playing mocap clips. No place search: the scene frame is the layout's. --plan also
checks the camera path against the Blender scene (people hidden): every frame, the distance to the nearest geometry in
26 directions up to 2 m, and whether the camera is inside a closed shape (back faces hit in most directions); the result
goes into plan.json ("camera_check") and the plan fails if the camera is ever inside geometry. Truth per frame also
carries the frame's simulation time and the logged drone pose. Write render output outside synthetic_data (e.g.
sim/flights/, git-ignored).

Same people, cloth, roles, sky pools, weather and identification pass as the stills (env_render.py with the 3.1 options),
with these differences: placement is scripted (video_motion.plan_clip), not searched per still; skies come from the
held-out pools in every scene (a test set); exposure is metered every 2 s at the plan step and followed with a 1 s lag,
as a camera's auto-exposure does; motion blur is the renderer's own, from the camera's movement over the shutter
(--shutter, fraction of a frame; 0.15 at 15 fps is 1/100 s); no baked-in sensor noise or JPEG; rain streaks are drawn
anew every frame (a streak lasts about one frame at 15 fps).

Per frame and person, truth holds: id, role, body, projected full box, visible box and visible pixels from the
identification pass, print-bearing area and print (also scaled to the 128 px classifier crop of the visible box), share of
that box filled by others, fog transmittance, image motion of the chest over the shutter (blur_px), distance, heading to
the camera (0 faces it, 180 back to it), and the label by the label rule of --rule (default: the v3.1 pool's).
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
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from env_common import DOWN, aim, auto_expose, cast, id_pass, match_render, new_camera, render_to, setup_cycles, surfaces_below  # noqa: E402
from env_compose import COMPOSE  # noqa: E402
from env_scenes import SCENES  # noqa: E402
from people import TEXTURES, Person  # noqa: E402
from sky_common import Sky, kind_of, pool  # noqa: E402
from video_motion import CHEST_M, Clips, flight_scenario, plan_clip, plan_flight  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("scenario", nargs="?", help="scenario JSON (not with --flight)")
ap.add_argument("--flight", help="a flight log from tools/flight_log.py to play back instead of a scenario")
ap.add_argument("--no-persistent", action="store_true", help="render without Cycles persistent data (as env_render.py; flight mode always does)")
ap.add_argument("--set", required=True, help="video test set folder, e.g. synthetic_data/videotest_v1_2026-12-05_first_set")
ap.add_argument("--plan", action="store_true")
ap.add_argument("--frames", nargs=2, type=int, metavar=("START", "COUNT"))
ap.add_argument("--frame-list", help="flight only: comma-separated frames to render instead of --frames (render setting tests)")
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--scale", type=float, default=1.0, help="flight only: picture size as a share of 1280 x 960 (0.5 = 640 x 480)")
ap.add_argument("--grass", type=float, default=100.0, help="flight only: grass blades kept, percent of the scene's particle count")
ap.add_argument("--shutter", type=float, default=0.15, help="shutter open time as a fraction of a frame (0 = no motion blur)")
ap.add_argument("--seconds", type=float, help="shorten the clip (tests of the renderer only)")
ap.add_argument("--set2", action="store_true", help="video test set 2 (version 3.5 row 8, C6): the AI Camera's 1280 x 960 picture "
                "at 66.3 degrees (sim/flight_profile.json), the level head and version 3.3's sleeve lettering, the label rule of "
                "version 3.5 (back views need 80 px)")
ap.add_argument("--rule", default=str(HERE / "synthetic_data" / "v3.1_2026-12-04_fixed_weather" / "pool.json"))
args = ap.parse_args(argv)
if args.frame_list:                     # flight only: render chosen frames (tests of the render settings)
    if not args.flight:
        raise SystemExit("--frame-list is for --flight only")
    args.frames = [min(int(v) for v in args.frame_list.split(",")), 1]
if not (args.plan or args.frames):
    raise SystemExit("give --plan or --frames START COUNT")

FLIGHT = json.loads(Path(args.flight).read_text()) if args.flight else None
if FLIGHT is None and not args.scenario:
    raise SystemExit("give a scenario JSON or --flight FLIGHT.json")
scenario = flight_scenario(FLIGHT) if FLIGHT else json.loads(Path(args.scenario).read_text())
if args.seconds:
    scenario["seconds"] = args.seconds
NAME = Path(bpy.data.filepath).parent.name
if NAME != scenario["scene"]:
    raise SystemExit(f"scenario {scenario['name']} is set in {scenario['scene']}, but {NAME} is open")
CFG = SCENES[NAME]
SET = (HERE / args.set).resolve() if not Path(args.set).is_absolute() else Path(args.set)
CLIP = SET / "clips" / scenario["name"]
CLIP.mkdir(parents=True, exist_ok=True)
if not FLIGHT and (args.scale != 1.0 or args.grass != 100.0):
    raise SystemExit("--scale and --grass are for --flight only (the video test set renders as it always has)")
W, H = (round(1280 * args.scale), round(960 * args.scale)) if FLIGHT else (1536, 864)    # flight: the Gazebo drone camera's picture
FOV_DEG = math.degrees(1.74) if FLIGHT else 66.0                  # flight: x500_mono_cam, 1.74 rad across
if args.set2:                      # set 2: the profile camera and the corrected people (people.py defaults are version 3.3's)
    W, H, FOV_DEG = 1280, 960, 66.3
    import people as _people_module
    _people_module.HEAD_LEVEL = True
    if args.rule.endswith("v3.1_2026-12-04_fixed_weather/pool.json") or "v3.1_2026-12-04_fixed_weather" in args.rule:
        args.rule = str(HERE / "synthetic_data" / "v3.5_2026-12-09_near_follow_bundle" / "pool.json")
FPS = int(round(scenario["fps"]))    # flight logs store it as a float (15.0)
N = int(round(scenario["seconds"] * FPS))
SEED = scenario["seed"]
TOP = CFG["z"][1] + 60
RULE = json.loads(Path(args.rule).read_text())["label_rule"]
start_time = time.time()

scene = bpy.context.scene
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
F0 = scene.frame_current
scene.frame_set(F0)
if CFG.get("compose"):
    COMPOSE[CFG["compose"]]()
GRASS = []
if FLIGHT and args.grass != 100.0:
    # cheaper flight playback (2026-12-09): fewer grass blades. Every particle system on the ground objects gets its
    # particle count scaled; the blades are drawn afresh, so their places change. Recorded in flight_render.json.
    seen_settings = set()
    for obj in bpy.data.objects:
        if obj.name not in CFG["ground"]:
            continue
        for mod in obj.modifiers:
            if mod.type == "PARTICLE_SYSTEM" and mod.particle_system.settings.name not in seen_settings:
                ps = mod.particle_system.settings
                seen_settings.add(ps.name)
                before = ps.count
                ps.count = max(1, round(before * args.grass / 100.0))
                GRASS.append({"object": obj.name, "settings": ps.name, "count_before": before, "count_after": ps.count,
                              "children": ps.child_type, "rendered_child_count": getattr(ps, "rendered_child_count", None)})
    if not GRASS:
        raise SystemExit(f"--grass: no particle system found on {CFG['ground']}")
    print("GRASS", json.dumps(GRASS), flush=True)
if CFG["match"]:
    match_render()

# ---------- people: the stills' cast, cloth and roles ----------
SKIN = [(222, 182, 160), (196, 150, 124), (150, 108, 84), (104, 70, 52), (176, 128, 98)]
HAIR = [(22, 17, 14), (46, 30, 22), (112, 76, 44), (150, 120, 80)]
LEGS = [(60, 66, 78), (30, 32, 38), (72, 92, 128), (140, 128, 104), (77, 72, 64), (110, 112, 116), (52, 58, 46), (120, 96, 70)]
BLUES = [(30, 70, 160), (45, 90, 185), (22, 52, 128), (60, 100, 170), (35, 60, 150)]
NAVY = [(20, 28, 60), (28, 36, 72), (24, 30, 50)]
COLOURS = [(24, 24, 26), (206, 205, 200), (128, 130, 134), (150, 34, 36), (40, 84, 52), (196, 160, 40), (186, 170, 140),
           (100, 40, 50), (90, 60, 120), (200, 110, 40), (60, 110, 120), (230, 230, 225)]
CAST = {"b01": (1.62, 0.0, 0.5, "long"), "b02": (1.70, 0.0, 0.4, "long"), "b03": (1.78, 1.0, 0.5, "long"),
        "b04": (1.85, 1.0, 0.6, "long"), "b05": (1.66, 0.0, 0.7, "long"), "b06": (1.74, 1.0, 0.35, "long"),
        "b07": (1.80, 1.0, 0.65, "long"), "b08": (1.58, 0.0, 0.45, "long"), "b09": (1.76, 1.0, 0.5, "short"),
        "b10": (1.68, 0.0, 0.5, "short")}
MPFB_DATA = Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
TROUSERS = ["elvs_male_trouser", "mindfront_male_trousers_1", "mindfront_female_trousers_1", "punkduck_male_classic_jeans",
            "elvs_jeans_straight_leg", "cortu_cargo_pants", "toigo_wool_pants", "mindfront_male_trousers_2"]
SHORT_HAIR = [None, "culturalibre_hair_14", "elvs_short_side_do", "cortu_short_messy_hair", "elvs_grump_hair",
              "littleright_bobcut_hair", "toigo_blunt_bob"]

rng = random.Random(SEED)                    # looks and sky: drawn in a fixed order, so every run of a clip agrees
people, code_of, looks = {}, {}, {}
for k, spec in enumerate(scenario["people"]):
    height, gender, weight, sleeves = CAST[spec["body"]]
    pants, hair = rng.choice(TROUSERS), rng.choice(SHORT_HAIR)
    build = {"height": height, "gender": gender, "weight": weight, "top": (128, 130, 134), "sleeves": sleeves,
             "skin": SKIN[1], "hair": HAIR[0], "legs": LEGS[0], "shoes": (35, 36, 40),
             "pants_asset": MPFB_DATA / "clothes" / pants / f"{pants}.mhclo"}
    if hair:
        build["hair_asset"] = MPFB_DATA / "hair" / hair / f"{hair}.mhclo"
    person = Person(spec["id"], build)
    person.show(True)
    colours = {"skin": rng.choice(SKIN), "hair": rng.choice(HAIR), "legs": rng.choice(LEGS)}
    role = spec["role"]
    if role in ("target", "blue_long_exact", "print_long"):     # print_long: set 2 (the look-alike with another print)
        shirt = (rng.uniform(0.9, 1.2), rng.uniform(0.85, 1.0), 0.5)
        person.restyle(role, shirt=shirt, **colours)
        look = {"shirt": [round(v, 3) for v in shirt]}
    else:
        top = rng.choice({"blue_long": BLUES, "blue_short": BLUES, "navy_long": NAVY}.get(role, COLOURS))
        grain = rng.uniform(0.5, 1.0)
        person.restyle("color", top=top, grain=grain, **colours)
        look = {"top": top, "grain": round(grain, 2)}
    people[spec["id"]] = person
    code_of[spec["id"]] = k
    looks[spec["id"]] = {"body": spec["body"], "role": role, "trousers": pants, "hair": hair, **colours, **look}
    rest = person.rig.data.bones
    spec["leg_m"] = (rest["upperleg01.L"].head_local - rest["foot.L"].head_local).length * person.rig.matrix_world.to_scale()[0]

clips = Clips(HERE / "out" / "motion_clips.json")
tracks, campath = plan_flight(FLIGHT, scenario, clips) if FLIGHT else plan_clip(scenario, clips)
WATCH = scenario["camera"].get("watch", next((p["id"] for p in scenario["people"] if p["role"] == "target"), scenario["people"][0]["id"]))
EYE, LOOK = np.array(campath.eye), np.array(campath.look)


# ---------- the scene's ground (as env_render.py) ----------
def ground_at(x, y, near=None):
    for point, normal, obj in surfaces_below(x, y, TOP):
        if obj.name in CFG["ground"] and CFG["z"][0] <= point.z <= CFG["z"][1] and normal.z > 0.85:
            if near is None or abs(point.z - near) < 0.8:
                return point.z
    return None


def standable(x, y, near=None):
    z = ground_at(x, y, near)
    if z is None or cast((x, y, z + CFG["gap"]), (0, 0, 1), 2.15 - CFG["gap"]):
        return None
    if CFG["open_sky"] and cast((x, y, z + 2.2), (0, 0, 1), 60):
        return None
    for k in range(8):
        a = k * math.pi / 4
        if any(cast((x, y, z + h), (math.cos(a), math.sin(a), 0), 0.4) for h in (0.8, 1.5)):
            return None
    return z


def clear_line(origin, target, slack=0.3):
    d = Vector(target) - Vector(origin)
    return cast(origin, d, d.length - slack) is None


class Place:
    """The scenario frame laid into the scene: turned by theta, moved to origin; z0 is the ground at the watched person's start."""

    def __init__(self, origin, theta, z0):
        self.origin, self.theta, self.z0 = np.array(origin, float), float(theta), float(z0)
        c, s = math.cos(theta), math.sin(theta)
        self.R = np.array([[c, -s], [s, c]])

    def xy(self, p):
        return self.R @ np.asarray(p, float)[:2] + self.origin

    def heading(self, h):
        return h + math.degrees(self.theta)


def view_ok(eye, look):
    """No sky-less void in the lower part of the frame (the scene's edge) and nothing right in front of the lens."""
    aim(cam, eye, look)
    top_right, bottom_right, bottom_left, _ = cam.data.view_frame(scene=scene)
    close = 0
    for u in (0.02, 0.26, 0.5, 0.74, 0.98):
        for v in (0.02, 0.26, 0.5, 0.74, 0.98):
            point = bottom_left.lerp(bottom_right, u) + (top_right - bottom_right) * v
            direction = (cam.matrix_world @ point - Vector(eye)).normalized()
            hit = cast(eye, direction, 600)
            if hit is None and direction.z < -0.02:
                return False
            close += hit is not None and (hit[0] - Vector(eye)).length < 1.5
    return close <= 1


def find_place():
    """Search the scene for a place and turn where the whole clip fits (deterministic from the scenario's seed). The people are
    hidden meanwhile: the search is about the scene, and ray casts through five MPFB people crashed Blender inside
    scene.ray_cast twice in the group clip (2026-12-05)."""
    for person in people.values():
        person.show(False)
    try:
        return _find_place()
    finally:
        for person in people.values():
            person.show(True)


def _find_place():
    prng = random.Random(SEED + 11)
    step = max(1, FPS // 3)
    paths = {pid: [fr["xy"] for fr in tr.frames[::step]] for pid, tr in tracks.items()}
    starts = [tracks[p["id"]].frames[0]["xy"] for p in scenario["people"]]
    watch = tracks[WATCH].frames
    cam_frames = list(range(0, N, FPS))
    debug = os.environ.get("VIDEO_DEBUG")
    # The search is deterministic, so a crashed search resumes after the last place it ruled out (Blender crashed inside
    # scene.ray_cast now and then on this PC; a long search kept being cut short and started over).
    progress = CLIP / "search_progress.json"
    try:
        done_upto = json.loads(progress.read_text())["ruled_out_below"] if progress.exists() else 0
    except (ValueError, KeyError):
        done_upto = 0   # a file cut off by a stop of the PC (2026-12-10 03:18 left one of NUL bytes): search again
    for attempt in range(6000):
        if attempt % 5 == 0 and attempt > done_upto:
            progress.write_text(json.dumps({"ruled_out_below": attempt}))
        if debug:
            print("SEARCH attempt", attempt, flush=True)
        origin = (prng.uniform(*CFG["x"]), prng.uniform(*CFG["y"]))
        theta = prng.uniform(-math.pi, math.pi)
        if attempt < done_upto:
            continue
        probe = Place(origin, theta, 0.0)
        wx, wy = probe.xy(watch[0]["xy"])
        z0 = standable(wx, wy)
        if z0 is None:
            continue
        place = Place(origin, theta, z0)
        ok = True
        points = [p for p in starts] + [p for pid in paths for p in paths[pid]]
        for p in points:
            x, y = place.xy(p)
            if not (CFG["x"][0] <= x <= CFG["x"][1] and CFG["y"][0] <= y <= CFG["y"][1]):
                ok = False
                break
            z = standable(x, y, z0)
            if z is None or abs(z - z0) > 1.0:
                ok = False
                break
        if not ok:
            continue
        for prop in scenario.get("props", []):
            x, y = place.xy(prop["at"])
            if ground_at(x, y, z0) is None:
                ok = False
        if not ok:
            continue
        if debug:
            print("SEARCH paths ok", attempt, flush=True)
        seen = 0
        for f in cam_frames:
            ex, ey = place.xy(EYE[f])
            eye = Vector((ex, ey, z0 + EYE[f][2]))
            below = cast(eye, DOWN, 40)
            # at least 1.2 m of air under the camera: the goal follow flies 2.0 m over the person's feet, and a rule of 2.0 m
            # rejected nearly every place wherever the ground rose at all (video test set 2, 2026-12-10, problem D8)
            if below is None or (eye - below[0]).length < 1.2 or any(cast(eye, d, 0.6) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))):
                ok = False
                break
            tx, ty = place.xy(watch[f]["xy"])
            seen += clear_line(eye, (tx, ty, z0 + CHEST_M))
        if not ok or seen < 0.85 * len(cam_frames):
            continue
        if debug:
            print("SEARCH camera ok", attempt, seen, flush=True)
        for f in (0, N // 2, N - 1):
            ex, ey = place.xy(EYE[f])
            lx, ly = place.xy(LOOK[f])
            if not view_ok((ex, ey, z0 + EYE[f][2]), (lx, ly, z0 + LOOK[f][2])):
                ok = False
                break
        if ok:
            return place, attempt, seen / len(cam_frames)
    return None


def flight_place():
    """Flight playback: the scene frame is the layout's (Blender = Gazebo + offset, no turn), so there is no search. Checks
    the camera path against the scene with the people hidden; returns (place, 0, share of frames with the watched
    person's chest in clear sight) like find_place, and keeps the path check in CAMERA_CHECK."""
    global CAMERA_CHECK
    ox, oy, oz = FLIGHT["offset_to_blender"]
    place = Place((ox, oy), 0.0, oz)
    dirs = [Vector((a, b, c)).normalized() for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c]
    for person in people.values():
        person.show(False)
    try:
        nearest, inside, close, seen = [], [], 0, 0
        for f in range(N):
            ex, ey = place.xy(EYE[f])
            eye = Vector((ex, ey, place.z0 + EYE[f][2]))
            near = 2.0
            for d in dirs:
                hit = cast(eye, d, 2.0)
                if hit is not None:
                    near = min(near, (hit[0] - eye).length)
            nearest.append(round(near, 3))
            close += near < 0.3
            back = 0
            for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((0, 0, -1))):
                hit = cast(eye, d, 200.0)
                back += hit is not None and hit[1].dot(d) > 0     # a back face first: the ray started inside a closed shape
            if back >= 4:
                inside.append(f)
            wx, wy = place.xy(tracks[WATCH].frames[f]["xy"])
            seen += clear_line(eye, (wx, wy, person_z(WATCH, f, place) + CHEST_M))
    finally:
        for person in people.values():
            person.show(True)
    CAMERA_CHECK = {"frames": N, "nearest_geometry_m_min": min(nearest), "nearest_geometry_m_median": sorted(nearest)[N // 2],
                    "frames_within_0.3_m": close, "frames_inside_geometry": len(inside), "inside_frames": inside[:50],
                    "watched_chest_in_sight": round(seen / N, 3)}
    print("CAMERA CHECK", json.dumps(CAMERA_CHECK), flush=True)
    if inside:
        raise SystemExit(f"the logged camera path is inside Blender geometry in {len(inside)} frames (first {inside[0]})")
    return place, 0, seen / N


CAMERA_CHECK = None


# ---------- per-frame posing ----------
ground_cache = {}


def person_z(pid, f, place):
    """Ground under a person at frame f, following the surface they stand on."""
    key = (pid, f)
    if key not in ground_cache:
        prev = ground_cache.get((pid, f - 1), place.z0)
        x, y = place.xy(tracks[pid].frames[f]["xy"])
        z = ground_at(x, y, prev)
        ground_cache[key] = prev if z is None else z
    return ground_cache[key]


def pose_people(f, place):
    for pid, person in people.items():
        fr = tracks[pid].frames[f]
        person.mocap(fr["points"], clips.joints)
        person.stand_on_ground(place.xy(fr["xy"]), place.heading(fr["heading"]))
        person.rig.location.z += person_z(pid, f, place)
    bpy.context.view_layer.update()


def camera_at(f, place):
    """Drone camera eye and aim in the scene at frame f (clamped to the clip); aim height follows the watched person's ground."""
    f = min(max(f, 0), N - 1)
    ex, ey = place.xy(EYE[f])
    lx, ly = place.xy(LOOK[f])
    base = place.z0 if FLIGHT else person_z(WATCH, f, place)    # flight: the aim point is a logged position too
    return Vector((ex, ey, place.z0 + EYE[f][2])), Vector((lx, ly, base + LOOK[f][2]))


def camera_matrix(eye, look):
    return Matrix.Translation(eye) @ (look - eye).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def set_camera(f, place):
    """Place the camera; with a shutter, key it at the frames before and after so the renderer blurs its movement."""
    cam.animation_data_clear()
    if args.shutter > 0:
        prev = None
        for k in (-1, 1, 0):                 # the current frame last, so the camera also stands there now
            eye, look = camera_at(f + k, place)
            cam.location = eye
            e = (look - eye).to_track_quat("-Z", "Y").to_euler()
            if prev is not None:
                e.make_compatible(prev)
            prev = e
            cam.rotation_euler = e
            cam.keyframe_insert("location", frame=F0 + k)
            cam.keyframe_insert("rotation_euler", frame=F0 + k)
        bpy.context.view_layer.update()
    else:
        aim(cam, *camera_at(f, place))


def project_points(points, eye, look):
    """Pixel positions (x right, y down) of world points seen from eye toward look; None where behind the camera."""
    dg = bpy.context.evaluated_depsgraph_get()
    K = np.array(cam.calc_matrix_camera(dg, x=W, y=H))
    V = np.array(camera_matrix(eye, look).inverted())
    p = np.c_[points, np.ones(len(points))] @ (K @ V).T
    ok = p[:, 3] > 1e-6
    u = (p[:, 0] / np.where(ok, p[:, 3], 1) + 1) / 2 * W
    v = (1 - (p[:, 1] / np.where(ok, p[:, 3], 1) + 1) / 2) * H
    return np.c_[u, v], ok


def person_points(person, stride=6):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for obj in (person.top, person.under, *getattr(person, "extras", [])):
        ev = obj.evaluated_get(dg)
        co = np.empty(len(ev.data.vertices) * 3)
        ev.data.vertices.foreach_get("co", co)
        m = np.array(ev.matrix_world)
        pts.append(co.reshape(-1, 3)[::stride] @ m[:3, :3].T + m[:3, 3])
    return np.vstack(pts)


def exposure_at(f, keys):
    """Metered exposure every 2 s, followed with a 1 s lag (first-order), starting at the first meter reading."""
    fs, stops = np.array([k[0] for k in keys], float), np.array([k[1] for k in keys], float)
    e = stops[0]
    a = 1 - math.exp(-1 / (1.0 * FPS))
    for g in range(f + 1):
        e += (float(np.interp(g, fs, stops)) - e) * a
    return round(e, 3)


def add_props(place):
    for k, prop in enumerate(scenario.get("props", [])):
        if prop["kind"] != "post":
            raise SystemExit(f"unknown prop kind {prop['kind']}")
        x, y = place.xy(prop["at"])
        z = ground_at(x, y, place.z0) or place.z0
        bpy.ops.mesh.primitive_cylinder_add(radius=prop["radius"], depth=prop["height"], location=(x, y, z + prop["height"] / 2), vertices=24)
        obj = bpy.context.object
        obj.name = f"video_prop_{k}"
        mat = bpy.data.materials.new(f"video_prop_{k}")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (0.09, 0.06, 0.04, 1)
        bsdf.inputs["Roughness"].default_value = 0.9
        obj.data.materials.append(mat)


# ---------- renderer, sky, weather ----------
sky = Sky(scene)
setup_cycles(args.samples, W, H)
if FLIGHT or args.no_persistent:    # flight renders crashed in Cycles' object sync every 11-12 frames with it on
    scene.render.use_persistent_data = False
scene.view_settings.view_transform, scene.view_settings.look = "AgX", "None"
cam = new_camera("video_cam", FOV_DEG)
scene.camera = cam
from weather import OVERCAST_ONLY, Weather  # noqa: E402

weather = Weather(scene, cam, sky, W, H)
wkind = scenario.get("weather", "clear")
if wkind not in ("clear", "haze", "fog", "rain", "snow", "dawn_dusk", "high_sun"):
    raise SystemExit(f"unknown weather {wkind}")
plan_file = CLIP / "plan.json"


def setup_light(plan_sky):
    """Sky and weather for the clip; the weather draws from its own stream, so the same seed gives the same weather."""
    sky.use(plan_sky["sky"], plan_sky["sun_azimuth"])
    wmeta = weather.apply(wkind, random.Random(SEED + 7919), plan_sky["sky"], plan_sky["sun_azimuth"], "test")
    return wmeta


def write_json(path, data):
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, indent=1))
    for _ in range(50):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.2)
    raise RuntimeError(f"could not replace {path}")


if args.plan:
    t = time.time()
    found = flight_place() if FLIGHT else find_place()
    if found is None:
        raise SystemExit(f"NO PLACE for {scenario['name']} in {NAME}")
    place, attempts, seen = found
    search_s = round(time.time() - t, 1)
    for person in people.values():                 # every person's ground height for every frame, people hidden
        person.show(False)
    ground_table = {pid: [round(person_z(pid, f, place), 4) for f in range(N)] for pid in people}
    for person in people.values():
        person.show(True)
    light = rng.choices(["sun", "low_sun", "overcast"], [0.35, 0.35, 0.30])[0]
    if wkind in OVERCAST_ONLY:
        light = "overcast"
    plan_sky = {"sky": rng.choice(pool(light, "testing")), "sun_azimuth": round(rng.uniform(0, 360), 1)}
    wmeta = setup_light(plan_sky)
    add_props(place)
    keys = []
    for f in list(range(0, N, 2 * FPS)) + [N - 1]:
        pose_people(f, place)
        aim(cam, *camera_at(f, place))
        if weather.particles:
            weather.refresh_particles(random.Random(SEED * 1000 + f))
        scene.view_settings.exposure = keys[-1][1] if keys else 0.0
        keys.append([f, auto_expose(CLIP / "_meter.png")])
    (CLIP / "_meter.png").unlink(missing_ok=True)
    plan = {"scenario": scenario["name"], "scene": NAME, "frames": N, "fps": FPS, "seed": SEED,
            "place": {"origin": [round(v, 3) for v in place.origin], "theta_deg": round(math.degrees(place.theta), 2),
                      "z0": round(place.z0, 3), "attempts": attempts, "watched_in_sight": round(seen, 2), "search_seconds": search_s},
            "sky": plan_sky["sky"], "light": kind_of(plan_sky["sky"]), "sun_azimuth": plan_sky["sun_azimuth"], "weather": wmeta,
            "exposure_keys": keys, "ground_z": ground_table, "people": looks, "codes": code_of, "watch": WATCH,
            "camera": {"max_speed": round(campath.max_speed, 2), "acc_99th": round(campath.max_acc, 2)},
            "render": {"width": W, "height": H, "samples": args.samples, "shutter": args.shutter, "view_transform": "AgX", "fov_deg": round(FOV_DEG, 2)},
            "label_rule": RULE, "label_rule_from": str(Path(args.rule).relative_to(HERE)) if Path(args.rule).is_relative_to(HERE) else args.rule}
    if FLIGHT:
        plan["flight"] = {"log": str(Path(args.flight).resolve()), "world": FLIGHT["world"], "offset_to_blender": FLIGHT["offset_to_blender"],
                          "sim_s": [FLIGHT["frames"][0]["sim_s"], FLIGHT["frames"][-1]["sim_s"]]}
        plan["camera_check"] = CAMERA_CHECK
    write_json(plan_file, plan)
    (CLIP / "scenario.json").write_text(json.dumps(scenario, indent=1))
    print("PLAN", scenario["name"], NAME, "attempts", attempts, "in sight", round(seen, 2), "sky", plan_sky["sky"],
          "exposure", [k[1] for k in keys], round(time.time() - start_time, 1), "s", flush=True)
    raise SystemExit(0)

# ---------- frames ----------
plan = json.loads(plan_file.read_text())
if plan["frames"] != N or plan["seed"] != SEED or plan["people"] != json.loads(json.dumps(looks)):
    raise SystemExit("plan.json does not match this scenario (re-run --plan)")
place = Place(plan["place"]["origin"], math.radians(plan["place"]["theta_deg"]), plan["place"]["z0"])
for pid, zs in plan.get("ground_z", {}).items():     # plans from 2026-12-05 13:20 on: no ray casts while rendering
    ground_cache.update({(pid, f): z for f, z in enumerate(zs)})
if FLIGHT:
    # the cheaper-render options of this folder: written by the first frames run, and every later run must match
    options = {"width": W, "height": H, "scale": args.scale, "samples": args.samples, "grass_percent": args.grass, "grass": GRASS,
               "shutter": args.shutter, "persistent_data": False}
    opt_file = CLIP / "flight_render.json"
    if opt_file.exists():
        old = json.loads(opt_file.read_text())
        if {k: old.get(k) for k in options} != json.loads(json.dumps(options)):
            raise SystemExit(f"this folder was rendered with {old}; these options differ: {options}")
    else:
        write_json(opt_file, options)
wmeta = setup_light(plan)
if wmeta.get("beta_per_m") != plan["weather"].get("beta_per_m"):
    raise SystemExit("weather differs from the plan")
add_props(place)
if args.shutter > 0:
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = args.shutter
(CLIP / "frames").mkdir(exist_ok=True)
(CLIP / "id").mkdir(exist_ok=True)
first, count = args.frames
last = min(N, first + count)
part = CLIP / f"truth_part_{first:05d}.json"
records = {r["frame"]: r for r in json.loads(part.read_text())["frames"]} if part.exists() else {}
shown = [(code_of[pid], people[pid]) for pid in people]


def heading_to_camera(person_heading, xy, eye):
    toward = math.degrees(math.atan2(eye.y - xy[1], eye.x - xy[0])) + 90
    return round(((person_heading - toward + 180) % 360) - 180, 1)


for f in (sorted({int(v) for v in args.frame_list.split(",")}) if args.frame_list else range(first, last)):
    frame_png, id_png = CLIP / "frames" / f"frame_{f:05d}.png", CLIP / "id" / f"id_{f:05d}.png"
    if f in records and frame_png.exists() and id_png.exists():
        continue
    t = time.time()
    pose_people(f, place)
    set_camera(f, place)
    eye, look = camera_at(f, place)
    if weather.particles:
        weather.refresh_particles(random.Random(SEED * 1000 + f))
    scene.view_settings.exposure = exposure_at(f, plan["exposure_keys"])
    render_to(frame_png)
    render_s = round(time.time() - t, 2)
    t = time.time()
    with weather.suspended():
        ids, area, printed = id_pass(shown, id_png, TEXTURES)
    id_s = round(time.time() - t, 2)
    rows = []
    for pid, person in people.items():
        code, fr = code_of[pid], tracks[pid].frames[f]
        xy = place.xy(fr["xy"])
        z = person_z(pid, f, place)
        chest = Vector((xy[0], xy[1], z + CHEST_M))
        pix, front = project_points(person_points(person), eye, look)
        row = {"id": pid, "role": looks[pid]["role"], "body": looks[pid]["body"], "code": code, "target": looks[pid]["role"] == "target",
               "xy": [round(v, 3) for v in xy], "ground_z": round(z, 3), "heading_to_camera_deg": heading_to_camera(place.heading(fr["heading"]), xy, eye),
               "distance_m": round((chest - eye).length, 2), "motion": fr["kind"], "clip": fr["clip"],
               "transmittance": weather.transmittance((chest - eye).length, wmeta)}
        if front.all():
            box = [max(0.0, pix[:, 0].min()), max(0.0, pix[:, 1].min()), min(float(W), pix[:, 0].max()), min(float(H), pix[:, 1].max())]
            row["box_full"] = [round(float(b), 1) for b in box] if box[2] > box[0] and box[3] > box[1] else None
        # image motion of the chest over the shutter: from the frame before to the frame after, scaled to the open time
        ends = []
        for k in (-1, 1):
            g = min(max(f + k, 0), N - 1)
            gxy = place.xy(tracks[pid].frames[g]["xy"])
            ends.append(project_points(np.array([[gxy[0], gxy[1], person_z(pid, g, place) + CHEST_M]]), *camera_at(g, place))[0][0])
        row["blur_px"] = round(float(np.linalg.norm(ends[1] - ends[0]) / 2 * args.shutter), 2)
        mine = ids == code
        n = int(mine.sum())
        row["pixels"] = n
        if n:
            ys, xs = np.nonzero(mine)
            x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
            row["box_visible"] = [x0, y0, x1, y1]
            row["area_px"], row["print_px"] = int((area & mine).sum()), int((printed & mine).sum())
            side = max(x1 - x0, y1 - y0, 1)
            s = (128 / side) ** 2
            sub = ids[y0:y1, x0:x1]
            row.update({"side_px": side, "area_128": round(float((area[y0:y1, x0:x1] & mine[y0:y1, x0:x1]).sum() * s), 1),
                        "print_128": round(float((printed[y0:y1, x0:x1] & mine[y0:y1, x0:x1]).sum() * s), 1),
                        "overlap": round(float(((sub >= 0) & (sub != code)).sum() / max(1, sub.size)), 3)})
            if row["area_128"] < RULE["min_area_128"]:
                label = "cant_tell"
            elif row["target"]:
                eff = row["print_128"]
                if RULE.get("effective_print"):
                    eff = eff * row["transmittance"] / (1 + row["blur_px"] / RULE.get("blur_scale_px", 8))
                label = "target" if eff >= RULE["min_print_128"] else "cant_tell"
            else:
                label = "not_target"
            row["label"] = label
        else:
            row["label"] = "not_visible"
        rows.append(row)
    records[f] = {"frame": f, "camera": [round(v, 3) for v in eye], "look": [round(v, 3) for v in look],
                  "exposure_stops": scene.view_settings.exposure, "render_seconds": render_s, "id_seconds": id_s, "people": rows}
    if FLIGHT:                                 # the frame's simulation time and the logged drone pose (Gazebo frame)
        records[f]["flight"] = {"sim_s": FLIGHT["frames"][f]["sim_s"], "drone_gazebo": FLIGHT["frames"][f]["drone"]}
    write_json(part, {"first": first, "count": count, "pid": os.getpid(), "frames": [records[k] for k in sorted(records)]})
    print("FRAME", scenario["name"], f, render_s, id_s, " ".join(f"{r['id']}:{r['label']}" for r in rows), flush=True)
print("DONE", scenario["name"], first, last, round(time.time() - start_time, 1), "s", flush=True)
