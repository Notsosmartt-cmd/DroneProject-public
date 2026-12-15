"""Shared output helpers for the local LingBot-Map tests (run_v1.py, run_v2.py).

Writes, for one run: summary.json, trajectory.png (top view of the camera path), depth_previews.png (RGB beside depth
for a few frames) and points.ply (a coloured point cloud from every k-th frame's depth). No torch here: everything is
NumPy, so both test environments can import it.
"""
import json
import struct
from pathlib import Path

import numpy as np


def camera_centres(c2w):
    """c2w: [N, 4, 4] or [N, 3, 4] camera-to-world. Returns [N, 3] camera centres."""
    return np.asarray(c2w)[:, :3, 3]


def path_length(centres):
    d = np.diff(centres, axis=0)
    return float(np.linalg.norm(d, axis=1).sum()) if len(d) else 0.0


def unproject(depth, K, c2w, rgb=None, stride=4, conf=None, conf_keep=0.5):
    """depth [H, W], K [3, 3], c2w [4, 4] (x right, y down, z forward). Returns points [M, 3] and colours [M, 3] uint8."""
    H, W = depth.shape
    vs, us = np.mgrid[0:H:stride, 0:W:stride]
    z = depth[vs, us].astype(np.float32)
    keep = np.isfinite(z) & (z > 0)
    if conf is not None:
        c = conf[vs, us]
        thr = np.quantile(c[keep], 1.0 - conf_keep) if keep.any() else 0.0
        keep &= c >= thr
    u, v, z = us[keep].astype(np.float32), vs[keep].astype(np.float32), z[keep]
    x = (u - K[0, 2]) / K[0, 0] * z
    y = (v - K[1, 2]) / K[1, 1] * z
    cam = np.stack([x, y, z], axis=1)
    world = cam @ c2w[:3, :3].T + c2w[:3, 3]
    if rgb is None:
        col = np.full((len(world), 3), 200, np.uint8)
    else:
        col = (np.clip(rgb[vs, us][keep], 0, 1) * 255).astype(np.uint8)
    return world.astype(np.float32), col


def write_ply(path, pts, cols):
    """Binary little-endian PLY with float xyz and uchar rgb."""
    path = Path(path)
    with path.open("wb") as f:
        f.write(
            (
                "ply\nformat binary_little_endian 1.0\n"
                f"element vertex {len(pts)}\n"
                "property float x\nproperty float y\nproperty float z\n"
                "property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n"
            ).encode()
        )
        rec = np.empty(len(pts), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("r", "u1"), ("g", "u1"), ("b", "u1")])
        rec["x"], rec["y"], rec["z"] = pts[:, 0], pts[:, 1], pts[:, 2]
        rec["r"], rec["g"], rec["b"] = cols[:, 0], cols[:, 1], cols[:, 2]
        f.write(rec.tobytes())


def plot_trajectory(path, centres, title):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.plot(centres[:, 0], centres[:, 2], "-", lw=1.5)
    ax.plot(centres[0, 0], centres[0, 2], "go", label="start")
    ax.plot(centres[-1, 0], centres[-1, 2], "rs", label="end")
    ax.set_aspect("equal")
    ax.set_xlabel("x (model units)")
    ax.set_ylabel("z (model units)")
    ax.set_title(title)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def plot_depth_previews(path, rgbs, depths, titles):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = len(rgbs)
    fig, axes = plt.subplots(n, 2, figsize=(9, 2.6 * n))
    axes = np.atleast_2d(axes)
    for i in range(n):
        axes[i, 0].imshow(np.clip(rgbs[i], 0, 1))
        axes[i, 0].set_title(titles[i])
        lo, hi = np.nanpercentile(depths[i], [2, 98])
        axes[i, 1].imshow(depths[i], cmap="turbo", vmin=lo, vmax=hi)
        axes[i, 1].set_title("depth (2nd-98th percentile)")
        for a in axes[i]:
            a.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def write_summary(path, summary):
    Path(path).write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
