"""Whole motion-capture clips for the simulated video tests (docs/VIDEO_TEST_PLAN.md, step 1).

    python -I motion_clips.py BANDAI_DATASET_DIR out/motion_clips.json

mocap_poses.py keeps single poses for the stills; videos need motion that runs on. This writes, from the Bandai Namco
Research motion dataset (BVH, 30 frames a second):
  walk   dataset-2 walk clips in the calm styles (normal, feminine, masculine, masculinity): the steady middle of the clip,
         stored in place (the body faces -Y, forward travel taken out and kept as a distance track, side sway and up-down
         kept), with a loop point where the pose and step phase match so the walk can run for any length.
  stand  dataset-2 raise-hand and wave clips and dataset-1 bow / bye / guide clips in the same styles: whole clips,
         turned to face -Y at their first frame, hips held over the origin; a fixed sample of 150 (of about 850).
Joint positions are in metres, Blender axes (Z up), the same 21 joints as mocap_poses.py, so people.Person.mocap() poses
them. Per walk clip: "frames" (loop window), "progress" (forward metres per frame from the window start), "loop" (the
frame the window jumps back to after its last frame, with "loop_gain" the progress added at that jump), "speed" (m/s).
"""
import json
import sys
from pathlib import Path

import numpy as np

from mocap_poses import JOINTS, parse, world_positions

STYLES = ("normal", "feminine", "masculine", "masculinity")
FPS = 30


def blender_axes(pos):
    """dict joint -> (n, 3) BVH cm, Y up  ->  (n, 21, 3) metres, Blender axes (x, -z, y)."""
    p = np.stack([pos[name] for name in JOINTS], 1) / 100.0
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def yaw_matrix(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def walk_clip(p):
    """In-place steady walk with a loop point, or None if the clip has no steady stretch."""
    n = len(p)
    hips = p[:, 0, :2]
    speed = np.r_[0, np.linalg.norm(np.diff(hips, axis=0), axis=1) * FPS]
    speed = np.convolve(speed, np.ones(9) / 9, mode="same")
    window = [f for f in range(int(n * 0.15), int(n * 0.85)) if speed[f] > 0.5]
    if len(window) < 60:
        return None
    a, b = window[0], window[-1]
    d = hips[b] - hips[a]
    d /= np.linalg.norm(d)
    # turn so the walking direction d becomes -Y (the way MPFB people face)
    turn = yaw_matrix(np.arctan2(-1.0, 0.0) - np.arctan2(d[1], d[0]))
    progress = (hips[a:b + 1] - hips[a]) @ d
    local = []
    for k, f in enumerate(range(a, b + 1)):
        q = p[f].copy()
        q[:, :2] -= hips[a] + d * progress[k]                    # take out forward travel only; side sway stays
        local.append(q @ turn.T)
    local = np.array(local)
    # loop: a late frame whose pose (and pose change) best matches an early one
    m = len(local)
    rel = local - local[:, :1, :] * np.array([0, 0, 0])       # positions as stored (hips sway included)
    vel = np.diff(rel, axis=0, prepend=rel[:1])
    best = None
    for j in range(int(m * 0.6), m):
        for i in range(0, int(m * 0.35)):
            cost = np.linalg.norm(rel[j] - rel[i], axis=1).mean() + 0.5 * np.linalg.norm(vel[j] - vel[i], axis=1).mean() * FPS / 10
            if best is None or cost < best[0]:
                best = (cost, i, j)
    cost, i, j = best
    step = progress[j] - progress[j - 1]
    return {"frames": local[:j + 1].round(4).tolist(), "progress": progress[:j + 1].round(4).tolist(),
            "loop": int(i), "loop_gain": round(float(progress[j] - progress[i] + step), 4),
            "loop_cost_m": round(float(cost), 4), "speed": round(float(np.median(speed[a:b + 1])), 3)}


def stand_clip(p):
    side = p[0, JOINTS.index("UpperLeg_L"), :2] - p[0, JOINTS.index("UpperLeg_R"), :2]
    turn = yaw_matrix(-np.arctan2(side[1], side[0]))           # left hip along +X: body faces -Y
    q = p.copy()
    q[:, :, :2] -= p[:1, :1, :2]                                 # hips over the origin at the first frame
    q = q @ turn.T
    drift = float(np.linalg.norm(q[-1, 0, :2]))
    return {"frames": q.round(4).tolist(), "drift_m": round(drift, 3)}


def main():
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    clips = []
    for f in sorted((root / "Bandai-Namco-Research-Motiondataset-2" / "data").glob("*.bvh")):
        style = f.stem.split("_")[2]
        if style not in STYLES:
            continue
        kind = "walk" if "_walk_" in f.name else "stand" if any(k in f.name for k in ("_raise-up-", "_wave-")) else None
        if kind:
            clips.append((kind, f))
    for f in sorted((root / "Bandai-Namco-Research-Motiondataset-1" / "data").glob("dataset-1_*.bvh")):
        parts = f.stem.split("_")
        if parts[2] in STYLES and parts[1] in ("bow", "bye", "byebye", "guide"):
            clips.append(("stand", f))
    result = {"source": "Bandai Namco Research motion dataset 1 and 2", "fps": FPS, "joints": JOINTS, "walk": [], "stand": []}
    for kind, f in clips:
        joints, table = parse(f)
        p = blender_axes(world_positions(joints, table))
        clip = walk_clip(p) if kind == "walk" else stand_clip(p)
        if clip is None:
            continue
        if kind == "stand" and clip["drift_m"] > 0.3:              # an actor who walks off is not standing
            continue
        result[kind].append({"name": f.stem, **clip})
    if len(result["stand"]) > 150:                                 # a fixed sample keeps the file small to load
        rng = np.random.default_rng(7)
        keep = sorted(rng.choice(len(result["stand"]), 150, replace=False))
        result["stand"] = [result["stand"][k] for k in keep]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result))
    w = result["walk"]
    print(f"walk clips {len(w)} (frames per loop {min(len(c['frames']) for c in w)}-{max(len(c['frames']) for c in w)}, "
          f"loop pose mismatch median {np.median([c['loop_cost_m'] for c in w]):.3f} m, speed {min(c['speed'] for c in w):.2f}-"
          f"{max(c['speed'] for c in w):.2f} m/s); stand clips {len(result['stand'])}; {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
