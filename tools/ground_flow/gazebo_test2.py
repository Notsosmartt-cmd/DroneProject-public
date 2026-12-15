"""Ground-flow velocity, software test 2 (wiki plan page ground-flow-velocity-proposal; problem F9): velocity from the
recorded Gazebo frames against the simulator's true velocity.

    python -I tools/ground_flow/gazebo_test2.py RUN.avi RUN_vision.csv FLIGHT.json [--gap 0.3] [--out FILE]

RUN.avi and RUN_vision.csv come from a node run with record_video (scene_phase6.sh VIDEO_RUN1=1): frame k of the video is
the vision log's row with rec_index k, taken at stamp_s (simulation time). FLIGHT.json is tools/flight_log.py's true
pose of the drone (Gazebo's own) at a fixed rate in simulation time, with the camera's offset on the body.

For each frame and the frame about --gap seconds later: corners on the ground part of the picture (below the horizon,
outside every person's box) are tracked with OpenCV's pyramidal Lucas-Kanade; each corner of the first frame is placed on
the ground (z = 0) with the true camera pose; the camera's position at the second frame is solved from where the corners
were tracked to, with the second frame's true attitude (the gyro's place), points that do not fit thrown out. The
velocity is that move over the time between the frames; the truth is the true camera move. This isolates the picture
side (tracking, flat ground, the lens model); test 1 measured the attitude, height and timing errors on their own.
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import flight_profile  # noqa: E402

CAM = flight_profile.camera()          # DRONE_CAM=asbuilt for the camera as mounted
W, H, F, TILT = CAM["width"], CAM["height"], CAM["fx"], math.radians(CAM["tilt_down_deg"])


def quat_to_R(qw, qx, qy, qz):
    return np.array([[1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * qw), 2 * (qx * qz + qy * qw)],
                     [2 * (qx * qy + qz * qw), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * qw)],
                     [2 * (qx * qz - qy * qw), 2 * (qy * qz + qx * qw), 1 - 2 * (qx * qx + qy * qy)]])


# camera link pitched down TILT about the body's y axis; optical axes: z along the link's x, x = -link y, y = -link z
RY = np.array([[math.cos(TILT), 0, math.sin(TILT)], [0, 1, 0], [-math.sin(TILT), 0, math.cos(TILT)]])
LINK_TO_OPT = np.array([[0, -1, 0], [0, 0, -1], [1, 0, 0]])


class Truth:
    def __init__(self, path):
        d = json.loads(Path(path).read_text())
        self.off = np.array(d.get("camera_offset", [0, 0, 0]))
        fr = d["frames"]
        self.t = np.array([f["sim_s"] for f in fr])
        self.pose = np.array([f["drone"] for f in fr])

    def camera(self, t):
        """(position, world-to-optical rotation) of the camera at simulation time t (nearest pose, positions interpolated)."""
        i = int(np.clip(np.searchsorted(self.t, t), 1, len(self.t) - 1))
        a = min(1.0, max(0.0, (t - self.t[i - 1]) / max(1e-9, self.t[i] - self.t[i - 1])))
        p = self.pose[i - 1] * (1 - a) + self.pose[i] * a
        q = p[3:] / np.linalg.norm(p[3:])
        Rwb = quat_to_R(*q)
        Rwc = Rwb @ RY                                   # world <- camera link
        pos = p[:3] + Rwb @ self.off
        return pos, LINK_TO_OPT @ Rwc.T                   # optical <- world


def project(P, C, R):
    pc = (P - C) @ R.T
    return np.stack([F * pc[:, 0] / pc[:, 2] + W / 2, F * pc[:, 1] / pc[:, 2] + H / 2], axis=1), pc[:, 2]


def solve_c1(P, uv1, R1, c_guess):
    c = c_guess.copy()
    keep = np.ones(len(P), bool)
    for k in range(8):
        def resid(cc):
            uv, _ = project(P[keep], cc, R1)
            return (uv - uv1[keep]).ravel()
        r0 = resid(c)
        J = np.zeros((len(r0), 3))
        for j in range(3):
            d = np.zeros(3); d[j] = 1e-4
            J[:, j] = (resid(c + d) - r0) / 1e-4
        c = c - np.linalg.lstsq(J, r0, rcond=None)[0]
        if k in (2, 4):
            res = np.linalg.norm(resid(c).reshape(-1, 2), axis=1)
            idx = np.flatnonzero(keep)
            keep[idx[res > max(3 * np.median(res), 1.0)]] = False
    return c, int(keep.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("avi"); ap.add_argument("vision"); ap.add_argument("flight")
    ap.add_argument("--gap", type=float, default=0.3)
    ap.add_argument("--step", type=int, default=5, help="use every Nth frame as a first frame")
    ap.add_argument("--chain", action="store_true", help="track the corners frame by frame to the second frame "
                    "(robust to large motion on repetitive ground) and solve over the whole gap")
    ap.add_argument("--no-mask", action="store_true", help="keep corners on the people too (test 3: the walker unmasked)")
    # test 5: camera faults injected into the recorded frames, and the attitude taken at a wrong time (the camera-gyro offset)
    ap.add_argument("--blur", type=float, default=0.0, help="Gaussian blur sigma, px")
    ap.add_argument("--noise", type=float, default=0.0, help="Gaussian noise, levels of 255")
    ap.add_argument("--jpeg", type=int, default=0, help="JPEG quality (0 = none)")
    ap.add_argument("--drop", type=float, default=0.0, help="share of frames dropped at random")
    ap.add_argument("--time-offset", type=float, default=0.0, help="attitude read this many seconds late")
    ap.add_argument("--out")
    a = ap.parse_args()
    truth = Truth(a.flight)
    rows = [r for r in csv.DictReader(open(a.vision)) if r.get("rec_index", "-1") not in ("", "-1")]
    by_rec = {int(r["rec_index"]): r for r in rows}
    cap = cv2.VideoCapture(a.avi)
    frames = []
    while True:
        ok, im = cap.read()
        if not ok:
            break
        if a.jpeg:
            im = cv2.imdecode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, a.jpeg])[1], cv2.IMREAD_COLOR)
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        if a.blur:
            g = cv2.GaussianBlur(g, (0, 0), a.blur)
        if a.noise:
            g = np.clip(g + np.random.default_rng(len(frames)).normal(0, a.noise, g.shape), 0, 255).astype(np.uint8)
        frames.append(g)
    stamps = {k: float(r["stamp_s"]) for k, r in by_rec.items() if k < len(frames)}
    keys = sorted(stamps)
    if a.drop:
        rng = np.random.default_rng(11)
        keys = [k for k in keys if rng.random() >= a.drop]
    out = []
    for i0 in keys[::a.step]:
        t0 = stamps[i0]
        j = next((k for k in keys if k > i0 and stamps[k] - t0 >= a.gap), None)
        if j is None:
            break
        t1 = stamps[j]
        C0, R0 = truth.camera(t0)
        C1, R1 = truth.camera(t1)
        if C0[2] < 1.0 or t0 < truth.t[0] or t1 > truth.t[-1]:   # not airborne yet, or outside the true log
            continue
        mask = np.zeros((H, W), np.uint8)
        # ground part: below the horizon line of the first frame (rows whose rays point down), with a margin
        hz = H / 2 - F * math.tan(TILT)                       # approximate horizon row for a level body
        mask[int(max(0, hz + 60)):, :] = 255
        for part in ([] if a.no_mask else by_rec[i0]["tracks"].split("|")):
            p = part.split(":")
            if len(p) > 4:
                cx, cy, bw, bh = (float(x) for x in p[1:5])
                cv2.rectangle(mask, (int(cx - bw / 2 - 20), int(cy - bh / 2 - 20)), (int(cx + bw / 2 + 20), int(cy + bh / 2 + 20)), 0, -1)
        pts = cv2.goodFeaturesToTrack(frames[i0], 400, 0.01, 12, mask=mask)
        if pts is None or len(pts) < 30:
            out.append((t0, t1 - t0, None, None, 0, np.linalg.norm((C1 - C0)[:2]) / (t1 - t0)))
            continue
        if a.chain:
            cur, good = pts.copy(), np.ones(len(pts), bool)
            seq = [k for k in keys if i0 <= k <= j]
            for ka, kb in zip(seq, seq[1:]):
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(frames[ka], frames[kb], cur, None, winSize=(21, 21), maxLevel=3)
                back, st2, _ = cv2.calcOpticalFlowPyrLK(frames[kb], frames[ka], nxt, None, winSize=(21, 21), maxLevel=3)
                good &= (st.ravel() == 1) & (st2.ravel() == 1) & (np.linalg.norm((back - cur).reshape(-1, 2), axis=1) < 0.5)
                cur = nxt
            p1 = cur
        else:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(frames[i0], frames[j], pts, None, winSize=(21, 21), maxLevel=4)
            good = st.ravel() == 1
        uv0, uv1 = pts.reshape(-1, 2)[good], p1.reshape(-1, 2)[good]
        rays = np.stack([(uv0[:, 0] - W / 2) / F, (uv0[:, 1] - H / 2) / F, np.ones(len(uv0))], axis=1) @ R0
        down = rays[:, 2] < -0.05
        s = -C0[2] / rays[down, 2]
        P = C0 + rays[down] * s[:, None]
        if len(P) < 30:
            out.append((t0, t1 - t0, None, None, 0, np.linalg.norm((C1 - C0)[:2]) / (t1 - t0)))
            continue
        if a.time_offset:
            _, R1 = truth.camera(t1 + a.time_offset)       # the gyro's attitude read late; the truth stays at t1
            _, R0x = truth.camera(t0 + a.time_offset)
            rays_x = np.stack([(uv0[:, 0] - W / 2) / F, (uv0[:, 1] - H / 2) / F, np.ones(len(uv0))], axis=1) @ R0x
            dx = rays_x[:, 2] < -0.05
            sel = down & dx
            P = C0 + rays_x[sel] * (-C0[2] / rays_x[sel, 2])[:, None]
            c1, n = solve_c1(P, uv1[sel], R1, C0.copy())
        else:
            c1, n = solve_c1(P, uv1[down], R1, C0.copy())
        v_est = (c1 - C0) / (t1 - t0)
        v_true = (C1 - C0) / (t1 - t0)
        yaw_rate = 0.0
        out.append((t0, t1 - t0, v_est, v_true, n, np.linalg.norm(v_true[:2])))
    good = [o for o in out if o[2] is not None]
    errs = np.array([np.linalg.norm(o[2] - o[3]) for o in good]) if good else np.array([])
    speeds = np.array([np.linalg.norm(o[3]) for o in good]) if good else np.array([])
    lines = [f"{len(out)} frame pairs about {a.gap} s apart, {len(good)} with an estimate ({100 * len(good) / max(1, len(out)):.0f}%)"]
    if len(errs):
        for lo, hi in ((0, 0.1), (0.1, 0.6), (0.6, 9)):
            sel = (speeds >= lo) & (speeds < hi)
            if sel.any():
                lines.append(f"true speed {lo}-{hi} m/s: {sel.sum()} pairs, error mean {errs[sel].mean():.3f} median {np.median(errs[sel]):.3f} "
                             f"p90 {np.percentile(errs[sel], 90):.3f} m/s")
        lines.append(f"all: error mean {errs.mean():.3f}, median {np.median(errs):.3f}, p90 {np.percentile(errs, 90):.3f} m/s; "
                     f"points kept median {int(np.median([o[4] for o in good]))}")
    text = "\n".join(lines)
    print(text)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
