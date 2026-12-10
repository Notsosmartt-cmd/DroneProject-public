"""Look at a walking-figure model in Gazebo: one copy standing, one walking, seen by a fixed camera
(docs/SIM_PLAN.md phase 10, step 7). Run in WSL with the Gazebo that PX4 uses (no PX4 needed):

    python3 -I tools/figure_check.py [--model person_shirt] [--dae meshes/walk.dae] [--seconds 6]

Writes sim/gazebo/worlds/scene_figure_check.sdf: the model's COLLADA file as two actors on the lawn, one walking a 6 m
line across the view 6 m ahead at 1.2 m/s and back, one standing still 4 m ahead (a trajectory that does not move), and a camera
with the drone camera's lens 2.5 m up looking at them. Starts a server on its own partition (figurecheck), drawing on
the graphics card as run_sim.sh does, saves frames 1 s apart to sim/environments/figure_check/<model>_<n>.ppm, stops.
"""
import argparse
import os
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "sim" / "gazebo"))
import make_world  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="person_shirt")
ap.add_argument("--dae", default="meshes/walk.dae", help="path of the COLLADA file inside the model folder")
ap.add_argument("--animation", default="", help="name of the animation inside the file (empty: the first)")
ap.add_argument("--seconds", type=int, default=6)
args = ap.parse_args()
OUT = REPO / "sim" / "environments" / "figure_check"
OUT.mkdir(parents=True, exist_ok=True)
uri = f"model://{args.model}/{args.dae}"


def actor(name, wps):
    anim_name = f' name="{args.animation}"' if args.animation else ' name="walking"'
    return f"""    <actor name="{name}">
      <skin><filename>{uri}</filename><scale>1.0</scale></skin>
      <animation{anim_name}><filename>{uri}</filename><interpolate_x>false</interpolate_x></animation>
      <script><loop>true</loop><delay_start>0</delay_start><auto_start>true</auto_start>
        <trajectory id="0" type="walking">
{chr(10).join(wps)}
        </trajectory></script>
    </actor>"""


def wp(t, x, y, yaw):
    return f"          <waypoint><time>{t:.2f}</time><pose>{x:.3f} {y:.3f} 0 0 0 {yaw:.4f}</pose></waypoint>"


walk = [wp(0, 6, -3, 1.5708), wp(5, 6, 3, 1.5708), wp(6, 6, 3, -1.5708), wp(11, 6, -3, -1.5708), wp(12, 6, -3, 1.5708)]
stand = [wp(0, 4, 0.8, 3.1416), wp(10, 4, 0.8, 3.1416)]
cam = """    <model name="figure_cam"><static>true</static><pose>0 0 2.5 0 0.2 0</pose><link name="link">
      <sensor name="camera" type="camera"><topic>figure_check/camera</topic>
        <camera><horizontal_fov>1.74</horizontal_fov><image><width>1280</width><height>960</height></image><clip><near>0.1</near><far>300</far></clip></camera>
        <always_on>1</always_on><update_rate>30</update_rate></sensor></link></model>"""
plugins = """    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>"""
text = make_world.WORLD_TEMPLATE.format(world_name="scene_figure_check", objects=plugins + "\n" + cam,
                                        actors=actor("walking", walk) + "\n" + actor("standing", stand))
world = make_world.WORLD.parent / "scene_figure_check.sdf"
world.write_text(text, encoding="utf-8", newline="\n")

env = dict(os.environ, GZ_PARTITION="figurecheck", GZ_SIM_RESOURCE_PATH=f"{make_world.MODELS}:" + os.environ.get("GZ_SIM_RESOURCE_PATH", ""))
words = subprocess.run(["bash", "-c", f'. "{REPO}/sim/gazebo/mesa_env.sh"; printf "%s\\n" "${{MESA_GPU_ENV[@]}}"'],
                       capture_output=True, text=True, check=True).stdout.splitlines()
env.update(GALLIUM_DRIVER="d3d12", MESA_D3D12_DEFAULT_ADAPTER_NAME="AMD", **dict(w.split("=", 1) for w in words if "=" in w))
os.environ["GZ_PARTITION"] = "figurecheck"
from gz.msgs10.image_pb2 import Image  # noqa: E402
from gz.transport13 import Node  # noqa: E402

frames, lock = [], threading.Lock()


def on_image(msg):
    with lock:
        frames.append(msg)


server = subprocess.Popen(["gz", "sim", "-s", "-r", str(world)], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
node = Node()
node.subscribe(Image, "/figure_check/camera", on_image)
saved = []
try:
    t0 = time.monotonic()
    while not frames and time.monotonic() - t0 < 120:
        time.sleep(0.2)
    try:                                              # what the server was really started with (ps shows no environment)
        drawn_with = dict(kv.split("=", 1) for kv in open(f"/proc/{server.pid}/environ").read().split(chr(0)) if "=" in kv).get("GALLIUM_DRIVER", "unset")
    except OSError:
        drawn_with = "unknown"
    for k in range(args.seconds):
        time.sleep(1.0)
        with lock:
            msg = frames[-1] if frames else None
        if msg is not None:
            path = OUT / f"{args.model}_{k}.ppm"
            with open(path, "wb") as f:
                f.write(b"P6\n%d %d\n255\n" % (msg.width, msg.height))
                f.write(msg.data)
            saved.append(path.name)
finally:
    server.send_signal(signal.SIGTERM)
    try:
        out, _ = server.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        server.kill()
        out, _ = server.communicate()
errors = [line for line in out.splitlines() if "rror" in line or "arn" in line][:20]
print(f"{args.model}: {len(frames)} frames, saved {saved}; server GALLIUM_DRIVER={drawn_with}; server messages: {errors}")
