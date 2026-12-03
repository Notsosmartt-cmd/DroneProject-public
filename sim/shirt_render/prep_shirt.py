"""Cut the shirt out of the flat-lay photos and save a texture, mask and depth map per side.
Usage: python prep_shirt.py   (reads source/front.jpg and source/back.jpg, writes out/)"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
# clockwise quarter turns needed to put the collar at the top
TURNS = {"front": 1, "back": 0}

for side, turns in TURNS.items():
    im = ImageOps.exif_transpose(Image.open(HERE / "source" / f"{side}.jpg")).convert("RGB")
    rgb = np.rot90(np.asarray(im), k=-turns).copy()
    scale = 1600 / max(rgb.shape[:2])
    rgb = cv2.resize(rgb, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    blue = cv2.inRange(hsv, (98, 140, 30), (132, 255, 255))
    blue = cv2.morphologyEx(blue, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    blue = cv2.morphologyEx(blue, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    contours, _ = cv2.findContours(blue, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    core = np.zeros_like(blue)
    cv2.drawContours(core, [max(contours, key=cv2.contourArea)], -1, 255, -1)  # fills the white print
    # White lettering that reaches the sleeve edge is not blue, so let GrabCut recover it.
    white = cv2.inRange(hsv, (0, 0, 175), (179, 45, 255))
    near = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71)))
    gc = np.full(core.shape, cv2.GC_BGD, np.uint8)
    gc[near > 0] = cv2.GC_PR_BGD
    gc[(near > 0) & (white > 0)] = cv2.GC_PR_FGD
    gc[core > 0] = cv2.GC_FGD
    cv2.setRNGSeed(0)
    cv2.grabCut(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    grown = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    grown = cv2.morphologyEx(grown, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    contours, _ = cv2.findContours(grown, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    mask = np.zeros_like(blue)
    cv2.drawContours(mask, [max(contours, key=cv2.contourArea)], -1, 255, -1)
    mask = cv2.erode(mask, np.ones((3, 3), np.uint8), iterations=2)
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    rgb, mask = rgb[y0:y1, x0:x1], mask[y0:y1, x0:x1]
    fill = np.median(rgb[(mask > 0) & (cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[..., 1] > 160)], axis=0)
    tex = np.where(mask[..., None] > 0, rgb, fill.astype(np.uint8))
    Image.fromarray(tex.astype(np.uint8)).save(OUT / f"{side}_texture.png")
    Image.fromarray(mask).save(OUT / f"{side}_mask.png")
    dist = cv2.distanceTransform(np.pad(mask, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
    # width of the body just above the hem, used to scale the model to metres
    row = mask[int(mask.shape[0] * 0.90)] > 0
    edges = np.flatnonzero(np.diff(np.r_[0, row.astype(np.int8), 0]))
    runs = edges.reshape(-1, 2)
    a, b = max(runs, key=lambda r: r[1] - r[0])
    np.savez(OUT / f"{side}.npz", mask=mask > 0, dist=dist, hem_px=b - a, hem_mid=(a + b) / 2)
    print(side, "size", mask.shape[::-1], "hem px", b - a, "fill rgb", fill.astype(int))
