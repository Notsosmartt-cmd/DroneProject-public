"""Drone-camera stills of a scene copy in Gazebo, the plain look against another look (docs/SIM_PLAN.md phase 10A).

    python3 -I tools/copy_stills.py <scene> [--worlds scene_<scene>,scene_<scene>_textured] [--poses 0,1,2]   (WSL)
    python -I tools/copy_stills.py <scene> --sheet [--out docs/sim-reference/<scene>-plain-vs-textured.jpg]   (Windows)

The first form copies each world file with fixed cameras added (the drone camera's lens, 1280 x 960) at the copy check's
poses (check/blender.json, written by tools/layout_check.py stage 1), starts a Gazebo server on its own partition
(copystills) drawing on the AMD card as run_sim.sh does, saves one frame per camera to
sim/environments/<scene>/stills/<world>_<pose>.ppm and stops the server. The second form puts them side by side, one row
per pose and one column per world, into a JPEG.
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WORLDS = REPO / "sim" / "gazebo" / "worlds"
MODELS = REPO / "sim" / "gazebo" / "models"

ap = argparse.ArgumentParser()
ap.add_argument("scene")
ap.add_argument("--worlds", default="")
ap.add_argument("--poses", default="0,1,2")
ap.add_argument("--sheet", action="store_true")
ap.add_argument("--out", default="")
args = ap.parse_args()
worlds = [w for w in args.worlds.split(",") if w] or [f"scene_{args.scene}", f"scene_{args.scene}_textured"]
poses_k = [int(k) for k in args.poses.split(",")]
OUT = REPO / "sim" / "environments" / args.scene / "stills"
OUT.mkdir(parents=True, exist_ok=True)


def sheet():
    from PIL import Image, ImageDraw
    w, h = 640, 480
    img = Image.new("RGB", (w * len(worlds) + 6 * (len(worlds) - 1), (h + 24) * len(poses_k)), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    for r, k in enumerate(poses_k):
        for c, world in enumerate(worlds):
            raw = (OUT / f"{world}_{k}.ppm").read_bytes()
            head = raw.split(b"\n", 3)
            fw, fh = (int(v) for v in head[1].split())
            frame = Image.frombytes("RGB", (fw, fh), head[3])
            img.paste(frame.resize((w, h)), (c * (w + 6), r * (h + 24) + 24))
            draw.text((c * (w + 6) + 6, r * (h + 24) + 6), f"{world}, pose {k}", fill=(0, 0, 0))
    out = Path(args.out) if args.out else REPO / "docs" / "sim-reference" / f"{args.scene}-{'-vs-'.join(worlds)}.jpg"
    img.save(out, quality=85)
    print(f"wrote {out}")


def capture():
    seen = json.loads((REPO / "sim" / "environments" / args.scene / "check" / "blender.json").read_text(encoding="utf-8"))
    layout = json.loads((REPO / "sim" / "environments" / args.scene / "layout.json").read_text(encoding="utf-8"))
    ox, oy, oz = layout["frame"]["offset"]
    words = subprocess.run(["bash", "-c", f'. "{REPO}/sim/gazebo/mesa_env.sh"; printf "%s\\n" "${{MESA_GPU_ENV[@]}}"'],
                           capture_output=True, text=True, check=True).stdout.splitlines()
    env = dict(os.environ, GZ_PARTITION="copystills", GALLIUM_DRIVER="d3d12", MESA_D3D12_DEFAULT_ADAPTER_NAME="AMD",
               GZ_SIM_RESOURCE_PATH=f"{MODELS}:" + os.environ.get("GZ_SIM_RESOURCE_PATH", ""))
    env.update(dict(w.split("=", 1) for w in words if "=" in w))
    os.environ["GZ_PARTITION"] = "copystills"
    from gz.msgs10.image_pb2 import Image
    from gz.transport13 import Node
    for world in worlds:
        text = (WORLDS / f"{world}.sdf").read_text(encoding="utf-8")
        name = re.search(r'<world name="([^"]+)"', text).group(1)
        cams = []
        for k in poses_k:
            x, y, z, yaw = seen["poses"][k]
            cams.append(f"""    <model name="still_cam_{k}"><static>true</static><pose>{x - ox:.3f} {y - oy:.3f} {z - oz:.3f} 0 0 {yaw:.4f}</pose><link name="link">
      <sensor name="camera" type="camera"><topic>stills/cam{k}</topic>
        <camera><horizontal_fov>1.74</horizontal_fov><image><width>1280</width><height>960</height></image><clip><near>0.1</near><far>3000</far></clip></camera>
        <always_on>1</always_on><update_rate>2</update_rate></sensor></link></model>""")
        plugins = "" if "<plugin" in text else """    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>
"""
        text = text.replace(f'<world name="{name}">', f'<world name="{name}">\n' + plugins, 1).replace("</world>", "\n".join(cams) + "\n  </world>", 1)
        tmp = WORLDS / f"{world}_stills.sdf"
        tmp.write_text(text, encoding="utf-8", newline="\n")
        got, lock, done = {}, threading.Lock(), threading.Event()

        def handler(k):
            def on_image(msg):
                with lock:
                    got[k] = got.get(k, 0) + 1
                    if got[k] == 4:                     # a few frames in: everything has loaded
                        with open(OUT / f"{world}_{k}.ppm", "wb") as f:
                            f.write(b"P6\n%d %d\n255\n" % (msg.width, msg.height))
                            f.write(msg.data)
                    if all(got.get(j, 0) >= 4 for j in poses_k):
                        done.set()
            return on_image
        server = subprocess.Popen(["gz", "sim", "-s", "-r", str(tmp)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        node = Node()
        for k in poses_k:
            node.subscribe(Image, f"/stills/cam{k}", handler(k))
        drawn_with = dict(kv.split("=", 1) for kv in open(f"/proc/{server.pid}/environ").read().split(chr(0)) if "=" in kv).get("GALLIUM_DRIVER")
        ok = done.wait(300)
        server.send_signal(signal.SIGTERM)
        try:
            server.wait(20)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()
        tmp.unlink()
        print(f"{world}: frames per camera {got} (server GALLIUM_DRIVER={drawn_with})" + ("" if ok else " (timed out)"), flush=True)
        for k in list(node.subscribed_topics()):
            node.unsubscribe(k)


if __name__ == "__main__":
    sheet() if args.sheet else capture()
