"""How fast Gazebo runs with textured tree meshes in view (docs/SIM_PLAN.md phase 10, step 3).

Run in WSL with the Gazebo that PX4 uses (system python3; no PX4 needed):

    python3 -I tools/tree_fps.py --models tree_a,tree_b [--trees 50,100,200] [--seconds 30] [--software] [--shapes]

For each tree count it writes sim/gazebo/worlds/scene_tree_test_<N>.sdf: N trees from the given models
(sim/gazebo/models/<model>/, written by sim/gazebo/export_trees.py) placed at random with a fixed seed over an
80 x 80 m square, none within 6 m of the middle or 2 m of each other, on a ground textured with Poly Haven's
forrest_ground_01 (CC0, sim/environments/polyhaven/textures). A fixed camera with the drone camera's settings (PX4's
mono_cam: 1280 x 960, 1.74 rad across, 30 frames per simulated second) stands 2.5 m above the middle looking along +x.
It starts a Gazebo server on its own partition (treefps), so it does not touch a PX4 simulation, waits for the first
frame, then measures for --seconds: the real-time factor and the camera frames per real second (as tools/gz_rate.py
does), and the server's processor use and memory. The server draws on the graphics card (the AMD card through
sim/gazebo/mesa_env.sh, as run_sim.sh --server-gpu does) unless --software is given. --shapes puts plain cylinders
(the layout copies' look) in place of the meshes, for comparison.

Output: one line per world, sim/environments/tree_test/results.json (appended) and the last frame of each run as
sim/environments/tree_test/<world>.ppm. Everything it writes is git-ignored.
"""
import argparse
import json
import math
import os
import random
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MODELS = REPO / "sim" / "gazebo" / "models"
WORLDS = REPO / "sim" / "gazebo" / "worlds"
OUT = REPO / "sim" / "environments" / "tree_test"
TEXTURE = REPO / "sim" / "environments" / "polyhaven" / "textures" / "forrest_ground_01" / "forrest_ground_01_diff_2k.jpg"

ap = argparse.ArgumentParser()
ap.add_argument("--models", default="", help="comma-separated model folder names under sim/gazebo/models")
ap.add_argument("--trees", default="50,100,200")
ap.add_argument("--seconds", type=float, default=30.0)
ap.add_argument("--software", action="store_true", help="server draws in software (llvmpipe) instead of on the card")
ap.add_argument("--shapes", action="store_true", help="plain trunk and crown cylinders instead of the meshes")
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--side", type=float, default=80.0, help="side of the square the trees stand in, metres")
ap.add_argument("--build-only", action="store_true")
args = ap.parse_args()


def ground_model():
    """A 200 m square of ground, the texture repeated every 4 m (Gazebo's plane has no texture scale)."""
    folder = MODELS / "tree_test_ground"
    (folder / "meshes").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TEXTURE, folder / "meshes" / TEXTURE.name)
    n, size, tile = 20, 200.0, 4.0
    v, vt, f = [], [], []
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -size / 2 + size * i / n, -size / 2 + size * j / n
            v.append(f"v {x:.2f} {y:.2f} 0")
            vt.append(f"vt {x / tile:.3f} {y / tile:.3f}")
    for i in range(n):
        for j in range(n):
            a, b, c, d = i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 2, i * (n + 1) + j + 2
            f += [f"f {a}/{a}/1 {b}/{b}/1 {c}/{c}/1", f"f {a}/{a}/1 {c}/{c}/1 {d}/{d}/1"]
    (folder / "meshes" / "ground.obj").write_text("\n".join(["mtllib ground.mtl", "usemtl ground"] + v + vt + ["vn 0 0 1"] + f) + "\n",
                                                  encoding="utf-8", newline="\n")
    (folder / "meshes" / "ground.mtl").write_text(f"newmtl ground\nKa 1 1 1\nKd 1 1 1\nKs 0 0 0\nmap_Kd {TEXTURE.name}\n",
                                                  encoding="utf-8", newline="\n")
    mesh = "<geometry><mesh><uri>model://tree_test_ground/meshes/ground.obj</uri></mesh></geometry>"
    (folder / "model.config").write_text('<?xml version="1.0"?>\n<model><name>tree_test_ground</name><version>1.0</version>'
                                         '<sdf version="1.9">model.sdf</sdf><description>Ground for tools/tree_fps.py; texture: '
                                         'Poly Haven forrest_ground_01, CC0</description></model>\n', encoding="utf-8")
    (folder / "model.sdf").write_text(f"""<?xml version="1.0"?>
<sdf version="1.9"><model name="tree_test_ground"><static>true</static><link name="link">
  <collision name="collision"><geometry><plane><normal>0 0 1</normal><size>200 200</size></plane></geometry></collision>
  <visual name="visual"><cast_shadows>false</cast_shadows>{mesh}</visual>
</link></model></sdf>
""", encoding="utf-8")


def shape_model():
    """The plain look of the layout copies: a brown trunk and a green crown cylinder."""
    folder = MODELS / "tree_shape"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "model.config").write_text('<?xml version="1.0"?>\n<model><name>tree_shape</name><version>1.0</version>'
                                         '<sdf version="1.9">model.sdf</sdf></model>\n', encoding="utf-8")
    (folder / "model.sdf").write_text("""<?xml version="1.0"?>
<sdf version="1.9"><model name="tree_shape"><static>true</static><link name="link">
  <collision name="trunk"><pose>0 0 1.5 0 0 0</pose><geometry><cylinder><radius>0.3</radius><length>3</length></cylinder></geometry></collision>
  <collision name="crown"><pose>0 0 6.5 0 0 0</pose><geometry><cylinder><radius>2.5</radius><length>7</length></cylinder></geometry></collision>
  <visual name="trunk"><pose>0 0 1.5 0 0 0</pose><geometry><cylinder><radius>0.3</radius><length>3</length></cylinder></geometry>
    <material><diffuse>0.33 0.23 0.15 1</diffuse><ambient>0.33 0.23 0.15 1</ambient></material></visual>
  <visual name="crown"><pose>0 0 6.5 0 0 0</pose><geometry><cylinder><radius>2.5</radius><length>7</length></cylinder></geometry>
    <material><diffuse>0.12 0.33 0.14 1</diffuse><ambient>0.12 0.33 0.14 1</ambient></material></visual>
</link></model></sdf>
""", encoding="utf-8")
    return ["tree_shape"]


WORLD = """<?xml version="1.0" encoding="UTF-8"?>
<!-- Generated by tools/tree_fps.py; not in git. {count} trees from {models} -->
<sdf version="1.9">
  <world name="{name}">
    <physics type="ode"><max_step_size>0.004</max_step_size><real_time_factor>1.0</real_time_factor><real_time_update_rate>250</real_time_update_rate></physics>
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>
    <gravity>0 0 -9.8</gravity>
    <scene><sky></sky><grid>false</grid><ambient>0.5 0.5 0.5 1</ambient><background>0.3 0.3 0.3 1</background><shadows>true</shadows></scene>
    <light name="sunUTC" type="directional">
      <pose>0 0 500 0 0 0</pose><cast_shadows>true</cast_shadows><intensity>1</intensity>
      <direction>0.001 0.625 -0.78</direction><diffuse>0.904 0.904 0.904 1</diffuse><specular>0.271 0.271 0.271 1</specular>
    </light>
    <include><uri>model://tree_test_ground</uri><name>ground</name></include>
{trees}
    <model name="test_cam">
      <static>true</static>
      <pose>0 0 2.5 0 0 0</pose>
      <link name="link">
        <sensor name="camera" type="camera">
          <topic>tree_test/camera</topic>
          <camera><horizontal_fov>1.74</horizontal_fov><image><width>1280</width><height>960</height></image><clip><near>0.1</near><far>3000</far></clip></camera>
          <always_on>1</always_on><update_rate>30</update_rate>
        </sensor>
      </link>
    </model>
  </world>
</sdf>
"""


def place(count, models):
    rng = random.Random(args.seed)
    spots = []
    while len(spots) < count:
        x, y = rng.uniform(-args.side / 2, args.side / 2), rng.uniform(-args.side / 2, args.side / 2)
        if math.hypot(x, y) < 6.0 or any(math.hypot(x - a, y - b) < 2.0 for a, b, _ in spots):
            continue
        spots.append((x, y, rng.uniform(-math.pi, math.pi)))
    return "\n".join(f"    <include><uri>model://{models[k % len(models)]}</uri><name>tree_{k}</name>"
                     f"<pose>{x:.2f} {y:.2f} 0 0 0 {yaw:.3f}</pose></include>" for k, (x, y, yaw) in enumerate(spots))


def gpu_env():
    """The variables run_sim.sh uses to put the server on the AMD card (sim/gazebo/mesa_env.sh)."""
    words = subprocess.run(["bash", "-c", f'. "{REPO}/sim/gazebo/mesa_env.sh"; printf "%s\\n" "$MESA_LABEL" "${{MESA_GPU_ENV[@]}}"'],
                           capture_output=True, text=True, check=True).stdout.splitlines()
    env = {"GALLIUM_DRIVER": "d3d12", "MESA_D3D12_DEFAULT_ADAPTER_NAME": "AMD"}
    env.update(dict(w.split("=", 1) for w in words[1:] if "=" in w))
    return words[0], env


def measure(world_name, world_path):
    env = dict(os.environ, GZ_PARTITION="treefps", GZ_SIM_RESOURCE_PATH=f"{MODELS}:" + os.environ.get("GZ_SIM_RESOURCE_PATH", ""))
    if args.software:
        label = "software (llvmpipe)"
        env.update(GALLIUM_DRIVER="llvmpipe", LIBGL_ALWAYS_SOFTWARE="1")
    else:
        label, extra = gpu_env()
        env.update(extra)
    os.environ["GZ_PARTITION"] = "treefps"
    from gz.msgs10.image_pb2 import Image
    from gz.msgs10.world_stats_pb2 import WorldStatistics
    from gz.transport13 import Node

    lock, stats, frames, last = threading.Lock(), [], [], {}

    def on_stats(msg):
        with lock:
            stats.append((time.monotonic(), msg.sim_time.sec + msg.sim_time.nsec * 1e-9, msg.real_time_factor))

    def on_image(msg):
        with lock:
            frames.append((time.monotonic(), msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9))
            last["msg"] = msg

    px4 = subprocess.run(["pgrep", "-x", "px4"], capture_output=True).returncode == 0
    started = time.monotonic()
    server = subprocess.Popen(["gz", "sim", "-s", "-r", str(world_path)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    node = Node()
    node.subscribe(WorldStatistics, f"/world/{world_name}/stats", on_stats)
    node.subscribe(Image, "/tree_test/camera", on_image)
    try:
        while time.monotonic() - started < 300 and not frames:
            time.sleep(0.5)
        try:                                          # what the server was really started with (ps shows no environment)
            drawn_with = dict(kv.split("=", 1) for kv in open(f"/proc/{server.pid}/environ").read().split(chr(0)) if "=" in kv).get("GALLIUM_DRIVER", "unset")
        except OSError:
            drawn_with = "unknown"
        first = time.monotonic() - started
        if not frames:
            return {"world": world_name, "error": "no camera frame in 300 s"}
        time.sleep(5.0)
        with lock:
            stats.clear()
            frames.clear()
        time.sleep(args.seconds)
        with lock:
            s, f, msg = list(stats), list(frames), last.get("msg")
        cpu = subprocess.run(["ps", "-o", "pcpu=,rss=", "-p", str(server.pid)], capture_output=True, text=True).stdout.split()
    finally:
        server.send_signal(signal.SIGTERM)
        try:
            server.wait(20)
        except subprocess.TimeoutExpired:
            server.kill()
    if msg is not None:
        with open(OUT / f"{world_name}.ppm", "wb") as fh:
            fh.write(b"P6\n%d %d\n255\n" % (msg.width, msg.height))
            fh.write(msg.data)
    wall, sim = s[-1][0] - s[0][0], s[-1][1] - s[0][1]
    return {"world": world_name, "drawing": label, "server_GALLIUM_DRIVER": drawn_with, "px4_running_at_the_same_time": px4, "first_frame_after_s": round(first, 1),
            "seconds": round(wall, 1), "real_time_factor": round(sim / wall, 3), "lowest_reported": round(min(x[2] for x in s), 3),
            "frames": len(f), "frames_per_sim_second": round((len(f) - 1) / max(f[-1][1] - f[0][1], 1e-9), 1) if len(f) > 1 else 0,
            "frames_per_real_second": round((len(f) - 1) / max(f[-1][0] - f[0][0], 1e-9), 1) if len(f) > 1 else 0,
            "server_cpu_percent_since_start": float(cpu[0]) if cpu else None, "server_mb": int(cpu[1]) // 1024 if len(cpu) > 1 else None}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ground_model()
    models = shape_model() if args.shapes else [m for m in args.models.split(",") if m]
    if not models:
        sys.exit("give --models (folders under sim/gazebo/models) or --shapes")
    for m in models:
        if not (MODELS / m / "model.sdf").exists():
            sys.exit(f"no {MODELS / m / 'model.sdf'}: export it with sim/gazebo/export_trees.py")
    for count in [int(c) for c in args.trees.split(",")]:
        name = f"scene_tree_test_{count}" + ("_shapes" if args.shapes else "")
        path = WORLDS / f"{name}.sdf"
        path.write_text(WORLD.format(name=name, count=count, models=", ".join(models), trees=place(count, models)), encoding="utf-8", newline="\n")
        if args.build_only:
            print(f"wrote {path}")
            continue
        r = measure(name, path)
        r.update(made=time.strftime("%Y-%m-%d %H:%M"), trees=count, models=models)
        with open(OUT / "results.json", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(r) + "\n")
        print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
