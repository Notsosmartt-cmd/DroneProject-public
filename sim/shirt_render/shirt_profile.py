"""Measure the 3D shirt as if laid flat, for one or more shirt cuts, so it can be compared with the flat-lay photos.

    blender --background --python shirt_profile.py -- CUTS.json OUT.json

CUTS.json is a list of {"name": ..., people.py constant: value, ...} (HEM_SHARE, HEM_A, HEM_B, SLEEVE_END, SLEEVE_R,
SLEEVE_TAPER, SLEEVE_TAPER_FROM, CHEST_SCALE, CHEST_FROM, CHEST_TO); each cut builds the same standing person (height 1.70 m) in the rest pose. For each cut, OUT.json gets:
  torso: flat width (half the girth of the front and back panels) every centimetre below the front neckline seam
  sleeves: flat width (half the sleeve's girth, cut square to the arm) every centimetre from the shoulder joint
  plus the hem's depth below the front neckline and where each sleeve ends.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import people  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
cuts, out_path = json.loads(Path(argv[0]).read_text()), Path(argv[1])
SPEC = {"height": 1.70, "gender": 0.5, "top": "target", "sleeves": "long", "skin": (150, 108, 84), "hair": (22, 17, 14),
        "legs": (150, 140, 124), "shoes": (30, 30, 34)}
DEFAULTS = {k: getattr(people, k) for k in ("HEM_SHARE", "HEM_A", "HEM_B", "SLEEVE_END", "SLEEVE_R", "SLEEVE_TAPER",
                                          "SLEEVE_TAPER_FROM", "CHEST_SCALE", "CHEST_FROM", "CHEST_TO")}


def slice_length(tri, point, normal, near=None, radius=None):
    """Total length of the cut a plane makes through a set of triangles (n, 3, 3)."""
    d = (tri - point) @ normal
    crossing = (d.min(1) < 0) & (d.max(1) > 0)
    tri, d = tri[crossing], d[crossing]
    total = 0.0
    for t, s in zip(tri, d):
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (s[a] < 0) != (s[b] < 0):
                pts.append(t[a] + (t[b] - t[a]) * (s[a] / (s[a] - s[b])))
        if len(pts) == 2:
            if near is not None and np.linalg.norm((pts[0] + pts[1]) / 2 - near) > radius:
                continue
            total += float(np.linalg.norm(pts[1] - pts[0]))
    return total


def measure(person):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    obj = person.top.evaluated_get(dg)
    mesh = obj.data
    mesh.calc_loop_triangles()
    m = np.array(obj.matrix_world)
    co = np.array([v.co[:] for v in mesh.vertices])
    co = co @ m[:3, :3].T + m[:3, 3]
    idx = np.array([t.vertices[:] for t in mesh.loop_triangles])
    mat = np.array([t.material_index for t in mesh.loop_triangles])
    tri = co[idx]
    rig = np.array(person.rig.matrix_world)
    def world(p):
        p = np.array(p[:])
        return p @ rig[:3, :3].T + rig[:3, 3]
    collar_z = float(world(person.unplace(Vector((0, 0, person.collar_front))))[2])
    torso = tri[mat <= 1]
    hem_z = float(tri[mat <= 1][..., 2].min())
    res = {"hem_below_neckline_cm": round((collar_z - hem_z) * 100, 1), "torso": [], "sleeves": {}}
    for depth in np.arange(0.0, collar_z - hem_z, 0.01):
        z = collar_z - depth
        res["torso"].append([round(depth * 100, 1), round(slice_length(torso, np.array([0, 0, z]), np.array([0, 0, 1.0])) / 2 * 100, 1)])
    for side, number in (("L", 2), ("R", 3)):
        sleeve = tri[mat == number]
        joints = [world(person.rig.pose.bones[b].head) for b in (f"upperarm01.{side}", f"lowerarm01.{side}", f"wrist.{side}")]
        segs = [(joints[0], joints[1]), (joints[1], joints[2] + (joints[2] - joints[1]) * 0.3)]
        rows, run = [], 0.0
        for a, b in segs:
            length = float(np.linalg.norm(b - a))
            axis = (b - a) / length
            for s in np.arange(0.0, length, 0.01):
                p = a + axis * s
                rows.append([round((run + s) * 100, 1), round(slice_length(sleeve, p, axis, near=p, radius=0.16) / 2 * 100, 1)])
            run += length
        res["sleeves"][side] = rows
        res[f"wrist_from_shoulder_cm_{side}"] = round(float(np.linalg.norm(joints[1] - joints[0]) + np.linalg.norm(joints[2] - joints[1])) * 100, 1)
    return res


results = {}
for cut in cuts:
    for k, v in DEFAULTS.items():
        setattr(people, k, cut.get(k, v))
    bpy.ops.wm.read_homefile(use_empty=True)
    person = people.Person("t", SPEC)
    person.walk(0.0, 0.0)
    person.stand_on_ground((0, 0), 0)
    results[cut["name"]] = {"cut": {k: getattr(people, k) for k in DEFAULTS}, **measure(person)}
    print("PROFILE", cut["name"], results[cut["name"]]["hem_below_neckline_cm"], flush=True)
out_path.write_text(json.dumps(results))
print("DONE")
