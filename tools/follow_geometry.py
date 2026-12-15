"""Estimate how follow height and distance trade off for the camera as it is mounted on the drone (an estimate from the
published lens, not a measurement; wiki plan page camera-mount-changes, problem F13).

    python -I tools/follow_geometry.py [--tilt 0] [--person 1.8]

The picture is taken as turned upright: 960 x 1280, 66.3 degrees top to bottom. For each lens height and distance:
the feet's margin (degrees between the feet and the bottom edge with the drone level: the nose may come up that much),
the wearer's height in pixels, the distance error from 3 pixels and from a 5 cm height error, and the ground-flow
velocity's error from a Monte Carlo of its own equations (corners on visible ground off the wearer, 0.3 px tracking
noise, 0.05 degrees of attitude error between two frames 0.1 s apart, 2% height error, 1 m/s forward).
"""
import argparse

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--tilt", type=float, default=0.0)
ap.add_argument("--person", type=float, default=1.8)
a = ap.parse_args()
W, H = 960, 1280
F = (H / 2) / np.tan(np.radians(66.3 / 2))
HALF = 66.3 / 2
rng = np.random.default_rng(1)


def rot(yaw, pitch, roll):
    cy, sy, cp, sp, cr, sr = (g(np.radians(x)) for x in (yaw, pitch, roll) for g in (np.cos, np.sin))
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr], [-sp, cp * sr, cp * cr]])


T = np.radians(a.tilt)
BC = np.array([[0, -np.sin(T), np.cos(T)], [1, 0, 0], [0, np.cos(T), np.sin(T)]])


def flow_error(h, d, n=300, trials=150, v=1.0, dt=0.1):
    """Mean size of the velocity error, m/s."""
    err = []
    for _ in range(trials):
        R0 = rot(0, 0, 0) @ BC
        uv = np.c_[rng.uniform(0, W, n * 6), rng.uniform(0, H, n * 6)]
        ray = (R0 @ np.c_[(uv - [W / 2, H / 2]) / F, np.ones(len(uv))].T).T
        ok = ray[:, 2] > 0.05
        P = ray[ok] * (h / ray[ok][:, 2])[:, None]
        # off the wearer: a 0.6 m wide strip that hides everything behind them
        hid = (np.abs(P[:, 1] / P[:, 0]) < 0.3 / d) & (P[:, 0] > d)
        P, uv0 = P[~hid][:n], uv[ok][~hid][:n]
        move = np.array([v * dt, 0, 0])
        R1 = rot(*rng.normal(0, 0.05, 3)) @ BC                          # the true second attitude; the solver takes level
        pc = (R1.T @ (P - move).T).T
        keep = pc[:, 2] > 0.2
        uv1 = F * pc[keep, :2] / pc[keep, 2:] + [W / 2, H / 2] + rng.normal(0, 0.3, (keep.sum(), 2))
        Q = P[keep] * (1 + rng.normal(0, 0.02))                         # the solver's ground points, its height a little off
        c = np.zeros(3)
        for _ in range(4):
            q = (R0.T @ (Q - c).T).T
            r = (F * q[:, :2] / q[:, 2:] + [W / 2, H / 2] - uv1).ravel()
            J = np.zeros((len(q), 2, 3))
            J[:, 0, 0], J[:, 0, 2] = F / q[:, 2], -F * q[:, 0] / q[:, 2] ** 2
            J[:, 1, 1], J[:, 1, 2] = F / q[:, 2], -F * q[:, 1] / q[:, 2] ** 2
            J = (J @ (-R0.T)).reshape(-1, 3)
            c += np.linalg.lstsq(J, -r, rcond=None)[0]
        err.append(np.linalg.norm((c - move)[:2]) / dt)
    return float(np.mean(err))


print(f"lens tilt {a.tilt:g} down, wearer {a.person:g} m; ground shows from lens height / {np.tan(np.radians(HALF + a.tilt)):.2f}")
print("lens up | behind | feet margin | wearer px (at 320) | 3 px -> m | 5 cm height -> m | ground-flow err m/s | gap left if they stop*")
for h in (1.4, 1.5, 1.6, 1.7, 1.8, 2.0, 2.2):
    for d in (2.5, 2.75, 3.0, 3.25, 3.5, 4.0):
        feet = np.degrees(np.arctan2(h, d - 0.15))
        m = HALF + a.tilt - feet
        px = F * a.person / d if a.tilt == 0 else np.nan
        print(f"{h:.1f} | {d:.2f} | {m:+5.1f} deg | {px:4.0f} ({px / 4:3.0f}) | {3 * (h * h + d * d) / (h * F):.3f} | {0.05 * d / h:.3f} | "
              f"{flow_error(h, d):.3f} | {d - 1.5:.2f}")
print("* from the flown follow at 2.5 m: nearest about 1.0 m, 1.5 m less than the set distance")
