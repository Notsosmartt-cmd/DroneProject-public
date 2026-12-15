"""Estimates the AI Camera's downward tilt (and roll left over) from ONE photo of anything with vertical edges.

    python -I tools/pi_camera_view/estimate_tilt.py PHOTO_upright.jpg [--box x0,y0,x1,y1 ...] [--out overlay.png]

How: straight edges that are vertical in the world (door frames, a can, a standing ruler, a wall corner) meet at one
point in the picture, the vertical vanishing point. A camera that looks level has it infinitely far away (the edges are
parallel in the picture); the further down the camera looks, the nearer it is, straight below the picture. With the
lens's focal length in pixels (f = half the picture's width / tan(half the field of view)) the point gives the tilt and
any roll about the lens axis:  tilt = asin(g_z),  roll = atan2(g_x, g_y)  with g = ((vx-cx)/f, (vy-cy)/f, 1) normalised.

Use the UPRIGHT photo (fetch_captures.sh makes *_upright.jpg). It needs no distances, no known sizes and no earlier
photo, only edges that really are vertical and some perspective: a tilt under about 5 degrees cannot be told from level,
and the answer is only as good as the published lens (66.3 degrees +-3 across the sensor's long side) and the picture's
lack of lens distortion (not corrected here). --box limits the search to parts of the picture (for example only the can).
"""
import argparse
import math

import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("photo")
ap.add_argument("--box", action="append", default=[], help="x0,y0,x1,y1 of a region to search (repeatable)")
ap.add_argument("--fov", type=float, default=66.3, help="field of view across the sensor's long side, degrees")
ap.add_argument("--min-len", type=int, default=90)
ap.add_argument("--max-lean", type=float, default=35.0, help="only edges within this many degrees of vertical")
ap.add_argument("--canny", default="30,90", help="low,high edge thresholds; lower them for a soft picture")
ap.add_argument("--out")
ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()

img = cv2.imread(a.photo)
if img is None:
    raise SystemExit("cannot read " + a.photo)
h, w = img.shape[:2]
long_side = max(h, w)
f = (long_side / 2) / math.tan(math.radians(a.fov / 2))
cx, cy = w / 2, h / 2
gray = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (5, 5), 0)
lo_t, hi_t = (int(v) for v in a.canny.split(","))
edges = cv2.Canny(gray, lo_t, hi_t)
mask = np.zeros_like(edges)
if a.box:
    for b in a.box:
        x0, y0, x1, y1 = (int(v) for v in b.split(","))
        mask[y0:y1, x0:x1] = 255
else:
    mask[:] = 255
edges = cv2.bitwise_and(edges, mask)
raw = cv2.HoughLinesP(edges, 1, np.pi / 360, threshold=40, minLineLength=a.min_len, maxLineGap=12)
segs = []
if raw is not None:
    for x1, y1, x2, y2 in raw[:, 0]:
        ang = math.degrees(math.atan2(x2 - x1, y2 - y1))  # 0 = straight down the picture
        ang = (ang + 90) % 180 - 90
        if abs(ang) <= a.max_lean:
            segs.append((x1, y1, x2, y2, math.hypot(x2 - x1, y2 - y1)))
segs = np.array(segs, float)
print(f"photo {w}x{h}, f = {f:.0f} px, {len(segs)} near-vertical edge segments")
if len(segs) < 4:
    raise SystemExit("too few vertical edges found")


def line_of(s):  # homogeneous line through the segment, normalised so (a,b) is a unit normal
    l = np.cross([s[0], s[1], 1.0], [s[2], s[3], 1.0])
    return l / math.hypot(l[0], l[1])


L = np.array([line_of(s) for s in segs])
wgt = segs[:, 4]


def direction_error(v, sel):  # angle (deg) between each segment and the line to the vanishing point
    out = []
    for s in segs[sel]:
        mx, my = (s[0] + s[2]) / 2, (s[1] + s[3]) / 2
        d1 = math.atan2(s[2] - s[0], s[3] - s[1])
        d2 = math.atan2(v[0] / v[2] - mx, v[1] / v[2] - my) if abs(v[2]) > 1e-12 else math.atan2(-v[0], -v[1])
        e = abs((d1 - d2 + math.pi / 2) % math.pi - math.pi / 2)
        out.append(math.degrees(e))
    return np.array(out)


def fit(sel):  # weighted least squares for the point that is nearest to all the lines
    A = L[sel] * wgt[sel][:, None]
    u, s_, vt = np.linalg.svd(A)
    return vt[-1]


rng = np.random.default_rng(a.seed)
n = len(segs)
best, best_score = None, -1
for _ in range(3000):
    i, j = rng.choice(n, 2, replace=False)
    v = np.cross(L[i], L[j])
    if np.linalg.norm(v) < 1e-9:
        continue
    err = direction_error(v, np.arange(n))
    score = wgt[err < 1.2].sum()
    if score > best_score:
        best, best_score = v, score
inl = direction_error(best, np.arange(n)) < 1.5
v = fit(inl)
for _ in range(3):
    inl = direction_error(v, np.arange(n)) < 1.5
    v = fit(inl)


def pose(v):
    if abs(v[2]) < 1e-12:
        return 0.0, math.degrees(math.atan2(-v[0], -v[1])) if v[1] else 0.0
    vx, vy = v[0] / v[2], v[1] / v[2]
    g = np.array([(vx - cx) / f, (vy - cy) / f, 1.0])
    g /= np.linalg.norm(g)
    if g[1] < 0:
        g = -g
    return math.degrees(math.asin(np.clip(g[2], -1, 1))), math.degrees(math.atan2(g[0], g[1]))


tilt, roll = pose(v)
vx, vy = v[0] / v[2], v[1] / v[2]
boots = []
idx = np.flatnonzero(inl)
for _ in range(400):
    pick = rng.choice(idx, len(idx), replace=True)
    boots.append(pose(fit(pick)))
boots = np.array(boots)
lo, hi = np.percentile(boots[:, 0], [16, 84]), np.percentile(boots[:, 1], [16, 84])
print(f"{inl.sum()} edges agree (total length {wgt[inl].sum():.0f} px)")
print(f"vertical vanishing point at ({vx:.0f}, {vy:.0f}) px (picture centre {cx:.0f}, {cy:.0f})")
print(f"TILT {tilt:.1f} degrees down (68% range {lo[0]:.1f} to {lo[1]:.1f});  ROLL left over {roll:.1f} degrees (68% range {hi[0]:.1f} to {hi[1]:.1f})")
if a.out:
    ov = img.copy()
    for k, s in enumerate(segs):
        col = (0, 255, 0) if inl[k] else (0, 0, 255)
        cv2.line(ov, (int(s[0]), int(s[1])), (int(s[2]), int(s[3])), col, 2)
    cv2.imwrite(a.out, ov)
    print("overlay (green = used, red = ignored):", a.out)
