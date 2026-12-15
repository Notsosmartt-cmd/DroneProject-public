"""The camera's angle on the frame from one picture of five marks on a wall (docs/CAMERA_ANGLE_GUIDE.md; problems F6, F14).

    python -I tools/pi_camera_view/mount_angle.py --distance 200 --lens-right 0 [--spacing 50] [--lens-drop 0]
    python -I tools/pi_camera_view/mount_angle.py --photo saved.jpg --distance 200 ...

Takes a picture from the Pi's live page (tools/pi_camera_view/view.sh must be running), turns it upright, opens it and
asks for a click on each mark: centre, left, right, top, bottom. Distances in centimetres: --distance from the lens to
the centre mark along the string, --spacing from the centre mark to each other mark, --lens-right how far the lens sits
to the right of the string (negative: left), --lens-drop how far the lens is below the centre mark.
Answers: the turn (right positive), the tilt (down positive), what is left of the 90 degree roll, and the lens's width.
Pictures and answers are kept in sources/downloads/camera_captures/mount_angle/ (git-ignored).
"""
import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
NAMES = ("centre", "left", "right", "top", "bottom")


def rot(turn, tilt, roll):
    """Columns: the camera's right, down and forward axes in the frame's axes (forward, right, down). Degrees."""
    y, p, r = np.radians([turn, tilt, roll])
    fwd = np.array([np.cos(p) * np.cos(y), np.cos(p) * np.sin(y), np.sin(p)])
    right = np.array([-np.sin(y), np.cos(y), 0.0])
    down = np.cross(fwd, right)
    return np.stack([np.cos(r) * right + np.sin(r) * down, -np.sin(r) * right + np.cos(r) * down, fwd], axis=1)


def marks(a, skew):
    s = np.radians(skew)                         # the wall not quite square to the string
    c = np.array([a.distance, -a.lens_right, -a.lens_drop])
    side = np.array([np.sin(s), np.cos(s), 0.0]) * a.spacing
    up = np.array([0.0, 0.0, -a.spacing])
    return np.array([c, c - side, c + side, c + up, c - up])


def project(q, a, size):
    turn, tilt, roll, f, skew = q
    p = marks(a, skew) @ rot(turn, tilt, roll)
    return np.stack([f * p[:, 0] / p[:, 2] + size[0] / 2, f * p[:, 1] / p[:, 2] + size[1] / 2], axis=1)


def solve(px, a, size):
    q = np.array([0.0, 0.0, 0.0, size[1] / 2 / np.tan(np.radians(66.3 / 2)), 0.0])
    step = np.array([1e-3, 1e-3, 1e-3, 1e-1, 1e-3])
    # the wall's skew and the lens's width are only loosely held: square to within 3 degrees, the published lens +-5%
    weight = np.array([0, 0, 0, 1 / (0.05 * q[3]), 1 / 3.0])
    q0 = q.copy()
    for _ in range(30):
        r = np.concatenate([(project(q, a, size) - px).ravel(), weight * (q - q0)])
        J = np.stack([np.concatenate([((project(q + step * (np.arange(5) == k), a, size) - project(q, a, size)) / step[k]).ravel(),
                                      weight * (np.arange(5) == k)]) for k in range(5)], axis=1)
        d = np.linalg.lstsq(J, -r, rcond=None)[0]
        q = q + d
        if np.abs(d).max() < 1e-7:
            break
    return q, float(np.sqrt(np.mean((project(q, a, size) - px) ** 2)))


def click(img):
    import cv2
    k = min(1.0, 950 / img.shape[0])
    got = []

    def draw():
        v = cv2.resize(img, None, fx=k, fy=k)
        for (x, y), n in zip(got, NAMES):
            cv2.drawMarker(v, (int(x * k), int(y * k)), (0, 0, 255), cv2.MARKER_CROSS, 18, 1)
            cv2.putText(v, n, (int(x * k) + 8, int(y * k) - 8), 0, 0.5, (0, 0, 255), 1)
        t = f"click the {NAMES[len(got)]} mark  (u = undo)" if len(got) < 5 else "Enter = use these, u = undo"
        cv2.putText(v, t, (10, 24), 0, 0.7, (0, 255, 255), 2)
        cv2.imshow("marks", v)

    cv2.namedWindow("marks")
    cv2.setMouseCallback("marks", lambda e, x, y, *_: e == cv2.EVENT_LBUTTONDOWN and len(got) < 5 and got.append((x / k, y / k)))
    while True:
        draw()
        c = cv2.waitKey(40) & 255
        if c == ord("u") and got:
            got.pop()
        if c == 13 and len(got) == 5:
            break
        if c == 27:
            raise SystemExit("stopped")
    cv2.destroyAllWindows()
    return np.array(got)


def selftest():
    a = argparse.Namespace(distance=200.0, spacing=50.0, lens_right=-1.5, lens_drop=2.0)
    rng, worst = np.random.default_rng(3), np.zeros(3)
    for _ in range(200):
        q = np.array([rng.uniform(-12, 12), rng.uniform(-6, 6), rng.uniform(-5, 5), 980 * rng.uniform(0.95, 1.05), rng.uniform(-3, 3)])
        got, _ = solve(project(q, a, (960, 1280)) + rng.normal(0, 2, (5, 2)), a, (960, 1280))
        worst = np.maximum(worst, np.abs(got[:3] - q[:3]))
    print("200 made-up mounts, marks clicked 2 px off: worst error, degrees: turn %.2f, tilt %.2f, roll %.2f" % tuple(worst))
    return worst.max() < 0.8


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--distance", type=float)
ap.add_argument("--spacing", type=float, default=50.0)
ap.add_argument("--lens-right", type=float, default=0.0)
ap.add_argument("--lens-drop", type=float, default=0.0)
ap.add_argument("--photo", help="a picture already saved, as the sensor gives it (sideways)")
ap.add_argument("--upright", action="store_true", help="the --photo is already turned upright")
ap.add_argument("--points", help="the five marks in the upright picture, x,y x,y ..., instead of clicking")
ap.add_argument("--url", default="http://192.168.50.2:8080/snapshot.jpg")
ap.add_argument("--selftest", action="store_true")
a = ap.parse_args()
if a.selftest:
    sys.exit(0 if selftest() else 1)
if not a.distance:
    ap.error("--distance is needed (centimetres from the lens to the centre mark)")
import cv2  # noqa: E402

data = Path(a.photo).read_bytes() if a.photo else urllib.request.urlopen(a.url, timeout=15).read()
img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
if not a.upright:
    img = cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)
size = (img.shape[1], img.shape[0])
px = np.array([[float(v) for v in p.split(",")] for p in a.points.split()]) if a.points else click(img)
q, rms = solve(px, a, size)
out = REPO / "sources" / "downloads" / "camera_captures" / "mount_angle"
out.mkdir(parents=True, exist_ok=True)
stamp = time.strftime("%Y%m%d_%H%M%S")
cv2.imwrite(str(out / f"{stamp}.jpg"), img)
res = dict(turn_right_deg=round(q[0], 2), tilt_down_deg=round(q[1], 2), roll_left_over_deg=round(q[2], 2), wall_skew_deg=round(q[4], 2),
           long_side_deg=round(2 * np.degrees(np.arctan(size[1] / 2 / q[3])), 1), fit_px=round(rms, 1), distance_cm=a.distance,
           spacing_cm=a.spacing, lens_right_cm=a.lens_right, lens_drop_cm=a.lens_drop, points=px.round(1).tolist())
(out / f"{stamp}.json").write_text(json.dumps(res, indent=1))
print(f"The camera points {abs(q[0]):.1f} degrees to the {'right' if q[0] > 0 else 'left'} of the nose, {abs(q[1]):.1f} degrees "
      f"{'down' if q[1] > 0 else 'up'}; {abs(q[2]):.1f} degrees of roll left over.")
print(f"Lens: {res['long_side_deg']} degrees top to bottom (published 66.3). The marks fit to {rms:.1f} px"
      + (" - over 6 px: check the clicks and the distances." if rms > 6 else "."))
print(f"Saved: {out / (stamp + '.json')}")
