"""Log a Gazebo flight frame by frame for playback in Blender (docs/SIM_PLAN.md phase 10 step 8, phase 10A step 7).

Runs in WSL beside the simulation (system python3 with the Gazebo Harmonic bindings):
    GZ_PARTITION=px4sim python3 -I tools/flight_log.py <world> <out.json> [--fps 15] [--seconds S] [--airborne 1.0]
        [--scene grass_trees] [--drone x500_mono_cam_0]

Every 1/fps seconds of simulation time it records the drone's true pose (Gazebo's own, position and attitude) and every
walking figure's position and heading at that simulation time (tools/actor_truth.py, from the world file's scripted
paths: Gazebo does not publish actor poses). Recording starts once the drone is --airborne metres above where it
started (0 = at once) and stops after --seconds of simulation time, or on Ctrl-C / SIGTERM. The log carries the scene
name and its layout frame offset (Blender = Gazebo + offset), so sim/shirt_render/env_video.py --flight can play it
back in the original Blender scene.
Output: {"name", "world", "world_sdf", "scene", "offset_to_blender", "fps", "camera_offset", "frames": [{"sim_s",
"drone": [x, y, z, qw, qx, qy, qz], "figures": {name: [x, y, z, yaw_deg]}}]}. Positions in the Gazebo world frame.
"""
import argparse
import json
import math
import os
import signal
import sys
import threading
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from actor_truth import CAM_OFFSET, load_actors  # noqa: E402

from gz.msgs10.pose_v_pb2 import Pose_V  # noqa: E402
from gz.transport13 import Node  # noqa: E402

REPO = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("world")
    ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=15.0)
    ap.add_argument("--seconds", type=float, default=0.0, help="simulation seconds to record (0 = until stopped)")
    ap.add_argument("--airborne", type=float, default=1.0, help="start once the drone is this high above its start (m)")
    ap.add_argument("--scene", help="Blender scene folder (default: from sim/gazebo/worlds/<world>.json)")
    ap.add_argument("--drone", default="x500_mono_cam_0")
    a = ap.parse_args()
    sdf = REPO / "sim" / "gazebo" / "worlds" / f"{a.world}.sdf"
    record = REPO / "sim" / "gazebo" / "worlds" / f"{a.world}.json"
    meta = json.loads(record.read_text()) if record.exists() else {}
    scene = a.scene or meta.get("scene")
    offset = meta.get("offset_to_blender", [0.0, 0.0, 0.0])
    actors = load_actors(str(sdf))
    frames, state = [], {"z0": None, "t0": None, "next": None}
    lock = threading.Lock()
    stop = threading.Event()

    def on_poses(msg):
        t = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9
        drone = next((p for p in msg.pose if p.name == a.drone), None)
        if drone is None:
            return
        with lock:
            if state["z0"] is None:
                state["z0"] = drone.position.z
            if state["t0"] is None:
                if drone.position.z - state["z0"] < a.airborne:
                    return
                state["t0"], state["next"] = t, t
            if t + 1e-6 < state["next"]:
                return
            state["next"] += 1.0 / a.fps
            if state["next"] < t:                     # fell behind (messages dropped): keep to the frame grid
                state["next"] = t + 1.0 / a.fps
            o = drone.orientation
            figs = {}
            for name, traj in actors.items():
                x, y, z, yaw = traj.pose_at(t)
                figs[name] = [round(x, 3), round(y, 3), round(z, 3), round(math.degrees(yaw), 2)]
            frames.append({"sim_s": round(t, 3), "drone": [round(drone.position.x, 4), round(drone.position.y, 4),
                                                            round(drone.position.z, 4), round(o.w, 6), round(o.x, 6),
                                                            round(o.y, 6), round(o.z, 6)], "figures": figs})
            if a.seconds and t - state["t0"] >= a.seconds:
                stop.set()

    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    node = Node()
    topic = f"/world/{a.world}/pose/info"
    if not node.subscribe(Pose_V, topic, on_poses):
        sys.exit(f"subscribe failed: {topic}")
    print(f"flight log: {topic}, {len(actors)} figures, {a.fps} frames per simulated second, scene {scene}", flush=True)
    stop.wait()
    with lock:
        out = {"name": Path(a.out).stem, "world": a.world, "world_sdf": str(sdf.relative_to(REPO)), "scene": scene,
               "offset_to_blender": offset, "fps": a.fps, "camera_offset": list(CAM_OFFSET),
               "note": "Gazebo world frame; Blender position = Gazebo position + offset_to_blender",
               "frames": list(frames)}
    Path(a.out).write_text(json.dumps(out), encoding="utf-8")
    span = (frames[-1]["sim_s"] - frames[0]["sim_s"]) if frames else 0.0
    print(f"wrote {a.out}: {len(frames)} frames over {span:.1f} simulated seconds", flush=True)


if __name__ == "__main__":
    main()
