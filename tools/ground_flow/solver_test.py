"""Ground-flow velocity, software test 1 (wiki plan page ground-flow-velocity-proposal; problem F9, agreed 2026-12-11).

    python -I tools/ground_flow/solver_test.py [--out tools/audit/results/<date>/ground_flow_test1.txt]

The geometry on made-up points, no pictures: ground points are projected through the drone camera (the flight
profile's: 66.3 degrees across, 1280 x 960, tilted 25 degrees down) at two times, the drone moving with a known
velocity; the solver gets the two pixel positions of each point, the camera's height and tilt, and the turn between the
frames (the gyro), and returns the velocity. With no error it must return the motion exactly; then each error of the
proposal's table is added on its own (pixel noise, height error, tilt error, leftover turn, time offset, a sloping
ground) and the velocity error is tabled. The solver here is the one to port to the node.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import flight_profile  # noqa: E402

CAM = flight_profile.camera()          # DRONE_CAM=asbuilt for the camera as mounted
W, H, F, TILT = CAM["width"], CAM["height"], CAM["fx"], math.radians(CAM["tilt_down_deg"])


def rot(yaw, pitch):
    """World (x forward, y left, z up) to camera (x right, y down, z forward) for a camera with that yaw and pitch down."""
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    # body axes in world: forward, left, up after yaw
    fwd = np.array([cy, sy, 0.0])
    left = np.array([-sy, cy, 0.0])
    up = np.array([0.0, 0.0, 1.0])
    z_cam = cp * fwd - sp * up            # optical axis, tilted down
    x_cam = -left                         # image right
    y_cam = np.cross(z_cam, x_cam)        # image down
    return np.stack([x_cam, y_cam, z_cam])


def project(points, cam_pos, yaw, pitch):
    R = rot(yaw, pitch)
    pc = (points - cam_pos) @ R.T
    ok = pc[:, 2] > 0.3
    uv = np.stack([F * pc[:, 0] / pc[:, 2] + W / 2, F * pc[:, 1] / pc[:, 2] + H / 2], axis=1)
    inside = ok & (uv[:, 0] >= 0) & (uv[:, 0] < W) & (uv[:, 1] >= 0) & (uv[:, 1] < H)
    return uv, inside


def back_project(uv, height, yaw, pitch):
    """Pixel -> point on the flat ground z = 0, for a camera at (0, 0, height)."""
    R = rot(yaw, pitch)
    rays = np.stack([(uv[:, 0] - W / 2) / F, (uv[:, 1] - H / 2) / F, np.ones(len(uv))], axis=1) @ R
    t = -height / rays[:, 2]
    pts = rays * t[:, None]
    pts[:, 2] = 0.0
    return pts, t > 0


def solve(uv0, uv1, height, pitch, dyaw, dt, iters=6):
    """Velocity (forward, left, up) in the first frame's heading axes, from matched pixels and the measured turn."""
    pts, ok = back_project(uv0, height, 0.0, pitch)
    pts, uv1 = pts[ok], uv1[ok]
    v = np.zeros(3)
    keep = np.ones(len(pts), bool)
    for k in range(iters):
        def resid(vel):
            uv, _ = project(pts[keep], np.array([0.0, 0.0, height]) + vel * dt, dyaw, pitch)
            return (uv - uv1[keep]).ravel()
        r0 = resid(v)
        J = np.zeros((len(r0), 3))
        for j in range(3):
            d = np.zeros(3); d[j] = 1e-4
            J[:, j] = (resid(v + d) - r0) / 1e-4
        v = v - np.linalg.lstsq(J, r0, rcond=None)[0]
        if k == 2:                                  # throw out points that do not fit (not on the ground, mismatched)
            res = np.linalg.norm(resid(v).reshape(-1, 2), axis=1)
            idx = np.flatnonzero(keep)
            keep[idx[res > max(3 * np.median(res), 1.0)]] = False
    return v


def scene(rng, v, dyaw, dt, height, slope_deg=0.0, n=300):
    """Ground points seen in both frames, with the true motion; a slope tilts the ground up along the forward axis."""
    pts = np.stack([rng.uniform(1.0, 25.0, n * 4), rng.uniform(-15, 15, n * 4), np.zeros(n * 4)], axis=1)
    pts[:, 2] = math.tan(math.radians(slope_deg)) * pts[:, 0]
    c0 = np.array([0.0, 0.0, height])
    uv0, in0 = project(pts, c0, 0.0, TILT)
    uv1, in1 = project(pts, c0 + v * dt, dyaw, TILT)
    sel = in0 & in1
    return uv0[sel][:n], uv1[sel][:n]


def trial(rng, v, case, dt=1 / 15, height=2.0, yaw_rate_deg=0.0):
    dyaw = math.radians(yaw_rate_deg) * dt
    uv0, uv1 = scene(rng, v, dyaw, dt, height, case.get("slope", 0.0))
    uv1 = uv1 + rng.normal(0, case.get("noise_px", 0.0), uv1.shape)
    h_est = height * (1 + case.get("height_err", 0.0))
    pitch_est = TILT + math.radians(case.get("tilt_err_deg", 0.0))
    yaw_est = dyaw + math.radians(case.get("turn_err_deg", 0.0)) \
        + math.radians(yaw_rate_deg) * case.get("time_offset_s", 0.0)
    return solve(uv0, uv1, h_est, pitch_est, yaw_est, dt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args()
    rng = np.random.default_rng(7)
    motions = [("hover", np.array([0.0, 0.0, 0.0]), 0.0), ("forward 0.5", np.array([0.5, 0, 0]), 0.0),
               ("forward 1.5", np.array([1.5, 0, 0]), 0.0), ("sideways 1.0", np.array([0, 1.0, 0]), 0.0),
               ("climb 0.5", np.array([0, 0, 0.5]), 0.0), ("forward 1.0 turning 60 deg/s", np.array([1.0, 0, 0]), 60.0)]
    cases = [("no error", {}), ("pixel noise 0.5 px", {"noise_px": 0.5}), ("pixel noise 1.5 px", {"noise_px": 1.5}),
             ("height 10% high", {"height_err": 0.10}), ("height 25% high (0.5 m at 2 m)", {"height_err": 0.25}),
             ("tilt 1 deg off", {"tilt_err_deg": 1.0}), ("leftover turn 0.1 deg", {"turn_err_deg": 0.1}),
             ("time offset 20 ms", {"time_offset_s": 0.020}), ("time offset 50 ms", {"time_offset_s": 0.050}),
             ("ground sloping 5 deg", {"slope": 5.0}), ("ground sloping 10 deg", {"slope": 10.0})]
    lines = [f"camera: {W} x {H}, f {F:.1f} px, tilt {math.degrees(TILT):.1f} deg; 2.0 m up; frames 1/15 s apart; "
             "300 ground points 1-25 m ahead; error = |estimated - true| velocity, m/s (mean of 20 trials)", "",
             "case | " + " | ".join(m[0] for m in motions)]
    worst_clean = 0.0
    for name, case in cases:
        row = []
        for mname, v, yr in motions:
            errs = [np.linalg.norm(trial(rng, v, case, yaw_rate_deg=yr) - v) for _ in range(20)]
            row.append(f"{np.mean(errs):.3f}")
            if name == "no error":
                worst_clean = max(worst_clean, max(errs))
        lines.append(f"{name} | " + " | ".join(row))
    lines += ["", f"no error: worst {worst_clean:.2e} m/s ({'exact' if worst_clean < 1e-3 else 'NOT EXACT'})"]
    text = "\n".join(lines)
    print(text)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
