"""How often a detector finds the target on video test set 1, fed the way the AI Camera feeds it (test only).

The camera runs its model on the whole 4:3 sensor squeezed into the model's square input (no padding, the default of
both Raspberry Pi tools). The test clips are 16:9, so every mode here first cuts the centre 4:3 (1152 x 864 of
1536 x 864) and counts only frames where the target's visible box lies inside that cut. Modes:

  lb<size>   the .pt model, the 4:3 frame letterboxed to <size> (what the Pi's own detector does; float stands in for
             the Pi's INT8, which matched it on the person test set)
  sq<size>   the .pt model, the 4:3 frame squeezed to <size> x <size> (the camera's geometry, float)
  imx        the exported 8-bit camera model (<stem>_imx_model/, run on the PC's CPU with Sony's quantizers), squeezed
             (the camera's geometry and arithmetic)

A frame counts as found when any person box (score >= 0.1) matches the target's visible box (video_eval's match rule,
IoU 0.3). Detection only: no tracker, so the numbers are not the same as video_eval's track-based recall.

  ~/venvs/imx/bin/python tools/imx500/score_imx_video.py OUT.json --pt W.pt --imx DIR [--modes lb320,sq640,imx]
                                                          [--stride 1] [--clips a,b]
"""
import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SR = ROOT / "sim" / "shirt_render"
VSET = SR / "synthetic_data" / "videotest_v1_2026-12-05_first_set"
sys.path.insert(0, str(SR))
from video_eval import MIN_PX, match  # noqa: E402  (the same visibility and matching rules)

BANDS = [(0, 6), (6, 8), (8, 10), (10, 12), (12, 15), (15, 30)]


def band(d):
    return next((f"{a}-{b} m" for a, b in BANDS if a <= d < b), "30+ m")


def letterbox(img, s):
    h, w = img.shape[:2]
    r = min(s / h, s / w)
    nh, nw = round(h * r), round(w * r)
    out = np.full((s, s, 3), 114, np.uint8)
    top, left = (s - nh) // 2, (s - nw) // 2
    out[top:top + nh, left:left + nw] = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR)
    return out, r, left, top


def turn_view(img, people, rot):
    """The picture and every person's visible box turned by 90 degrees (cw: the top edge goes to the right)."""
    h, w = img.shape[:2]
    out = []
    for p in people:
        x1, y1, x2, y2 = p["box_visible"]
        box = [h - y2, x1, h - y1, x2] if rot == "cw" else [y1, w - x2, y2, w - x1]
        out.append(dict(p, box_visible=box))
    code = cv2.ROTATE_90_CLOCKWISE if rot == "cw" else cv2.ROTATE_90_COUNTERCLOCKWISE
    return cv2.rotate(img, code), out


def detect(model, img, size, squeeze):
    """Person boxes in img's pixels."""
    h, w = img.shape[:2]
    if squeeze:
        inp = cv2.resize(img, (size, size), interpolation=cv2.INTER_LINEAR)
        sx, sy, ox, oy = w / size, h / size, 0, 0
    else:
        inp, r, ox, oy = letterbox(img, size)
        sx = sy = 1 / r
    res = model.predict(inp, imgsz=size, conf=0.1, verbose=False)[0]
    names = res.names
    boxes = []
    for b, c in zip(res.boxes.xyxy.cpu().numpy(), res.boxes.cls.cpu().numpy()):
        if len(names) > 1 and names[int(c)] != "person":
            continue
        boxes.append([(b[0] - ox) * sx, (b[1] - oy) * sy, (b[2] - ox) * sx, (b[3] - oy) * sy])
    return boxes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--pt")
    ap.add_argument("--imx")
    ap.add_argument("--modes", default="lb320,sq640,imx")
    ap.add_argument("--stride", type=int, default=1)
    ap.add_argument("--clips")
    ap.add_argument("--vset", default=str(VSET),
                    help="video test set folder (default set 1; set 2, videotest_v2_2026-12-10_goal_follow, is the "
                         "close follow at 2.5 m; its frames are already 4:3)")
    ap.add_argument("--rot", choices=["none", "cw", "ccw"], default="none",
                    help="turn the camera's 4:3 view by 90 degrees before the detector sees it, and the truth boxes "
                         "with it. cw = a camera rolled 90 degrees to the left (the world's up is at the picture's "
                         "right, the owner's mount of 2026-12-11); default none leaves every earlier result as it was")
    o = ap.parse_args()
    from ultralytics import YOLO

    modes = o.modes.split(",")
    pt = YOLO(o.pt) if any(m.startswith(("lb", "sq")) for m in modes) else None
    imx = YOLO(o.imx, task="detect") if "imx" in modes else None
    imx_size = 640
    if imx is not None:
        meta = Path(o.imx) / "metadata.yaml"
        if meta.exists():
            import yaml
            s = yaml.safe_load(meta.read_text()).get("imgsz", [640])
            imx_size = int(s[0] if isinstance(s, list) else s)
    seen = {m: defaultdict(int) for m in modes}
    hit = {m: defaultdict(int) for m in modes}
    secs = defaultdict(float)
    clips = sorted(p for p in (Path(o.vset) / "clips").iterdir() if (p / "truth.json").exists())
    if o.clips:
        clips = [c for c in clips if c.name in o.clips.split(",")]
    for clip in clips:
        truth = json.loads((clip / "truth.json").read_text())
        plan = truth["plan"]
        tid = next((pid for pid, p in plan["people"].items() if p["role"] == "target"), None)
        fog = plan.get("weather", {}).get("kind") == "fog"
        for fi in range(0, len(truth["frames"]), o.stride):
            rec = truth["frames"][fi]
            tgt = next((p for p in rec["people"] if p["id"] == tid), None)
            if not tgt or tgt.get("pixels", 0) < MIN_PX or "box_visible" not in tgt:
                continue
            img = cv2.imread(str(clip / "frames" / f"frame_{fi:05d}.png"))
            h, w = img.shape[:2]
            cw = round(h * 4 / 3)
            x0 = (w - cw) // 2
            bx = tgt["box_visible"]
            if bx[0] < x0 or bx[2] > x0 + cw:
                continue  # the target is outside the camera's 4:3 view
            cut = img[:, x0:x0 + cw]
            people = [dict(p, box_visible=[p["box_visible"][0] - x0, p["box_visible"][1], p["box_visible"][2] - x0,
                                           p["box_visible"][3]]) for p in rec["people"] if "box_visible" in p]
            keys = [band(tgt["distance_m"])] + (["fog"] if fog else [])
            if o.rot != "none":
                cut, people = turn_view(cut, people, o.rot)
            for m in modes:
                t0 = time.perf_counter()
                if m == "imx":
                    boxes = detect(imx, cut, imx_size, True)
                else:
                    boxes = detect(pt, cut, int(m[2:]), m.startswith("sq"))
                secs[m] += time.perf_counter() - t0
                found = tid in match(boxes, people).values()
                for k in keys:
                    seen[m][k] += 1
                    hit[m][k] += found
        print(clip.name, {m: sum(hit[m][k] for k in hit[m] if k != "fog") for m in modes}, flush=True)
    order = [f"{a}-{b} m" for a, b in BANDS] + ["30+ m", "fog"]
    result = {"pt": o.pt, "imx": o.imx, "stride": o.stride, "imx_size": imx_size, "modes": {}}
    for m in modes:
        rows = {k: {"seen": seen[m][k], "found": hit[m][k], "recall": round(hit[m][k] / seen[m][k], 3)}
                for k in order if seen[m][k]}
        result["modes"][m] = {"bands": rows, "seconds_per_frame": round(secs[m] / max(1, sum(
            seen[m][k] for k in seen[m] if k != "fog")), 4)}
        print(f"{m:6s} " + "  ".join(f"{k}: {v['recall'] * 100:.0f}% of {v['seen']}" for k, v in rows.items()))
    Path(o.out).parent.mkdir(parents=True, exist_ok=True)
    Path(o.out).write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
