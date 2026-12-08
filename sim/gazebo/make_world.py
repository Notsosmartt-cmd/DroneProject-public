"""Build the project's Gazebo world and its walking-figure models.

    python -I sim/gazebo/make_world.py          (Windows or WSL; standard library only)

Inputs: the Gazebo Fuel model "actor" by Mingfei (CC BY 4.0), downloaded to
sources/downloads/gazebo_fuel/actor/model/ (not in git).
Outputs:
  sim/gazebo/models/actor_blue/   walking figure with the sweater recoloured royal blue (the target)
  sim/gazebo/models/actor_green/  the same figure unchanged, green sweater (the crosser)
  sim/gazebo/worlds/shirt_lawn.sdf
The model meshes are generated and stay out of git; the world file is kept in git.

Layout (Gazebo world frame, x forward from the take-off point, y left, metres):
  drone takes off at the origin facing +x (PX4's default spawn);
  target walks an arc of radius 9 m from -35 to +35 degrees and back, about 1 m/s;
  crosser walks the line x = 4.5 from y = -7 to +7 and back, about 1.3 m/s, between drone and target;
  a 0.8 x 1.2 x 2 m box at (6.5, 2.5) hides the target for about 1.8 s, twice per lap, seen from a 2.5 m hover at
  the origin (computed with tools/actor_truth.py). The first box (0.8 x 1.6 m at 6.5, 4.0) sat at the end of the arc
  and hid the target for 4.2 s, longer than the node's 3 s timeout; moved in phase 5.
"""
import math
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "sources" / "downloads" / "gazebo_fuel" / "actor" / "model"
MODELS = REPO / "sim" / "gazebo" / "models"
WORLD = REPO / "sim" / "gazebo" / "worlds" / "shirt_lawn.sdf"

# walk.dae colours are linear RGB. Royal blue is sRGB (65, 105, 225), hue about 225 degrees.
SWEATER_GREEN = "0.09837106 0.254824 0.07500499 1"


def srgb_to_linear(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


ROYAL_BLUE = " ".join(f"{srgb_to_linear(v):.6f}" for v in (65, 105, 225)) + " 1"

MODEL_CONFIG = """<?xml version="1.0"?>
<model>
  <name>{name}</name>
  <version>1.0</version>
  <sdf version="1.9">model.sdf</sdf>
  <author><name>Mingfei (Gazebo Fuel model "actor", CC BY 4.0); {note}</name></author>
  <description>Walking figure for the shirt-tracking simulation. Source: https://fuel.gazebosim.org/1.0/Mingfei/models/actor</description>
</model>
"""


def make_models():
    walk = (SRC / "meshes" / "walk.dae").read_text(encoding="utf-8")
    if walk.count(SWEATER_GREEN) != 2:  # ambient and diffuse of the sweater material
        raise SystemExit(f"expected the sweater colour twice in walk.dae, found {walk.count(SWEATER_GREEN)}")
    for name, text, note in (("actor_blue", walk.replace(SWEATER_GREEN, ROYAL_BLUE), "sweater recoloured royal blue"),
                             ("actor_green", walk, "unchanged")):
        d = MODELS / name
        (d / "meshes").mkdir(parents=True, exist_ok=True)
        (d / "meshes" / "walk.dae").write_text(text, encoding="utf-8", newline="\n")
        (d / "model.config").write_text(MODEL_CONFIG.format(name=name, note=note), encoding="utf-8")
        shutil.copyfile(SRC / "model.sdf", d / "model.sdf")


def waypoint(t, x, y, yaw):
    return f"          <waypoint><time>{t:.2f}</time><pose>{x:.3f} {y:.3f} 1.0 0 0 {yaw:.4f}</pose></waypoint>"


def densify(points, step=0.25):
    """Add points every `step` metres. Gazebo smooths an actor's motion between waypoints (it eases in and out
    of long legs), so dense waypoints keep it on the straight-line timing that tools/actor_truth.py assumes."""
    out = [points[0]]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, math.ceil(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(1, n + 1)]
    return out


def path_waypoints(points, speed, turn_s=1.0):
    """points: list of (x, y). Walk them in order, turn on the spot, walk back, and end facing the start."""
    out, t = [], 0.0
    points = densify(points)
    legs = points + points[-2::-1]
    for i, (x, y) in enumerate(legs):
        if i + 1 < len(legs):
            nx, ny = legs[i + 1]
            yaw = math.atan2(ny - y, nx - x)
        if i > 0:
            px, py = legs[i - 1]
            t += math.hypot(x - px, y - py) / speed
            prev_yaw = math.atan2(y - py, x - px)
            out.append(waypoint(t, x, y, prev_yaw))
            if abs(math.remainder(yaw - prev_yaw, 2 * math.pi)) > 0.5:  # turnaround
                t += turn_s
                out.append(waypoint(t, x, y, yaw))
        else:
            out.append(waypoint(t, x, y, yaw))
    first_yaw = math.atan2(legs[1][1] - legs[0][1], legs[1][0] - legs[0][0])
    if abs(math.remainder(first_yaw - prev_yaw, 2 * math.pi)) > 0.5:  # turn back to the start heading before the loop repeats
        t += turn_s
        out.append(waypoint(t, legs[-1][0], legs[-1][1], first_yaw))
    return out, t


def timeline_waypoints(steps, turn_s=1.0):
    """steps: ("walk", [(x, y), ...], speed) or ("stand", yaw, seconds) or ("face", yaw). Walks face their direction
    of travel; a heading change of more than 0.5 rad turns on the spot for turn_s first. Used by the phase 6 world,
    where the target stops, faces the drone, then turns its back (SIM_PLAN phase 6)."""
    out, t, x, y, yaw = [], 0.0, None, None, None

    def turn_to(new_yaw):
        nonlocal t, yaw
        if yaw is not None and abs(math.remainder(new_yaw - yaw, 2 * math.pi)) > 0.5:
            t += turn_s
            out.append(waypoint(t, x, y, new_yaw))
        yaw = new_yaw

    for step in steps:
        if step[0] == "walk":
            pts = densify(step[1])
            if x is None:
                x, y = pts[0]
                yaw = math.atan2(pts[1][1] - y, pts[1][0] - x)
                out.append(waypoint(t, x, y, yaw))
            for nx, ny in pts[1:]:
                heading = math.atan2(ny - y, nx - x)
                turn_to(heading)
                t += math.hypot(nx - x, ny - y) / step[2]
                x, y = nx, ny
                out.append(waypoint(t, x, y, yaw))
        elif step[0] == "stand":
            turn_to(step[1])
            t += step[2]
            out.append(waypoint(t, x, y, yaw))
        elif step[0] == "face":
            turn_to(step[1])
    return out, t


def actor_xml(name, model, wps, period, delay=0.0):
    uri = f"model://{model}/meshes/walk.dae"
    return f"""    <!-- {name}: loop of {period:.1f} s -->
    <actor name="{name}">
      <skin><filename>{uri}</filename><scale>1.0</scale></skin>
      <animation name="walking"><filename>{uri}</filename><interpolate_x>true</interpolate_x></animation>
      <script>
        <loop>true</loop>
        <delay_start>{delay:.1f}</delay_start>
        <auto_start>true</auto_start>
        <trajectory id="0" type="walking">
{chr(10).join(wps)}
        </trajectory>
      </script>
    </actor>"""


def actor(name, model, points, speed, delay=0.0):
    wps, period = path_waypoints(points, speed)
    uri = f"model://{model}/meshes/walk.dae"
    return f"""    <!-- {name}: loop of {period:.1f} s -->
    <actor name="{name}">
      <skin><filename>{uri}</filename><scale>1.0</scale></skin>
      <animation name="walking"><filename>{uri}</filename><interpolate_x>true</interpolate_x></animation>
      <script>
        <loop>true</loop>
        <delay_start>{delay:.1f}</delay_start>
        <auto_start>true</auto_start>
        <trajectory id="0" type="walking">
{chr(10).join(wps)}
        </trajectory>
      </script>
    </actor>"""


def box(name, x, y, sx, sy, sz, rgb):
    geom = f"<geometry><box><size>{sx} {sy} {sz}</size></box></geometry>"
    return f"""    <model name="{name}">
      <static>true</static>
      <pose>{x} {y} {sz / 2} 0 0 0</pose>
      <link name="link">
        <collision name="collision">{geom}</collision>
        <visual name="visual">{geom}<material><diffuse>{rgb} 1</diffuse><ambient>{rgb} 1</ambient></material></visual>
      </link>
    </model>"""


WORLD_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<!-- Generated by sim/gazebo/make_world.py; edit that script, not this file.
     Based on PX4 v1.18.0 Tools/simulation/gz/worlds/lawn.sdf (physics, lights, ground, Zurich coordinates).
     Walking figures: Gazebo Fuel model "actor" by Mingfei, CC BY 4.0. -->
<sdf version="1.9">
  <world name="{world_name}">
    <physics type="ode">
      <max_step_size>0.004</max_step_size>
      <real_time_factor>1.0</real_time_factor>
      <real_time_update_rate>250</real_time_update_rate>
    </physics>
    <gravity>0 0 -9.8</gravity>
    <magnetic_field>6e-06 2.3e-05 -4.2e-05</magnetic_field>
    <atmosphere type="adiabatic"/>
    <scene>
      <sky><clouds><speed>12</speed></clouds></sky>
      <grid>false</grid>
      <ambient>0.5 0.5 0.5 0.3</ambient>
      <background>0.3 0.3 0.3 0.3</background>
      <shadows>true</shadows>
    </scene>
    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry><plane><normal>0 0 1</normal><size>1 1</size></plane></geometry>
          <surface>
            <friction><ode><mu>0.6</mu><mu2>0.6</mu2></ode></friction>
            <bounce/>
            <contact><collide_bitmask>65535</collide_bitmask><ode><min_depth>0.005</min_depth><kp>1e8</kp></ode></contact>
          </surface>
        </collision>
        <visual name="visual">
          <cast_shadows>false</cast_shadows>
          <geometry><plane><normal>0 0 1</normal><size>400 400</size></plane></geometry>
          <material><diffuse>0.6 1.0 0.25 0.5</diffuse><specular>0 0 0 0</specular><emissive>0 0 0 0</emissive></material>
        </visual>
      </link>
    </model>
    <light name="sunUTC" type="directional">
      <pose>0 0 500 0 -0 0</pose>
      <cast_shadows>true</cast_shadows>
      <intensity>1</intensity>
      <direction>0.001 0.625 -0.78</direction>
      <diffuse>0.904 0.904 0.904 1</diffuse>
      <specular>0.271 0.271 0.271 1</specular>
      <attenuation><range>2000</range><linear>0</linear><constant>1</constant><quadratic>0</quadratic></attenuation>
    </light>
    <light type="directional" name="sun_2">
      <cast_shadows>true</cast_shadows>
      <pose>200 200 200 0 0 0</pose>
      <diffuse>0.5 0.5 0.5 0.3</diffuse>
      <specular>0.2 0.2 0.2 0.3</specular>
      <attenuation><range>2000</range><constant>1</constant><linear>0</linear><quadratic>0</quadratic></attenuation>
      <direction>0.01 0.01 -0.9</direction>
    </light>
    <spherical_coordinates>
      <surface_model>EARTH_WGS84</surface_model>
      <world_frame_orientation>ENU</world_frame_orientation>
      <latitude_deg>47.397971057728974</latitude_deg>
      <longitude_deg>8.546163739800146</longitude_deg>
      <elevation>0</elevation>
    </spherical_coordinates>

{objects}

{actors}
  </world>
</sdf>
"""


def main():
    make_models()
    r = 9.0
    arc = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-35, 36, 5)]
    crossing = [(4.5, -7.0), (4.5, 7.0)]
    actors = "\n".join([actor("target_blue", "actor_blue", arc, 1.0),
                        actor("crosser_green", "actor_green", crossing, 1.3, delay=3.0)])
    objects = "\n".join([box("hide_box", 6.5, 2.5, 0.8, 1.2, 2.0, "0.45 0.42 0.38"),
                         box("far_box", 14.0, -3.0, 1.0, 1.0, 1.0, "0.35 0.35 0.40")])
    WORLD.parent.mkdir(parents=True, exist_ok=True)
    WORLD.write_text(WORLD_TEMPLATE.format(world_name="shirt_lawn", objects=objects, actors=actors),
                     encoding="utf-8", newline="\n")

    # Phase 6 world: the same arc and crosser, but at each end of the arc the target walks 2.5 m toward the
    # drone, stands facing it 3 s, turns its back, walks back out and stands facing away 8 s (about 11 s with its back
    # to the camera per turnaround, two per lap) for the lock-and-remember tests.
    def radial(angle_deg, r0, r1):
        a = math.radians(angle_deg)
        return [(r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a))]

    def turnaround(angle_deg):
        out_yaw = math.radians(angle_deg)  # facing away from the drone at the origin
        return [("walk", radial(angle_deg, r, r - 2.5), 0.8), ("stand", out_yaw + math.pi, 3.0),
                ("walk", radial(angle_deg, r - 2.5, r), 0.8), ("stand", out_yaw, 8.0)]

    steps = ([("walk", arc, 1.0)] + turnaround(35) + [("walk", arc[::-1], 1.0)] + turnaround(-35))
    wps, period = timeline_waypoints(steps)
    turns_actors = "\n".join([actor_xml("target_blue", "actor_blue", wps, period),
                              actor("crosser_green", "actor_green", crossing, 1.3, delay=3.0)])
    # Hiding box narrowed from 1.2 m to 0.7 m across for this world: the detector loses a partly hidden figure well
    # before its torso point is covered, so the 1.2 m box hid the target from the detector for about 3 s (up to
    # 3.4 s, longer than the node's 3 s timeout), against the planned 2 s (phase 6 runs, 2026-12-05).
    turns_objects = "\n".join([box("hide_box", 6.5, 2.5, 0.8, 0.7, 2.0, "0.45 0.42 0.38"),
                                box("far_box", 14.0, -3.0, 1.0, 1.0, 1.0, "0.35 0.35 0.40")])
    turns = WORLD.parent / "shirt_turns.sdf"
    turns.write_text(WORLD_TEMPLATE.format(world_name="shirt_turns", objects=turns_objects, actors=turns_actors),
                     encoding="utf-8", newline="\n")
    print(f"royal blue (linear) {ROYAL_BLUE}; wrote {WORLD.relative_to(REPO)}, {turns.relative_to(REPO)} "
          f"(target lap {period:.1f} s) and models in {MODELS.relative_to(REPO)}")


if __name__ == "__main__":
    main()
