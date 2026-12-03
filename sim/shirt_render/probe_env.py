"""First look at a scene: render the author's camera and list what a person could stand on.

    blender --background --disable-autoexec ../environments/<name>/scene.blend --python probe_env.py
"""
import collections
import json
import statistics
import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from env_common import render_to, setup_cycles, surfaces_below  # noqa: E402

folder = Path(bpy.data.filepath).parent / "probe"
folder.mkdir(exist_ok=True)
scene = bpy.context.scene
setup_cycles(24, 640, 360)

if scene.camera:
    start = time.time()
    render_to(folder / "authored.png")
    print("AUTHORED SECONDS", round(time.time() - start, 1))

dg = bpy.context.evaluated_depsgraph_get()
points = [i.matrix_world.translation.copy() for i in dg.object_instances if i.object.type == "MESH"]
low = [max(-100.0, min(p[k] for p in points) - 5) for k in range(2)]
high = [min(100.0, max(p[k] for p in points) + 5) for k in range(2)]
top = max(p.z for p in points) + 60
ground = collections.defaultdict(list)
N = 40
for i in range(N):
    for j in range(N):
        x, y = low[0] + (high[0] - low[0]) * (i + 0.5) / N, low[1] + (high[1] - low[1]) * (j + 0.5) / N
        flat = [h for h in surfaces_below(x, y, top) if h[1].z > 0.9]
        if flat:   # the highest wide surface is usually a canopy, so count every flat hit by object
            for point, _, obj in flat:
                ground[obj.name].append((x, y, point.z))
summary = []
for name, hits in sorted(ground.items(), key=lambda kv: -len(kv[1]))[:14]:
    zs = sorted(h[2] for h in hits)
    summary.append({"object": name, "hits": len(hits), "z": [round(zs[0], 2), round(statistics.median(zs), 2), round(zs[-1], 2)],
                    "x": [round(min(h[0] for h in hits)), round(max(h[0] for h in hits))],
                    "y": [round(min(h[1] for h in hits)), round(max(h[1] for h in hits))]})
print("AREA", [round(v) for v in low], [round(v) for v in high])
print("GROUND " + json.dumps(summary))
