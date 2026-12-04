"""Shirt textures cut from the owner's flat-lay photos of 2026-12-03, in the layout people.py expects.

    python -I make_textures_real.py PHOTO_DIR OUT_DIR

PHOTO_DIR holds IMG_2422.jpg (front), IMG_2428.jpg (back) and IMG_2423.jpg (front with US Letter sheets), as
converted by the 2026-12-03 review. Writes OUT_DIR/{torso_front,torso_back,sleeve_L,sleeve_R}.png, the same
without print in OUT_DIR/blank/, base.json (mean cloth colour, for people.py's tinting) and textures_check.png.

Steps:
1. Straighten each photo onto the floor using grout crossings of the square tiles (picked by eye, below).
2. Remove the indoor light: a smooth light field is fitted to the tiles around the shirt, and colours become
   reflectance by comparing with the tiles, whose reflectance is set from the white Letter sheet in IMG_2423
   (paper taken as 0.88). Folds and creases stay in the image.
3. Cut the panels. Torso: side seam to side seam across the texture width (people.py maps the front half of the
   body onto the full width), top row at the front neckline, 0.85 m tall. Sleeves: the visible face of each flat
   sleeve is half the way round the arm (front photo: front half; back photo: back half); the top edge in the
   photo is the outer side of the arm. The sleeve runs from the drop-shoulder seam (texture t = 0.15) to the
   cuff (t = 1).
4. Print-free versions: print pixels are filled from the surrounding cloth, and fine grain from the back panel
   is added back so the patch is not smooth.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

PPT = 650                       # output pixels per floor tile
TILE_M = 0.328                  # tile size from the Letter sheet (21.59 cm edge), measured 2026-12-03
PX_PER_M = PPT / TILE_M
TEX_LENGTH = 0.85               # must match people.py
SEAM_T = 0.15                   # where the drop-shoulder seam sits along the arm texture
PAPER_REFLECTANCE = 0.88        # assumed for plain white copy paper

# grout crossings: (x, y) in the photo, (i, j) on the tile grid; crop box in tile units
PHOTOS = {
    "front": {"file": "IMG_2422.jpg", "crop": (-1.8, -0.3, 5.4, 3.2), "neck": (1675, 700),
              "points": [(306, 1651, -1, 0), (1056, 1663, 0, 0), (1805, 1674, 1, 0), (2570, 1686, 2, 0),
                         (3335, 1698, 3, 0), (4116, 1710, 4, 0), (383, 4273, 0, 3), (1509, 4327, 1, 3),
                         (2656, 4382, 2, 3), (3794, 4437, 3, 3)]},
    "back": {"file": "IMG_2428.jpg", "crop": (-0.8, 0.3, 5.0, 3.0), "neck": (1464, 216),
             "points": [(643, 1687, 0, 0), (1300, 1677, 1, 0), (1958, 1667, 2, 0), (2632, 1657, 3, 0),
                        (3320, 1647, 4, 0), (490, 3750, 0, 3), (1218, 3760, 1, 3), (1949, 3769, 2, 3),
                        (2693, 3779, 3, 3), (3458, 3789, 4, 3)]},
    "paper": {"file": "IMG_2423.jpg", "crop": (-1.2, -0.6, 4.6, 3.4), "neck": (1392, 869),
              "paper": [(754, 351), (1017, 362), (996, 650), (735, 625)],          # top sheet, at 400 px per tile
              "points": [(903, 1568, 0, 0), (1668, 1555, 1, 0), (2433, 1543, 2, 0), (3183, 1531, 3, 0),
                         (3947, 1519, 4, 0), (606, 4092, 0, 3), (1597, 4064, 1, 3), (2586, 4036, 2, 3),
                         (3565, 4009, 3, 3)]},
}
FRONT_PHOTOS = ["IMG_2419.jpg", "IMG_2420.jpg", "IMG_2421.jpg", "IMG_2422.jpg", "IMG_2423.jpg"]   # 2417, 2418: dog on the sleeves
BACK_PHOTOS = ["IMG_2425.jpg", "IMG_2426.jpg", "IMG_2427.jpg", "IMG_2428.jpg"]                  # 2433: ultra-wide lens, bent lines
NECK_DROP_M = 0.07             # back neck seam above the front neckline seam (front photo: 8.9 cm to the rib top, less the rib)


def to_linear(im):
    x = im.astype(np.float32) / 255
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return (np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055) * 255 + 0.5).astype(np.uint8)


def rectify(photo_dir, cfg, ppt):
    src = np.float32([p[:2] for p in cfg["points"]])
    i0, j0, i1, j1 = cfg["crop"]
    dst = (np.float32([p[2:] for p in cfg["points"]]) - [i0, j0]) * ppt
    h, _ = cv2.findHomography(src, dst, 0)
    im = cv2.imread(str(photo_dir / cfg["file"]))
    size = (int(round((i1 - i0) * ppt)), int(round((j1 - j0) * ppt)))
    valid = cv2.warpPerspective(np.full(im.shape[:2], 255, np.uint8), h, size, flags=cv2.INTER_NEAREST) > 0
    return cv2.warpPerspective(im, h, size, flags=cv2.INTER_CUBIC), valid


def shirt_mask(im, valid):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    blue = (hsv[..., 0] * 2 > 200) & (hsv[..., 0] * 2 < 250) & (hsv[..., 1] > 80) & valid
    blue = cv2.morphologyEx(blue.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(blue)
    big = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    contours, _ = cv2.findContours(big, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    filled = np.zeros_like(big)
    cv2.drawContours(filled, contours, -1, 1, -1)
    return filled.astype(bool)


def tile_pixels(im, valid, exclude):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    away = cv2.dilate(exclude.astype(np.uint8), np.ones((61, 61), np.uint8)) == 0
    keep = valid & away & (hsv[..., 1] < 90) & (hsv[..., 2] > 120)
    return cv2.erode(keep.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)   # drops grout lines


def light_field(lin, tiles, near):
    """Quadratic fit, per channel, of the tiles' linear colour, using tiles near the shirt."""
    ys, xs = np.nonzero(tiles & near)
    pick = np.random.default_rng(0).choice(len(xs), min(len(xs), 40000), replace=False)
    ys, xs = ys[pick], xs[pick]
    h, w = lin.shape[:2]
    def basis(x, y):
        x, y = x / w - 0.5, y / h - 0.5
        return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1)
    a = basis(xs.astype(np.float32), ys.astype(np.float32))
    gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
    field = np.empty_like(lin)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(a, lin[ys, xs, c], rcond=None)
        field[..., c] = basis(gx, gy) @ coef
    return np.maximum(field, 1e-4)


def tile_reflectance(photo_dir):
    cfg = PHOTOS["paper"]
    im, valid = rectify(photo_dir, cfg, 400)
    lin = to_linear(im)
    poly = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(poly, [np.int32(cfg["paper"])], 1)
    paper = cv2.erode(poly, np.ones((41, 41), np.uint8)).astype(bool)
    near = cv2.dilate(poly, np.ones((401, 401), np.uint8)).astype(bool)
    tiles = tile_pixels(im, valid, shirt_mask(im, valid) | poly.astype(bool)) & near
    p, t = np.median(lin[paper], 0), np.median(lin[tiles], 0)
    return t / p * PAPER_REFLECTANCE


def reflectance(photo_dir, cfg, t_refl):
    im, valid = rectify(photo_dir, cfg, PPT)
    mask = shirt_mask(im, valid)
    lin = to_linear(im)
    near = cv2.dilate(mask.astype(np.uint8), np.ones((int(PPT * 1.2),) * 2, np.uint8)).astype(bool)
    field = light_field(lin, tile_pixels(im, valid, mask), near)
    return lin / field * t_refl, mask, im


def body_bounds(mask, neck_y):
    """Side seams (median body edges in the lower body) and hem, in pixels."""
    rows = range(int(neck_y + 0.30 * PX_PER_M), int(neck_y + 0.58 * PX_PER_M), 4)
    cx = int(np.median(np.nonzero(mask[int(neck_y + 0.45 * PX_PER_M)])[0]))
    left, right = [], []
    for y in rows:
        xs = np.nonzero(mask[y])[0]
        runs = np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1)
        r = next((r for r in runs if len(r) and r[0] <= cx <= r[-1]), None)
        if r is not None:
            left.append(r[0])
            right.append(r[-1])
    col = np.nonzero(mask[:, cx])[0]
    return int(np.median(left)), int(np.median(right)), int(col.max())


def fill_outside(img, keep):
    """Replace pixels outside the shirt with nearby cloth."""
    small = cv2.resize(img, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    hole = cv2.resize((~keep).astype(np.uint8), (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST)
    filled = cv2.inpaint(to_srgb(small), hole, 9, cv2.INPAINT_TELEA)
    big = to_linear(cv2.resize(filled, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC))
    return np.where(keep[..., None], img, big)


def torso(refl, mask, neck, front):
    x_l, x_r, hem = body_bounds(mask, neck[1])
    top = neck[1] if front else neck[1] + NECK_DROP_M * PX_PER_M
    h = int(TEX_LENGTH * PX_PER_M)
    w = x_r - x_l
    map_x, map_y = np.meshgrid(np.linspace(x_l, x_r, w, dtype=np.float32), np.arange(h, dtype=np.float32) + np.float32(top))
    panel = cv2.remap(refl, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    keep = cv2.remap(mask.astype(np.uint8), map_x, map_y, cv2.INTER_NEAREST, borderValue=0).astype(bool)
    keep = cv2.erode(keep.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    info = {"side_seams_px": [x_l, x_r], "flat_width_cm": round(w / PX_PER_M * 100, 1),
            "hem_below_top_cm": round((hem - top) / PX_PER_M * 100, 1)}
    return fill_outside(panel, keep), info, (x_l, x_r, hem)


def sleeve_strips(refl, mask, bounds, rows=900, cols=320):
    """The two flat sleeves as strips: rows run seam to cuff, columns top edge (outer side) to bottom edge."""
    x_l, x_r, hem = bounds
    h, w = mask.shape
    gy, gx = np.mgrid[0:h, 0:w]
    out = {}
    for side, region in (("viewer_left", (gx < x_l) & (gy < hem)), ("viewer_right", (gx > x_r) & (gy < hem))):
        m = mask & region
        n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
        m = lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
        ys, xs = np.nonzero(m)
        pts = np.stack([xs, ys], 1).astype(np.float64)
        centre = pts.mean(0)
        axis = np.linalg.svd(pts - centre, full_matrices=False)[2][0]
        if (axis[0] < 0) == (side == "viewer_right"):
            axis = -axis                                     # point from the body outwards
        perp = np.array([axis[1], -axis[0]])
        if perp[1] > 0:
            perp = -perp                                     # point up the image (outer side of the arm)
        along, across = (pts - centre) @ axis, (pts - centre) @ perp
        seam_x = x_l if side == "viewer_left" else x_r
        t0 = (seam_x - centre[0]) / axis[0]                  # where the axis meets the side seam
        t1 = np.percentile(along, 99.8)
        r = np.linspace(t0, t1, rows)
        # the sleeve tapers: find its top and bottom edge on each row across the arm
        span = np.linspace(across.max() * 1.1, across.min() * 1.1, 600)
        sx = centre[0] + r[:, None] * axis[0] + span[None, :] * perp[0]
        sy = centre[1] + r[:, None] * axis[1] + span[None, :] * perp[1]
        inside = cv2.remap(m.astype(np.uint8), sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_NEAREST, borderValue=0)
        hi, lo = np.empty(rows), np.empty(rows)
        for k in range(rows):
            idx = np.nonzero(inside[k])[0]
            hi[k], lo[k] = (span[idx[0]], span[idx[-1]]) if len(idx) else (np.nan, np.nan)
        good = ~np.isnan(hi)
        hi = np.interp(np.arange(rows), np.nonzero(good)[0], hi[good])
        lo = np.interp(np.arange(rows), np.nonzero(good)[0], lo[good])
        win = 41
        pad = lambda a: np.pad(a, win // 2, mode="edge")
        hi = np.convolve(pad(hi), np.ones(win) / win, "valid")
        lo = np.convolve(pad(lo), np.ones(win) / win, "valid")
        # keep the outer fold (top edge), where the lettering wraps round; trim the inner fold more
        frac = np.linspace(0, 1, cols)[None, :]
        c = (hi - 0.01 * (hi - lo))[:, None] * (1 - frac) + (lo + 0.04 * (hi - lo))[:, None] * frac
        px = (centre[0] + r[:, None] * axis[0] + c * perp[0]).astype(np.float32)
        py = (centre[1] + r[:, None] * axis[1] + c * perp[1]).astype(np.float32)
        out[side] = cv2.remap(refl, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out[side + "_map"] = (px, py)
        out[side + "_region"] = m
        out[side + "_len_cm"] = round((t1 - t0) / PX_PER_M * 100, 1)
        out[side + "_flat_width_cm"] = round(float(np.median(hi - lo)) / PX_PER_M * 100, 1)
    return out


def register(ref_im8, region, photo, half=None, max_ref=1800, max_photo=2200):
    """Homography taking a photo onto a reference sleeve, from SIFT matches on the lettering and cloth.
    half: "viewer_left" or "viewer_right" searches only that 60% of the photo, since both sleeves carry
    similar lettering and a match could otherwise land on the wrong one."""
    ys, xs = np.nonzero(cv2.dilate(region.astype(np.uint8), np.ones((81, 81), np.uint8)))
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    fr = min(1.0, max_ref / max(x1 - x0, y1 - y0))
    ref = cv2.resize(ref_im8[y0:y1, x0:x1], None, fx=fr, fy=fr, interpolation=cv2.INTER_AREA)
    px0 = 0
    if half:
        w = photo.shape[1]
        px0 = 0 if half == "viewer_left" else int(w * 0.4)
        photo = photo[:, px0:px0 + int(w * 0.6)]
    fp = min(1.0, max_photo / max(photo.shape[:2]))
    pic = cv2.resize(photo, None, fx=fp, fy=fp, interpolation=cv2.INTER_AREA)
    sift = cv2.SIFT_create(12000)
    kr, dr = sift.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None)
    kp, dp = sift.detectAndCompute(cv2.cvtColor(pic, cv2.COLOR_BGR2GRAY), None)
    if dr is None or dp is None:
        return None, 0
    pairs = cv2.BFMatcher().knnMatch(dp, dr, k=2)
    good = [a for a, b in (p for p in pairs if len(p) == 2) if a.distance < 0.72 * b.distance]
    if len(good) < 20:
        return None, len(good)
    src = np.float32([kp[g.queryIdx].pt for g in good])
    dst = np.float32([kr[g.trainIdx].pt for g in good])
    h, inl = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
    if h is None:
        return None, 0
    full = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]]) @ np.diag([1 / fr, 1 / fr, 1]) @ h @ np.diag([fp, fp, 1]) @ np.array([[1, 0, -px0], [0, 1, 0], [0, 0, 1]])
    return full, int(inl.sum())


def fine_align(ref, img, valid):
    """Small affine correction of a registered strip onto the reference strip (ECC on grey levels)."""
    g = lambda a: cv2.GaussianBlur(cv2.cvtColor(to_srgb(a), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, (0, 0), 1.5)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        _, warp = cv2.findTransformECC(g(ref), g(img), warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-5), valid.astype(np.uint8), 5)
    except cv2.error:
        return None, None
    size = (ref.shape[1], ref.shape[0])
    flags = cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP
    return cv2.warpAffine(img, warp, size, flags=flags), cv2.warpAffine(valid.astype(np.uint8), warp, size, flags=cv2.INTER_NEAREST + cv2.WARP_INVERSE_MAP).astype(bool)


def cloth_or_print(lin):
    hsv = cv2.cvtColor(to_srgb(lin), cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
    return (((h > 195) & (h < 250) & (s > 60)) | ((s < 110) & (v > 110) & ((h > 160) | (s < 25)))) & (v > 15)


def fuse_face(ref, side, photos, report_key, report):
    """One flat face of a sleeve, combined from every photo that shows it (per-pixel median)."""
    px, py = ref["strips"][side + "_map"]
    region = ref["strips"][side + "_region"]
    base = ref["strips"][side]
    stack, used, skipped = [base], [ref["file"]], {}
    for path in photos:
        if path.name == ref["file"]:
            continue
        photo = cv2.imread(str(path))
        h, inliers = register(ref["im8"], region, photo, side)
        if h is None or inliers < 25:
            skipped[path.name] = f"{inliers} matches"
            continue
        size = (ref["im8"].shape[1], ref["im8"].shape[0])
        warped = cv2.warpPerspective(photo, h, size, flags=cv2.INTER_CUBIC)
        valid = cv2.warpPerspective(np.full(photo.shape[:2], 255, np.uint8), h, size, flags=cv2.INTER_NEAREST) > 0
        lin = to_linear(warped)
        strip = cv2.remap(lin, px, py, cv2.INTER_LINEAR)
        ok = cv2.remap(valid.astype(np.uint8), px, py, cv2.INTER_NEAREST).astype(bool) & cloth_or_print(strip)
        if ok.mean() < 0.25:                                # partial views fill only what they show
            skipped[path.name] = f"only {ok.mean():.0%} of the face in view"
            continue
        cloth = ok & (cv2.cvtColor(to_srgb(base), cv2.COLOR_BGR2HSV)[..., 1] > 60)
        gain = np.median(base[cloth], 0) / np.maximum(np.median(strip[cloth], 0), 1e-4)
        strip, ok2 = fine_align(base, strip * gain, ok)
        if strip is None:
            skipped[path.name] = "fine alignment failed"
            continue
        diff = np.abs(strip - base).mean(2)
        if np.median(diff[ok2]) > 0.05:                    # did not line up
            skipped[path.name] = f"misfit {np.median(diff[ok2]):.3f}"
            continue
        stack.append(np.where(ok2[..., None], strip, np.nan))
        used.append(path.name)
    fused = np.nanmedian(np.stack(stack), 0) if len(stack) > 2 else (np.nanmean(np.stack(stack), 0) if len(stack) == 2 else base)
    fused = np.where(np.isnan(fused), base, fused)
    report[report_key] = {"used": used, "skipped": skipped}
    return fused.astype(np.float32)


def join_fold(front, back):
    """Slide the back face along the sleeve so lettering crossing the outer fold lines up with the front face."""
    band = max(4, front.shape[1] // 25)
    prof = lambda s: print_mask(s[:, :band]).mean(1).astype(np.float32)
    pf, pb = prof(front), prof(back)
    n, best, score = len(pf), 0, -1.0
    for d in range(-n // 8, n // 8 + 1):
        a, b = (pf[d:], pb[:n - d]) if d >= 0 else (pf[:n + d], pb[-d:])
        if a.std() > 0 and b.std() > 0:
            c = float(np.corrcoef(a, b)[0, 1])
            if c > score:
                best, score = d, c
    m = np.float32([[1, 0, 0], [0, 1, best]])               # back row r moves to r + best
    return cv2.warpAffine(back, m, (back.shape[1], back.shape[0]), borderMode=cv2.BORDER_REPLICATE), best, round(score, 3)


def sleeve_texture(front_strip, back_strip, arm, sw=1024, sh=1400):
    """u goes round the arm (0.5 front; outer side 0.75 for L, 0.25 for R); v shoulder (top) to cuff."""
    tex = np.zeros((sh, sw, 3), np.float32)
    t = np.arange(sh) / (sh - 1)
    rows = np.clip((t - SEAM_T) / (1 - SEAM_T), 0, 1) * (front_strip.shape[0] - 1)
    for col in range(sw):
        u = (col + 0.5) / sw
        if arm == "L":
            front = 0.25 <= u <= 0.75
            s = (0.75 - u) / 0.5 if front else ((u - 0.75) % 1) / 0.5
        else:
            front = 0.25 <= u <= 0.75
            s = (u - 0.25) / 0.5 if front else ((0.25 - u) % 1) / 0.5
        strip = front_strip if front else back_strip
        c = np.clip(s, 0, 1) * (strip.shape[1] - 1)
        tex[:, col] = cv2.remap(strip, np.full((sh, 1), c, np.float32), rows[:, None].astype(np.float32), cv2.INTER_LINEAR)[:, 0]
    # floor tile caught at the sleeve edges: cream (warm hue), unlike the bluish-white print
    hsv = cv2.cvtColor(to_srgb(tex), cv2.COLOR_BGR2HSV)
    floor = (hsv[..., 0] * 2 >= 15) & (hsv[..., 0] * 2 <= 75) & (hsv[..., 1] > 20) & (hsv[..., 2] > 90)
    floor = cv2.dilate(floor.astype(np.uint8), np.ones((11, 11), np.uint8)).astype(bool)
    return fill_outside(tex, ~floor) if floor.any() else tex


def print_mask(tex):
    srgb = to_srgb(tex)
    hsv = cv2.cvtColor(srgb, cv2.COLOR_RGB2HSV)
    m = (hsv[..., 1] < 110) & (hsv[..., 2] > 95)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return cv2.dilate(m, np.ones((9, 9), np.uint8)).astype(bool)


def blank(tex, grain_source):
    """Fill print with the local cloth colour (from unprinted pixels only) plus real grain from the back panel."""
    m = cv2.dilate(print_mask(tex).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(np.float32)
    w = (1 - m)[..., None]
    sigma = 25
    low = cv2.GaussianBlur(tex * w, (0, 0), sigma) / np.maximum(cv2.GaussianBlur(w, (0, 0), sigma)[..., None], 1e-4)
    hp = grain_source - cv2.GaussianBlur(grain_source, (0, 0), sigma)
    reps = (int(np.ceil(tex.shape[0] / hp.shape[0])) + 1, int(np.ceil(tex.shape[1] / hp.shape[1])) + 1, 1)
    grain = np.tile(hp, reps)[:tex.shape[0], :tex.shape[1]]
    soft = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    return np.clip(tex * (1 - soft) + (low + grain) * soft, 0, 1)


def main():
    photo_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    (out / "blank").mkdir(parents=True, exist_ok=True)
    t_refl = tile_reflectance(photo_dir)
    report = {"tile_reflectance_rgb": [round(float(v), 3) for v in t_refl[::-1]], "px_per_cm": round(PX_PER_M / 100, 2)}
    panels, refs = {}, {}
    for view in ("front", "back", "paper"):
        cfg = PHOTOS[view]
        refl, mask, im8 = reflectance(photo_dir, cfg, t_refl)
        neck = (cfg["neck"][0] * PPT / 500, cfg["neck"][1] * PPT / 500)     # picked at 500 px per tile
        panels[view], report[f"torso_{view}"], bounds = torso(refl, mask, neck, view != "back")
        strips = sleeve_strips(refl, mask, bounds)
        refs[view] = {"file": cfg["file"], "im8": im8, "strips": strips}
        report[f"sleeves_{view}"] = {k: v for k, v in strips.items() if k.endswith("_cm")}
    # Each flat face of each sleeve, combined from every flat-lay photo that shows it. The wearer's left sleeve is on
    # the viewer's right in front photos and on the viewer's left in back photos. In IMG_2422 the wearer's left cuff
    # runs off the photo, so that face is built on IMG_2423.
    fronts = [photo_dir / f for f in FRONT_PHOTOS]
    backs = [photo_dir / f for f in BACK_PHOTOS]
    faces = {"L_front": fuse_face(refs["paper"], "viewer_right", fronts, "photos_L_front", report),
             "R_front": fuse_face(refs["front"], "viewer_left", fronts, "photos_R_front", report),
             "L_back": fuse_face(refs["back"], "viewer_left", backs, "photos_L_back", report),
             "R_back": fuse_face(refs["back"], "viewer_right", backs, "photos_R_back", report)}
    sleeves, unrolled = {}, []
    for arm in "LR":
        back, shift, score = join_fold(faces[f"{arm}_front"], faces[f"{arm}_back"])
        report[f"fold_join_{arm}"] = {"back_shift_rows": shift, "match": score}
        sleeves[arm] = sleeve_texture(faces[f"{arm}_front"], back, arm)
        # unrolled view: back face (inner edge to outer fold), then front face (outer fold to inner edge)
        unrolled.append(to_srgb(np.hstack([back[:, ::-1], faces[f"{arm}_front"]])))
    cv2.imwrite(str(out / "sleeves_unrolled.png"), np.hstack([unrolled[0], np.zeros((unrolled[0].shape[0], 20, 3), np.uint8), unrolled[1]]))
    textures = {"torso_front": panels["front"], "torso_back": panels["back"], "sleeve_L": sleeves["L"], "sleeve_R": sleeves["R"]}
    grain_source = panels["back"][200:900, 100:-100]
    cloth = []
    for name, tex in textures.items():
        cv2.imwrite(str(out / f"{name}.png"), to_srgb(tex))
        # the plain front is the real back panel (same cloth, no print, no heart-shaped wash), mirrored
        b = cv2.resize(panels["back"][:, ::-1], (tex.shape[1], tex.shape[0])) if name == "torso_front" else blank(tex, grain_source)
        cv2.imwrite(str(out / "blank" / f"{name}.png"), to_srgb(b))
        cloth.append(b.reshape(-1, 3))
    mean_lin = np.median(np.concatenate(cloth), 0)
    srgb = to_srgb(mean_lin[None, None])[0, 0][::-1]
    report["shirt_base_srgb"] = [int(v) for v in srgb]
    report["rib_srgb"] = [int(v * 0.92) for v in srgb]
    (out / "base.json").write_text(json.dumps({"shirt_base": report["shirt_base_srgb"], "rib": report["rib_srgb"]}, indent=1))
    (out / "report.json").write_text(json.dumps(report, indent=1))
    show = [cv2.resize(to_srgb(textures[n]), (300, 420)) for n in textures] + \
           [cv2.resize(cv2.imread(str(out / "blank" / f"{n}.png")), (300, 420)) for n in textures]
    cv2.imwrite(str(out / "textures_check.png"), np.vstack([np.hstack(show[:4]), np.hstack(show[4:])]))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
