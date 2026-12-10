"""Label-rule calibration report for a three-label pool (version 3.2 on): readable print by person and facing.

    python -I calib_report.py BATCH_DIR [--min-print 30] [--margin 24,36]

Reads BATCH_DIR/calibration.json (prepare_v3.py --calibrate: every detected person's measures) and prints, for the target
and for the would-be look-alikes, the readable print at 128 px (print x fog transmittance x (1 - contrast loss) /
(1 + blur / 8)) by facing direction, and how a threshold and a margin would label them: target or not target above the
margin, can't tell below it, kept out of training between. It also writes a contact sheet per facing band of the crops
closest to the threshold, for checking the rule by eye.
"""
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

WOULDBE = ("blue_long_exact", "blue_long", "navy_long", "blue_short", "print_long")


def readable(r):
    return r["print_128"] * r.get("transmittance", 1.0) * (1 - r.get("contrast_loss", 0.0)) / (1 + r.get("blur_px", 0) / 8)


def view(r):
    h = abs(float(r["heading_to_camera_deg"]))
    return "front" if h < 60 else "side" if h < 120 else "back"


def main():
    args = sys.argv[1:]
    batch = Path(args[0])
    mp = float(args[args.index("--min-print") + 1]) if "--min-print" in args else 30.0
    lo, hi = (float(v) for v in (args[args.index("--margin") + 1] if "--margin" in args else "24,36").split(","))
    rows = json.loads((batch / "calibration.json").read_text())
    rows = [r for r in rows if r["area_128"] >= 300 and r["overlap"] <= 0.2]
    print(f"{len(rows)} detected people with at least 300 px of print-bearing area and others under 20% of the box")
    for who, sel in (("target", lambda r: r["target"]), ("would-be look-alikes", lambda r: (not r["target"]) and r["role"] in WOULDBE)):
        print(f"\n== {who}: readable print at 128 px by facing (median, 10th-90th percentile), and labels at {mp:.0f} and with the margin {lo:.0f}-{hi:.0f}")
        for v in ("front", "side", "back"):
            part = [r for r in rows if sel(r) and view(r) == v]
            if not part:
                continue
            x = sorted(readable(r) for r in part)
            at = Counter(("print" if readable(r) >= mp else "none") for r in part)
            band = Counter(("above" if readable(r) >= hi else "below" if readable(r) < lo else "band") for r in part)
            print(f"   {v:5s} n={len(part):3d} median {statistics.median(x):6.1f} ({x[len(x) // 10]:5.1f}-{x[9 * len(x) // 10]:5.1f})  "
                  f"at {mp:.0f}: {at['print']} readable / {at['none']} not  | margin: {band['above']} above, {band['band']} in the band, {band['below']} below")
    # contact sheets near the threshold
    for who, sel in (("target", lambda r: r["target"]), ("wouldbe", lambda r: (not r["target"]) and r["role"] in WOULDBE)):
        near = sorted((r for r in rows if sel(r)), key=lambda r: abs(readable(r) - mp))[:40]
        tiles = []
        for r in near:
            frame = cv2.imread(str(batch / "frames" / r["scene"] / f"{r['still']}.png"))
            if frame is None:
                continue
            x0, y0, x1, y1 = (int(v) for v in r["box"]) if "box" in r else (0, 0, 0, 0)
            if x1 <= x0:
                continue
            crop = cv2.resize(frame[max(0, y0):y1, max(0, x0):x1], (96, 160))
            cv2.putText(crop, f"{readable(r):.0f} {view(r)[0]}", (2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
            tiles.append(crop)
        if tiles:
            rows_n = (len(tiles) + 9) // 10
            sheet = np.full((160 * rows_n, 96 * 10, 3), 255, np.uint8)
            for k, t in enumerate(tiles):
                sheet[(k // 10) * 160:(k // 10 + 1) * 160, (k % 10) * 96:(k % 10 + 1) * 96] = t
            cv2.imwrite(str(batch / f"calib_near_threshold_{who}.jpg"), sheet)


if __name__ == "__main__":
    main()
