"""Compare hiprt_test.sh's three runs: plain HIP, plain HIP again (noise floor) and HIP-RT.

    python hiprt_report.py

For each place: seconds a still (render, identification pass), then per still against the first plain run: PSNR, the
exposure each run metered, and whether the label pixel counts (visible person, print-bearing area, print) match.
"""
import json
import statistics as st
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent / "runs" / "speed" / "hiprt"


def load(mode, place):
    f = ROOT / mode / "frames" / place / "meta.json"
    return json.loads(f.read_text())["images"] if f.exists() else []


def psnr(a, b):
    a, b = (np.asarray(Image.open(p).convert("RGB"), dtype=np.float64) for p in (a, b))
    mse = ((a - b) ** 2).mean()
    return 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)


for place in ("woodland", "pine_ridge", "woodland_test", "street_test"):
    runs = {m: load(m, place) for m in ("hip", "hip2", "rt")}
    if not runs["hip"]:
        continue
    print(f"== {place}")
    for m, ims in runs.items():
        if ims:
            later = ims[1:] or ims
            print(f"   {m:4s} render {st.mean(i['seconds'] for i in later):5.1f} s, identification pass {st.mean(i['id_seconds'] for i in later):4.1f} s a still (after the first), {len(ims)} stills")
    for m in ("hip2", "rt"):
        rows = []
        for a, b in zip(runs["hip"], runs[m]):
            same_view = a["camera"] == b["camera"] and [p["body"] for p in a["people"]] == [p["body"] for p in b["people"]]
            counts = lambda im: [(p["body"], p.get("pixels"), p.get("area_px"), p.get("print_px")) for p in im["people"]]
            worst = max((abs((x[k] or 0) - (y[k] or 0)) for x, y in zip(counts(a), counts(b)) for k in (1, 2, 3)), default=0)
            rows.append((psnr(ROOT / "hip" / "frames" / place / f"{a['file']}.png", ROOT / m / "frames" / place / f"{b['file']}.png"),
                         abs(a["exposure_stops"] - b["exposure_stops"]), same_view, counts(a) == counts(b), worst))
        if rows:
            print(f"   {m:4s} against hip: PSNR {min(r[0] for r in rows):.1f}-{max(r[0] for r in rows):.1f} dB (median {st.median(r[0] for r in rows):.1f}); "
                  f"exposure differs by up to {max(r[1] for r in rows):.2f} stop; same view {all(r[2] for r in rows)}; "
                  f"label counts identical in {sum(r[3] for r in rows)} of {len(rows)} stills (largest difference {max(r[4] for r in rows)} px)")
