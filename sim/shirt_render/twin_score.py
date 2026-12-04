"""Score the window-twin renders the same way as the real 2026-12-03 crops, for each shirt texture set.

    python twin_score.py CLASSIFIER EVAL_JSON DETECTOR REAL_DATA_DIR twin/real twin/v1 [--out twin/eval_x.json] [--lawn-ref]

For each render: the stock person detector (1280 input) finds the person, the box is cut and padded to a square
(as real_label.py does), and the classifier and colour check score it with the thresholds in EVAL_JSON. Each render
is scored three ways, each saved as JPEG at quality 85 like phone video: plain; with a simple camera response
(exposure and saturation) fitted so the shirt's blue matches IMG_2415; and with a glass stand-in (light lost, veil,
washed-out colour, glare bands) fitted on top so it matches IMG_2416. The fit uses the real footage, so after it the
colour check is no longer an independent test; the classifier is. Two more variants add blur: a camera blur fitted so the shirt area's sharpness (crop scaled to 256 px tall)
matches IMG_2415, and a further glass blur after the glass stand-in fitted to IMG_2416. Also measures the blue of the shirt in each crop. The real crops' figures by view come from REAL_DATA_DIR/scores/per_crop_v1.csv and views.csv.
--lawn-ref fits the camera to two references, the shirt's blue and the lawn's brightness in IMG_2415, with a tone
curve as well as gain and saturation (a plain gain matched on the dark shirt alone over-brightened the lawn 2x).
Writes twin/twin_eval.json (or --out). Grid fits run on all crops at once across threads, the blur fit works on the
person plus a margin rather than the full frame, and the detector takes frames in batches (2026-12-03: about 19
minutes a set before, run one step at a time).
"""
import csv
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np
from ultralytics import YOLO

from effects import square
from eval_classifier import classifier_scores, colour_score

VIEWS = ("front", "side", "back")
POOL = ThreadPoolExecutor(os.cpu_count() or 4)     # OpenCV and large NumPy steps release the GIL
MARGIN = 32                                        # px around a crop, so blur near its edge matches the full frame


def detect(detector, images, batch=16):
    """Largest-confidence person box per image (or None), the detector fed in batches."""
    out = []
    for start in range(0, len(images), batch):
        for r in detector.predict(images[start:start + batch], imgsz=1280, conf=0.25, classes=[0], verbose=False):
            b = r.boxes
            out.append(b.xyxy[int(b.conf.argmax())].cpu().numpy().astype(int) if len(b) else None)
    return out


def soften(x, sigma):
    """Lens, focus and compression softness stand-in: Gaussian blur, sigma in full-frame pixels (float image)."""
    return cv2.GaussianBlur(x, (0, 0), sigma) if sigma > 0 else x


def sharpness(crop):
    """Edge strength of the shirt area relative to its contrast, measured on the person crop scaled to 256 px tall
    (so footage filmed closer or further is compared at the same size)."""
    h, w = crop.shape[:2]
    g = cv2.cvtColor(cv2.resize(crop, (max(8, round(w * 256 / h)), 256), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    torso = g[56:133, g.shape[1] // 4:3 * g.shape[1] // 4].astype(np.float32)
    return float(np.mean(np.abs(cv2.Laplacian(torso, cv2.CV_32F))) / (torso.std() + 1e-3))


def real_sharpness(data):
    """Median sharpness of the real target crops, by video, from the labelled frames (boxes not touching the edge)."""
    out = {}
    for r in csv.DictReader(open(data / "labels" / "index.csv")):
        if r["status"] != "target" or r["touches_edge"] == "1":
            continue
        label = data / "labels" / "yolo" / (Path(r["frame"]).stem + ".txt")
        im = cv2.imread(str(data / "frames" / r["video"] / "person_span" / r["frame"]))
        if im is None or not label.exists() or not label.read_text().strip():
            continue
        _, cx, cy, bw, bh = map(float, label.read_text().split("\n")[0].split())
        H, W = im.shape[:2]
        x0, y0 = max(0, int((cx - bw / 2) * W)), max(0, int((cy - bh / 2) * H))
        out.setdefault(r["video"], []).append(sharpness(im[y0:int((cy + bh / 2) * H), x0:int((cx + bw / 2) * W)]))
    return {v: float(np.median(x)) for v, x in out.items()}


def fit_blur(pieces, target, make):
    """Pick the blur whose median crop sharpness (after make, blur, JPEG) comes closest to the real footage.

    pieces: (image cut with MARGIN px round the person box, box inside that cut). make and soften act per pixel or
    locally, so working on the cut gives the full-frame result except for JPEG block alignment (negligible)."""
    def median_sharpness(sigma):
        vals = []
        for im, (x0, y0, x1, y1) in pieces:
            out = jpeg(to8(soften(make(im), sigma)))
            vals.append(sharpness(out[y0:y1, x0:x1]))
        return float(np.median(vals))

    sigmas = np.arange(0, 6.01, 0.25)
    errs = [abs(m - target) for m in POOL.map(median_sharpness, sigmas)]
    k = int(np.argmin(errs))                        # first minimum, as the old sequential loop picked
    return float(sigmas[k]), round(float(errs[k]), 3)


def respond(im, gain, sat, gamma=1.0):
    """Camera response stand-in: saturation about the grey level, a tone curve (gamma under 1 lifts dark tones more
    than mid tones, as phone cameras do), then exposure gain (sRGB, 0-1 floats). gamma 1 is the earlier plain gain."""
    x = im.astype(np.float32) / 255
    grey = x.mean(2, keepdims=True)
    y = np.clip(grey + sat * (x - grey), 0, 1)
    return np.clip((y ** gamma if gamma != 1.0 else y) * gain, 0, 1)


def grass_value(img):
    """Median brightness (%) of green ground pixels (hue 60-160, saturation over 25%)."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0] * 2.0, hsv[..., 1] / 2.55, hsv[..., 2] / 2.55
    m = (h > 60) & (h < 160) & (s > 25) & (v > 5)
    return float(np.median(v[m])) if m.sum() > 500 else np.nan


def real_grass(data, video="v2415"):
    """Median green-ground brightness over the real video's frames (every third, as light_check.py)."""
    frames = sorted((data / "frames" / video).glob("*/*.jpg"))[::3][:60]
    return float(np.nanmedian(list(POOL.map(lambda f: grass_value(cv2.resize(cv2.imread(str(f)), (270, 480), interpolation=cv2.INTER_AREA)), frames))))


def fit_camera(crops, frames, target_sv, grass_target, grid):
    """Camera fit to two references at once: the shirt's blue (saturation, brightness) and the lawn's brightness.
    Each setting is scored on all crops stacked and on all (small) frames stacked, settings in parallel."""
    stack = np.concatenate([cv2.resize(c, (96, 96), interpolation=cv2.INTER_AREA) for c in crops], 0)
    small = np.concatenate([cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA) for f in frames], 0)

    def error(params):
        stats = blue_stats(to8(respond(stack, *params)))
        if len(stats) < 200:
            return np.inf
        s, v = np.median(stats[:, 1]), np.median(stats[:, 2])
        g = grass_value(to8(respond(small, *params)))
        return (s - target_sv[0]) ** 2 + (v - target_sv[1]) ** 2 + (0 if np.isnan(g) else (g - grass_target) ** 2)

    errs = list(POOL.map(error, grid))
    k = int(np.argmin(errs))
    return grid[k], round(float(errs[k]) ** 0.5, 1)


def glass(x, keep, veil, sat, bands=None):
    """Hazy window stand-in: light lost through the glass, a flat veil, washed-out colour, faint glare bands.
    bands: (period, phase) of the glare bands, or None for none."""
    grey = x.mean(2, keepdims=True)
    y = (grey + sat * (x - grey)) * keep + veil
    if bands is not None:
        rows = np.arange(x.shape[0], dtype=np.float32)[:, None, None]
        y = y + 0.03 * np.sin(rows / bands[0] + bands[1])
    return np.clip(y, 0, 1)


def to8(x):
    return (x * 255 + 0.5).astype(np.uint8)


def fit(crops, target_sv, make, grid):
    """Pick the setting whose shirt-blue saturation and brightness come closest to the real footage.

    All crops (96 x 96) are processed as one stacked image per setting, and settings run in parallel; the pixels
    pooled and the first-best rule are the same as setting-by-setting, crop-by-crop."""
    stack = np.concatenate([cv2.resize(c, (96, 96), interpolation=cv2.INTER_AREA) for c in crops], 0)   # (n*96, 96, 3)

    def error(params):
        stats = blue_stats(to8(make(stack, *params)))
        if len(stats) < 200:
            return np.inf
        s, v = np.median(stats[:, 1]), np.median(stats[:, 2])
        return (s - target_sv[0]) ** 2 + (v - target_sv[1]) ** 2

    errs = list(POOL.map(error, grid))
    k = int(np.argmin(errs))
    return grid[k], round(float(errs[k]) ** 0.5, 1)


def jpeg(im, q=85):
    return cv2.imdecode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, q])[1], cv2.IMREAD_COLOR)


def blue_stats(crop):
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0] * 2.0, hsv[..., 1] / 2.55, hsv[..., 2] / 2.55
    m = (h > 200) & (h < 245) & (s > 25) & (v > 8)
    return np.stack([h[m], s[m], v[m]], 1)


def real_by_view(data):
    views = {r["crop"]: r["view"] for r in csv.DictReader(open(data / "views.csv"))}
    rows = list(csv.DictReader(open(data / "scores" / "per_crop_v1.csv")))
    out = {}
    for video, name in (("v2415", "clear"), ("v2416", "hazy")):
        for v in VIEWS:
            sel = [r for r in rows if r["video"] == video and views.get(r["crop"]) == v]
            if sel:
                out[f"{name} {v}"] = {"crops": len(sel),
                                      "classifier": round(float(np.mean([float(r["classifier, as filmed"]) >= 0.87 for r in sel])), 3),
                                      "colour check": round(float(np.mean([float(r["colour check, as filmed"]) >= 0.12 for r in sel])), 3)}
    return out


REAL_BLUE = {"clear": (70, 33), "hazy": (45, 19)}      # median saturation, brightness of the shirt: IMG_2415, IMG_2416


def main():
    argv = sys.argv[1:]
    out = None
    two_refs = "--lawn-ref" in argv                   # camera fitted to the shirt and the lawn, with a tone curve
    if two_refs:
        argv.remove("--lawn-ref")
    if "--out" in argv:
        k = argv.index("--out")
        out = Path(argv[k + 1])
        del argv[k:k + 2]
    classifier, eval_json, detector, real_dir = YOLO(argv[0]), Path(argv[1]), YOLO(argv[2]), Path(argv[3])
    folders = argv[4:]
    thresholds = {k: v["threshold"] for k, v in json.loads(eval_json.read_text()).items()}
    sharp = real_sharpness(real_dir)
    grass_target = real_grass(real_dir) if two_refs else None
    result = {"thresholds": thresholds, "real": real_by_view(real_dir), "real shirt blue S/V": REAL_BLUE,
              "real sharpness (crop 256 px tall)": {k: round(v, 3) for k, v in sharp.items()},
              "camera fitted to": "shirt blue and lawn brightness (tone curve)" if two_refs else "shirt blue (plain gain)",
              "real lawn brightness %": grass_target}
    for folder in map(Path, folders):
        meta = json.loads((folder / "meta.json").read_text())["images"]
        frames = list(POOL.map(lambda m: cv2.imread(str(folder / "raw" / f"{m['file']}.png")), meta))
        # crops from the plain renders, for fitting the camera and glass stand-ins
        raw_crops, pieces = [], []
        for im, box in zip(frames, detect(detector, list(POOL.map(jpeg, frames)))):
            if box is None:
                continue
            x0, y0, x1, y1 = box
            raw_crops.append(im[y0:y1, x0:x1])
            if len(pieces) < 40:
                a, b = max(0, x0 - MARGIN), max(0, y0 - MARGIN)
                pieces.append((im[b:y1 + MARGIN, a:x1 + MARGIN], (x0 - a, y0 - b, x1 - a, y1 - b)))
        cam_grid = [(g, k) for g in np.linspace(0.8, 3.2, 25) for k in np.linspace(0.4, 1.2, 17)]
        if two_refs:
            grid3 = [(g, k, y) for g, k in cam_grid for y in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2)]
            cam, cam_err = fit_camera(raw_crops, frames[:40], REAL_BLUE["clear"], grass_target, grid3)
        else:
            cam, cam_err = fit(raw_crops, REAL_BLUE["clear"], lambda c, g, k: respond(c, g, k), cam_grid)
        cal = [to8(respond(c, *cam)).copy() for c in raw_crops]
        haze_grid = [(a, v, k) for a in np.linspace(0.3, 1.0, 15) for v in np.linspace(0.0, 0.12, 7) for k in np.linspace(0.3, 1.0, 8)]
        haze, haze_err = fit(cal, REAL_BLUE["hazy"], lambda c, a, v, k: glass(c.astype(np.float32) / 255, a, v, k), haze_grid)
        cam_blur, cam_blur_err = fit_blur(pieces, sharp["v2415"], lambda im: respond(im, *cam))
        haze_blur, haze_blur_err = fit_blur(pieces, sharp["v2416"], lambda im: glass(soften(respond(im, *cam), cam_blur), *haze))
        result[f"{folder.name} calibration"] = {"camera gain, saturation" + (", gamma" if two_refs else ""): [round(float(x), 3) for x in cam], "camera fit error": cam_err,
                                                "glass keep, veil, saturation": [round(float(x), 3) for x in haze], "glass fit error": haze_err,
                                                "camera blur sigma px": cam_blur, "camera blur fit error": cam_blur_err,
                                                "glass blur sigma px": haze_blur, "glass blur fit error": haze_blur_err}
        # glare bands drawn in the same order as the earlier one-frame-at-a-time version (seed 3), so runs repeat
        rng = np.random.default_rng(3)
        bands = {name: [(rng.uniform(60, 110), rng.uniform(0, 6)) for _ in frames]
                 for name in ("hazy (camera and glass fitted)", "hazy (camera, glass and blur fitted)")}
        variants = {"plain": lambda im, i: im,
                    "clear (camera fitted)": lambda im, i: to8(respond(im, *cam)),
                    "hazy (camera and glass fitted)": lambda im, i: to8(glass(respond(im, *cam), *haze, bands["hazy (camera and glass fitted)"][i])),
                    "clear (camera and blur fitted)": lambda im, i: to8(soften(respond(im, *cam), cam_blur)),
                    "hazy (camera, glass and blur fitted)": lambda im, i: to8(soften(glass(soften(respond(im, *cam), cam_blur), *haze,
                                                                                    bands["hazy (camera, glass and blur fitted)"][i]), haze_blur))}
        for variant, make in variants.items():
            crops, views, sizes, found = [], [], [], 0
            made = list(POOL.map(lambda i: jpeg(make(frames[i], i)), range(len(frames))))
            for m, im, box in zip(meta, made, detect(detector, made)):
                if box is None:
                    continue
                found += 1
                x0, y0, x1, y1 = box
                crops.append(square(im[y0:y1, x0:x1]))
                sizes.append((y1 - y0, x1 - x0))
                views.append(m["view"])
            views = np.array(views)
            cls = classifier_scores(classifier, crops) >= thresholds["classifier"]
            col = np.array([colour_score(c) for c in crops]) >= thresholds["colour check"]
            entry = {"renders": len(meta), "person found": found}
            for v in VIEWS:
                sel = views == v
                if sel.any():
                    entry[v] = {"crops": int(sel.sum()), "classifier": round(float(cls[sel].mean()), 3), "colour check": round(float(col[sel].mean()), 3)}
            stats = np.concatenate([blue_stats(c) for c in crops])
            entry["shirt blue median H/S/V"] = [int(x) for x in np.median(stats, 0).round()]
            entry["sharpness"] = round(float(np.median([sharpness(c[(c.shape[0] - h) // 2:(c.shape[0] + h) // 2, (c.shape[1] - w) // 2:(c.shape[1] + w) // 2])
                                                         for c, (h, w) in zip(crops, sizes)])), 3)
            result[f"{folder.name} {variant}"] = entry
            tag = variant.split()[0] + ("_blur" if "blur" in variant else "")
            sheet = [cv2.resize(c, (160, 160)) for c in crops[:48]]
            while len(sheet) % 12:
                sheet.append(np.zeros((160, 160, 3), np.uint8))
            cv2.imwrite(str(folder / f"crops_{tag}.jpg"), np.vstack([np.hstack(sheet[i:i + 12]) for i in range(0, len(sheet), 12)]))
    out = out or Path(folders[0]).parent / "twin_eval.json"
    out.write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
