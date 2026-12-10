"""How well the six photographed sleeves agree with each other, scored the way the model's sleeve is scored.

python tools/audit/sleeve_photo_agreement.py <photos_jpg folder> <profile json from shirt_profile.py>
"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sim" / "shirt_render"))
import shirt_outline as so

photo_dir = Path(sys.argv[1])
sleeves, names = [], []
for view in ("front", "paper", "back"):
    cfg = so.PHOTOS[view]
    im, valid = so.rectify(photo_dir, cfg, so.PPT)
    mask = so.shirt_mask(im, valid)
    neck_y = cfg["neck"][1] * so.PPT / 500
    x_l, x_r, hem = so.body_bounds(mask, neck_y)
    strips = so.sleeve_strips(np.repeat(mask[..., None], 3, 2).astype(np.float32), mask, (x_l, x_r, hem))
    for side in ("viewer_left", "viewer_right"):
        px, py = strips[side + "_map"]
        width = np.hypot(px[:, -1] - px[:, 0], py[:, -1] - py[:, 0]) / 0.95 / so.PX_PER_M * 100
        length = strips[side + "_len_cm"]
        cm = np.arange(0, int(length) + 1)
        sleeves.append(np.interp(cm, np.linspace(0, length, len(width)), width)); names.append(f"{view} {side}")
n = max(len(s) for s in sleeves)
pad = np.array([np.r_[s, [np.nan] * (n - len(s))] for s in sleeves])
med = np.nanmedian(pad, 0)
print("each photographed sleeve against the median of the other five (same overlap score as the model's sleeve):")
vals = []
for i, s in enumerate(sleeves):
    others = np.nanmedian(np.delete(pad, i, 0), 0)
    others = others[np.isfinite(others)]
    v = so.iou(so.draw_strip(others), so.draw_strip(s))[0]; vals.append(v)
    print(f"   {names[i]:20s} {v:.3f}   length {len(s) - 1} cm, width at 5/25/45 cm {s[5]:.1f} / {s[min(25, len(s) - 1)]:.1f} / {s[min(45, len(s) - 1)]:.1f}")
print(f"   mean {np.mean(vals):.3f}, best {max(vals):.3f}, worst {min(vals):.3f}")
prof = json.load(open(sys.argv[2]))["now"]
model = np.nanmean([np.r_[so.model_sleeve(prof["sleeves"][s]), [np.nan] * 200][:200] for s in "LR"], 0)
model = model[np.isfinite(model)]
print(f"the model's sleeve against the median of all six: {so.iou(so.draw_strip(med[np.isfinite(med)]), so.draw_strip(model))[0]:.3f}")
vals = [so.iou(so.draw_strip(s), so.draw_strip(model))[0] for s in sleeves]
print("the model's sleeve against each photographed sleeve: " + ", ".join(f"{v:.3f}" for v in vals))
