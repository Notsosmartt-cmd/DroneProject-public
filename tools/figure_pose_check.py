"""Check a Gazebo figure's COLLADA walk against the glTF it was made from (sim/gazebo/export_shirt_person.py).

    python -I tools/figure_pose_check.py sim/gazebo/models/actor_shirt [--kind walk] [--json out.json]

Reads <model>/meshes/<kind>.dae (what Gazebo plays) and <model>/build/<kind>.gltf (what Blender 5.3 keyed), works out
every joint's position in each frame from the joint hierarchy and the animation (joints the COLLADA file does not
animate keep their node matrix, as Gazebo does), and prints:
  - how many joints the COLLADA file animates;
  - the forward lean of the line from the root joint ("root", the hips) to the "head" joint, per file (degrees,
    positive = head ahead of the hips along the walking direction +x; median and range over the loop);
  - the largest distance between the same joint in the two files over all frames (metres).
A good export animates every joint, leans as the glTF does, and matches it within a few millimetres.
Standard library and numpy only; no Blender needed.
"""
import argparse
import json
import math
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

NS = {"c": "http://www.collada.org/2005/11/COLLADASchema"}


# ------------------------------------------------------------------------------------------------- COLLADA
def dae_joints(path):
    root = ET.parse(path).getroot()
    scene = root.find("c:library_visual_scenes/c:visual_scene", NS)
    joints = {}                                     # id -> (name, parent joint id or None, rest matrix)

    def walk(node, parent):
        m = node.find("c:matrix", NS)
        local = np.array([float(v) for v in m.text.split()]).reshape(4, 4) if m is not None else np.eye(4)
        is_joint = node.get("type") == "JOINT"
        if is_joint:
            joints[node.get("id")] = (node.get("name"), parent, local)
        for child in node.findall("c:node", NS):
            walk(child, node.get("id") if is_joint else None)

    for top in scene.findall("c:node", NS):
        walk(top, None)
    # the armature node's own matrix (above the first joint)
    arm = next(n for n in scene.iter("{%s}node" % NS["c"]) if any(c.get("type") == "JOINT" for c in n.findall("c:node", NS)))
    m = arm.find("c:matrix", NS)
    arm_m = np.array([float(v) for v in m.text.split()]).reshape(4, 4) if m is not None else np.eye(4)

    anim = {}                                       # joint id -> (times, [4x4 per time])
    sources = {s.get("id"): s for s in root.iter("{%s}source" % NS["c"])}
    for a in root.iter("{%s}animation" % NS["c"]):
        ch = a.find("c:channel", NS)
        if ch is None:
            continue
        target = ch.get("target").split("/")[0]
        sampler = a.find("c:sampler", NS)
        inputs = {i.get("semantic"): i.get("source").lstrip("#") for i in sampler.findall("c:input", NS)}
        t = np.array([float(v) for v in sources[inputs["INPUT"]].find("c:float_array", NS).text.split()])
        out = np.array([float(v) for v in sources[inputs["OUTPUT"]].find("c:float_array", NS).text.split()]).reshape(-1, 4, 4)
        anim[target] = (t, out)
    return joints, anim, arm_m


def dae_positions(path):
    joints, anim, arm_m = dae_joints(path)
    times = next(iter(anim.values()))[0] if anim else np.array([0.0])
    order = []                                      # parents before children
    seen = set()

    def add(j):
        if j in seen:
            return
        p = joints[j][1]
        if p is not None:
            add(p)
        seen.add(j)
        order.append(j)

    for j in joints:
        add(j)
    frames = []
    for k in range(len(times)):
        world = {}
        for j in order:
            name, parent, rest = joints[j]
            local = anim[j][1][min(k, len(anim[j][1]) - 1)] if j in anim else rest
            world[j] = (world[parent] if parent else arm_m) @ local
        frames.append({joints[j][0]: world[j][:3, 3].copy() for j in order})
    animated = sorted(joints[j][0] for j in anim if j in joints)
    return times, frames, animated, sorted(joints[j][0] for j in joints)


# ------------------------------------------------------------------------------------------------- glTF
def quat_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def trs(t, r, s):
    m = np.eye(4)
    m[:3, :3] = quat_mat(r) @ np.diag(s)
    m[:3, 3] = t
    return m


def gltf_positions(path, times):
    g = json.loads(Path(path).read_text())
    bins = [Path(path).with_name(b["uri"]).read_bytes() for b in g["buffers"]]
    width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}

    def acc(i):
        a = g["accessors"][i]
        bv = g["bufferViews"][a["bufferView"]]
        n, w = a["count"], width[a["type"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride", 4 * w)
        data = bins[bv["buffer"]]
        return np.array([struct.unpack_from(f"<{w}f", data, off + k * stride) for k in range(n)])

    nodes = g["nodes"]
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
    chans = {}
    anim = g["animations"][0]
    for ch in anim["channels"]:
        s = anim["samplers"][ch["sampler"]]
        chans[(ch["target"]["node"], ch["target"]["path"])] = (acc(s["input"])[:, 0], acc(s["output"]))

    def value(i, path, t, default):
        if (i, path) not in chans:
            return np.array(nodes[i].get(path, default), float)
        ts, vs = chans[(i, path)]
        k = int(np.clip(np.searchsorted(ts, t - 1e-6), 0, len(ts) - 1))
        return vs[k]

    joints = set(g["skins"][0]["joints"])
    yup_to_zup = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    frames = []
    for t in times:
        world = {}

        def w(i):
            if i in world:
                return world[i]
            n = nodes[i]
            if "matrix" in n:
                local = np.array(n["matrix"]).reshape(4, 4).T
            else:
                local = trs(value(i, "translation", t, [0, 0, 0]), value(i, "rotation", t, [0, 0, 0, 1]),
                            value(i, "scale", t, [1, 1, 1]))
            world[i] = (w(parent[i]) if i in parent else yup_to_zup) @ local
            return world[i]

        frames.append({nodes[i]["name"]: w(i)[:3, 3].copy() for i in joints})
    return frames


# ------------------------------------------------------------------------------------------------- report
def lean(frame):
    d = frame["head"] - frame["root"]
    return math.degrees(math.atan2(d[0], d[2]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("model", type=Path, help="sim/gazebo/models/<model>")
    ap.add_argument("--kind", default="walk", choices=("walk", "stand"))
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    dae = a.model / "meshes" / f"{a.kind}.dae"
    gltf = a.model / "build" / f"{a.kind}.gltf"
    times, dframes, animated, names = dae_positions(dae)
    out = {"model": a.model.name, "kind": a.kind, "frames": len(times), "joints": len(names),
           "joints_animated": len(animated), "joints_not_animated": sorted(set(names) - set(animated))}
    dl = [lean(f) for f in dframes]
    out["lean_dae_deg"] = {"median": round(float(np.median(dl)), 1), "min": round(min(dl), 1), "max": round(max(dl), 1)}
    if gltf.exists():
        gframes = gltf_positions(gltf, times)
        gl = [lean(f) for f in gframes]
        out["lean_gltf_deg"] = {"median": round(float(np.median(gl)), 1), "min": round(min(gl), 1), "max": round(max(gl), 1)}
        worst, where = 0.0, None
        for k, (df, gf) in enumerate(zip(dframes, gframes)):
            for n in df:
                if n in gf:
                    e = float(np.linalg.norm(df[n] - gf[n]))
                    if e > worst:
                        worst, where = e, (k, n)
        out["max_joint_gap_m"] = round(worst, 4)
        out["max_joint_gap_at"] = {"frame": where[0], "joint": where[1]} if where else None
    print(json.dumps(out, indent=1))
    if a.json:
        a.json.write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
