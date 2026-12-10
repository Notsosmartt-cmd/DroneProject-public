"""Watch the walking figures of a Gazebo world through a fixed camera with the drone camera's lens, without PX4
(docs/SIM_PLAN.md phase 10, step 7). Run in WSL with the Gazebo that PX4 uses:

    python3 -I tools/figure_view.py sim/gazebo/worlds/scene_grass_trees_figures_mpfb.sdf \
        [--pose "0 0 2.74 0 0 0"] [--start 0] [--seconds 20] [--fps 5] [--out DIR]

Copies the world with one extra static camera (the flight profile's lens, picture size and tilt, sim/flight_profile.json;
default pose: the profile's hover height over the launch point plus the x500 camera's 0.242 m, facing the way the world
record says the drone starts; DRONE_CAM=stock gives PX4's own level mono_cam), starts a server on
its own partition (figureview), drawing on the graphics card as run_sim.sh does, and saves the camera's frames from
simulation time --start for --seconds at --fps as PPM files in --out (default sim/environments/figure_view/<world>/),
with the server's real-time factor each second in rtf.txt. Frame names carry the simulation time in milliseconds.
"""
import argparse
import json
import math
import os
import re
import signal
import subprocess
import threading
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import flight_profile  # noqa: E402

CAMERA = flight_profile.camera()                 # the flight profile's lens and tilt (DRONE_CAM=stock: PX4's mono_cam)
TRACK_H = flight_profile.load()["track"]["height_m"]
ap = argparse.ArgumentParser()
ap.add_argument("world")
ap.add_argument("--pose", default=None, help="camera pose x y z roll pitch yaw (Gazebo world frame)")
ap.add_argument("--start", type=float, default=0.0)
ap.add_argument("--seconds", type=float, default=20.0)
ap.add_argument("--fps", type=float, default=5.0)
ap.add_argument("--out", default=None)
args = ap.parse_args()
src = Path(args.world).resolve()
name = src.stem
record = src.with_suffix(".json")
yaw = 0.0
if args.pose is None and record.exists():
    fp = json.loads(record.read_text()).get("figure_paths", {})
    yaw = math.radians(90 - fp.get("drone_start_heading_deg_px4", 90))       # PX4 heading (from north) to Gazebo yaw
pose = args.pose or f"0 0 {TRACK_H + 0.242:.3f} 0 {math.radians(CAMERA['tilt_down_deg']):.4f} {yaw:.4f}"
out = Path(args.out) if args.out else REPO / "sim" / "environments" / "figure_view" / name
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("*.ppm"):
    old.unlink()

view_name = f"{name}_view"
text = src.read_text(encoding="utf-8")
text = re.sub(r'<world name="[^"]+">', f'<world name="{view_name}">', text, count=1)
cam = f"""    <model name="figure_view_cam"><static>true</static><pose>{pose}</pose><link name="link">
      <sensor name="camera" type="camera"><topic>figure_view/camera</topic>
        <camera><horizontal_fov>{CAMERA['hfov_rad']:.4f}</horizontal_fov><image><width>{CAMERA['width']}</width><height>{CAMERA['height']}</height></image>
          <clip><near>0.1</near><far>300</far></clip></camera>
        <always_on>1</always_on><update_rate>{max(args.fps, 1.0):.1f}</update_rate></sensor></link></model>
"""
if "gz-sim-sensors-system" not in text:
    cam = ('    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>\n'
           + cam)
text = text.replace("</world>", cam + "  </world>", 1)
world = src.parent / f"{view_name}.sdf"
world.write_text(text, encoding="utf-8", newline="\n")

env = dict(os.environ, GZ_PARTITION="figureview",
           GZ_SIM_RESOURCE_PATH=f"{REPO / 'sim' / 'gazebo' / 'models'}:" + os.environ.get("GZ_SIM_RESOURCE_PATH", ""))
words = subprocess.run(["bash", "-c", f'. "{REPO}/sim/gazebo/mesa_env.sh"; printf "%s\\n" "${{MESA_GPU_ENV[@]}}"'],
                       capture_output=True, text=True, check=True).stdout.splitlines()
env.update(GALLIUM_DRIVER="d3d12", MESA_D3D12_DEFAULT_ADAPTER_NAME="AMD", **dict(w.split("=", 1) for w in words if "=" in w))
os.environ["GZ_PARTITION"] = "figureview"
from gz.msgs10.image_pb2 import Image  # noqa: E402
from gz.msgs10.world_stats_pb2 import WorldStatistics  # noqa: E402
from gz.transport13 import Node  # noqa: E402

lock = threading.Lock()
state = {"last_saved": -1e9, "saved": 0, "frames": 0, "rtf": [], "sim": 0.0}


def on_image(msg):
    t = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9
    with lock:
        state["frames"] += 1
        if t < args.start or t > args.start + args.seconds or t - state["last_saved"] < 1.0 / args.fps - 1e-3:
            return
        state["last_saved"] = t
        state["saved"] += 1
    with open(out / f"f{int(round(t * 1000)):07d}.ppm", "wb") as f:
        f.write(b"P6\n%d %d\n255\n" % (msg.width, msg.height))
        f.write(msg.data)


def on_stats(msg):
    t = msg.sim_time.sec + msg.sim_time.nsec * 1e-9
    with lock:
        if t - state["sim"] >= 1.0:
            state["sim"] = t
            state["rtf"].append((round(t, 1), round(msg.real_time_factor, 3)))


server = subprocess.Popen(["gz", "sim", "-s", "-r", str(world)], env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True)
node = Node()
node.subscribe(Image, "/figure_view/camera", on_image)
node.subscribe(WorldStatistics, f"/world/{view_name}/stats", on_stats)
try:
    t0 = time.monotonic()
    while time.monotonic() - t0 < 240:
        with lock:
            if state["sim"] > args.start + args.seconds + 0.5 or (state["frames"] and state["last_saved"] > args.start + args.seconds - 1.0 / args.fps):
                break
        time.sleep(0.5)
    try:                                               # what the server was really started with (ps shows no environment)
        drawn_with = dict(kv.split("=", 1) for kv in open(f"/proc/{server.pid}/environ").read().split(chr(0)) if "=" in kv).get("GALLIUM_DRIVER", "unset")
    except OSError:
        drawn_with = "unknown"
finally:
    server.send_signal(signal.SIGTERM)
    try:
        log, _ = server.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        server.kill()
        log, _ = server.communicate()
    world.unlink(missing_ok=True)
(out / "rtf.txt").write_text("\n".join(f"{t} {r}" for t, r in state["rtf"]) + "\n")
(out / "server.log").write_text(log)
rtfs = [r for t, r in state["rtf"] if t > 3]
notes = [line for line in log.splitlines() if re.search(r"rror|arn", line)][:15]
print(f"{name}: camera at {pose}; {state['frames']} frames, saved {state['saved']} to {out}; real-time factor after 3 s "
      f"mean {sum(rtfs) / max(1, len(rtfs)):.3f}, lowest {min(rtfs) if rtfs else float('nan'):.3f}; server GALLIUM_DRIVER={drawn_with}")
for line in notes:
    print("  server: " + line)
