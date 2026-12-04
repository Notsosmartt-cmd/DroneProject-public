"""Turn Bandai Namco Research motion clips (BVH) into a small library of body poses for people.py.

    python -I mocap_poses.py BANDAI_DATASET_DIR out/mocap_poses.json [--per-clip 6]

Each BVH frame is run through forward kinematics to get world joint positions. The pose is then moved so the hips
are at the origin, turned so the body faces -Y (as MPFB people do), converted to Blender axes (Z up) and stored as
joint positions only. people.Person.mocap() points each MPFB bone along the matching body segment, so rest-pose
and bone-length differences between the two skeletons do not matter; bone twist is not carried over.

Kinds of pose kept (the window footage shows walking, turning, standing and arms out):
  walk   dataset-2 walk, all 7 styles, and dataset-1 walk (normal, tired, not-confident, feminine, masculinity, old)
  turn   dataset-2 walk-turn-left / walk-turn-right
  stand  up to four frames from each dataset-2 raise-hand / wave clip and dataset-1 bow / bye / byebye / guide clip
         (same styles) where the hips move under 0.1 m/s, both hands are below the hips and the back is within
         15 degrees of upright: the actor standing before or after the gesture
  (walk and turn frames are taken from the middle 60% of a clip where the hips move over 0.5 m/s)
Writes {"joints": [...], "poses": [{"kind", "clip", "frame", "p": [[x, y, z], ...]}]}.
"""
import json
import sys
from pathlib import Path

import numpy as np

JOINTS = ("Hips", "Spine", "Chest", "Neck", "Head", "Shoulder_L", "UpperArm_L", "LowerArm_L", "Hand_L",
          "Shoulder_R", "UpperArm_R", "LowerArm_R", "Hand_R", "UpperLeg_L", "LowerLeg_L", "Foot_L", "Toes_L",
          "UpperLeg_R", "LowerLeg_R", "Foot_R", "Toes_R")
SET1_WALK_STYLES = ("normal", "tired", "not-confident", "feminine", "masculinity", "old")


def parse(path):
    """Minimal BVH reader: joints (name, parent, offset, channels) and the motion table."""
    lines = Path(path).read_text().split("\n")
    joints, stack, i = [], [], 0
    while not lines[i].strip().startswith("MOTION"):
        words = lines[i].split()
        if words and words[0] in ("ROOT", "JOINT"):
            joints.append({"name": words[1], "parent": stack[-1] if stack else -1})
        elif words and words[0] == "End":
            joints.append({"name": None, "parent": stack[-1]})
        elif words and words[0] == "{":
            stack.append(len(joints) - 1)
        elif words and words[0] == "}":
            stack.pop()
        elif words and words[0] == "OFFSET":
            joints[-1]["offset"] = np.array([float(w) for w in words[1:4]])
        elif words and words[0] == "CHANNELS":
            joints[-1]["channels"] = words[2:]
        i += 1
    frames = int(lines[i + 1].split()[1])
    table = np.array([[float(w) for w in line.split()] for line in lines[i + 3:i + 3 + frames] if line.strip()])
    return joints, table


def rot(axis, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    m = np.zeros(a.shape + (3, 3))
    i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[axis]
    k = 3 - i - j
    m[..., k, k] = 1
    m[..., i, i], m[..., j, j], m[..., i, j], m[..., j, i] = c, c, -s, s
    return m


def world_positions(joints, table):
    """Forward kinematics for every frame: dict joint name -> (frames, 3) in BVH axes (Y up, cm)."""
    n = len(table)
    col, rots, poss = 0, [], []
    for j in joints:
        r, p = np.tile(np.eye(3), (n, 1, 1)), np.tile(j.get("offset", np.zeros(3)), (n, 1))
        for ch in j.get("channels", []):
            if ch.endswith("position"):
                p[:, "XYZ".index(ch[0])] = table[:, col]
            else:
                r = r @ rot(ch[0], table[:, col])
            col += 1
        rots.append(r)
        poss.append(p)
    g_rot, g_pos = [None] * len(joints), [None] * len(joints)
    for k, j in enumerate(joints):
        if j["parent"] < 0:
            g_rot[k], g_pos[k] = rots[k], poss[k]
        else:
            q = j["parent"]
            g_pos[k] = g_pos[q] + np.einsum("nij,nj->ni", g_rot[q], poss[k])
            g_rot[k] = g_rot[q] @ rots[k]
    return {j["name"]: g_pos[k] for k, j in enumerate(joints) if j["name"]}


def normalise(pos, f):
    """One frame: hips to the origin, Blender axes (x, -z, y), turned to face -Y, scaled to metres."""
    p = np.stack([pos[name][f] for name in JOINTS]) / 100.0
    p = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
    p -= p[0]
    side = p[JOINTS.index("UpperLeg_L")] - p[JOINTS.index("UpperLeg_R")]
    side[2] = 0
    yaw = np.arctan2(side[1], side[0])                 # turn so the left hip lies along +X: body faces -Y
    c, s = np.cos(-yaw), np.sin(-yaw)
    return p @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def facing_check(pos):
    """Positive if the hips move the way the body faces (so _L is the actor's left)."""
    p = np.stack([pos[name] for name in JOINTS], 1) / 100.0
    p = np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
    side = p[:, JOINTS.index("UpperLeg_L")] - p[:, JOINTS.index("UpperLeg_R")]
    up = np.array([0, 0, 1.0])
    forward = np.cross(side, up)
    move = p[-1, 0] - p[0, 0]
    return float(np.dot(forward.mean(0), move))


def main():
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    per_clip = int(sys.argv[sys.argv.index("--per-clip") + 1]) if "--per-clip" in sys.argv else 6
    rng = np.random.default_rng(11)
    clips = []
    for f in sorted((root / "Bandai-Namco-Research-Motiondataset-2" / "data").glob("*.bvh")):
        if "_walk_" in f.name:
            clips.append(("walk", f))
        elif "_walk-turn-" in f.name:
            clips.append(("turn", f))
        elif any(k in f.name for k in ("_raise-up-", "_wave-")):
            clips.append(("stand", f))
    for f in sorted((root / "Bandai-Namco-Research-Motiondataset-1" / "data").glob("dataset-1_*.bvh")):
        if f.stem.split("_")[2] not in SET1_WALK_STYLES:
            continue
        if f.stem.split("_")[1] == "walk":
            clips.append(("walk", f))
        elif f.stem.split("_")[1] in ("bow", "bye", "byebye", "guide"):
            clips.append(("stand", f))
    poses, checks = [], []
    for kind, f in clips:
        joints, table = parse(f)
        pos = world_positions(joints, table)
        if kind == "walk":
            checks.append(facing_check(pos))
        n = len(table)
        hips = pos["Hips"][:, [0, 2]] / 100.0
        speed = np.r_[0, np.linalg.norm(np.diff(hips, axis=0), axis=1) * 30]           # m/s at 30 fps
        speed = np.convolve(speed, np.ones(9) / 9, mode="same")
        if kind != "stand":
            moving = [f for f in range(int(n * 0.2), int(n * 0.8)) if speed[f] > 0.5]
            for frame in rng.choice(moving, size=min(per_clip, len(moving)), replace=False) if moving else []:
                poses.append({"kind": kind, "clip": f.stem, "frame": int(frame), "p": normalise(pos, frame).round(4).tolist()})
            continue
        # standing: hips still, both hands below the hips, back within 15 degrees of upright
        still = []
        for frame in range(n):
            p = normalise(pos, frame)
            up = p[JOINTS.index("Neck")] - p[0]
            hands_low = max(p[JOINTS.index("Hand_L"), 2], p[JOINTS.index("Hand_R"), 2]) < 0.0
            if speed[frame] < 0.1 and hands_low and up[2] / np.linalg.norm(up) > np.cos(np.radians(15)):
                still.append(frame)
        for frame in rng.choice(still, size=min(4, len(still)), replace=False) if still else []:
            poses.append({"kind": "stand", "clip": f.stem, "frame": int(frame), "p": normalise(pos, frame).round(4).tolist()})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"source": "Bandai Namco Research motion dataset 1 and 2", "joints": JOINTS, "poses": poses}))
    kinds = {k: sum(p["kind"] == k for p in poses) for k in ("walk", "turn", "stand")}
    print(f"{len(clips)} clips, {len(poses)} poses {kinds}; walking clips moving the way the body faces: "
          f"{sum(c > 0 for c in checks)}/{len(checks)}")


if __name__ == "__main__":
    main()
