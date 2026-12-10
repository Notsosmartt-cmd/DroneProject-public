"""Where the sleeve lettering sits and how big it is: on the real shirt (flat-lay photos) and on the 3D model.

    python shirt_lettering.py PROFILE.json OUTLINE_SCORES.json [--texdir out/real] [--out result.json]

PROFILE.json comes from `shirt_profile.py` (the model laid flat: half the sleeve's girth every centimetre from the shoulder
joint, and the wrist's distance from it); OUTLINE_SCORES.json from `shirt_outline.py` (the real sleeve's flat width every
5 cm from the seam). The sleeve textures (`make_textures_real.py`) run from the shoulder (top row) to the cuff; their
rows from SEAM_T down are the photographed sleeve, seam to cuff, evenly spaced along it, and their columns go once round
the arm. So a texture row is a known distance from the seam on the real shirt, and a column span is a share of the girth.

On the model, `people.py` puts texture row t at the share t of the way from the shoulder joint to the wrist (the cuff row
at the wrist, the sleeve past the wrist painted with the cuff row) and the columns once round the sleeve. The outline loop
(`shirt_outline.py`) lines the real seam up with the shoulder joint and the real cuff with the sleeve's end. This script
gives the lettering's start, end, length and height for:
  real     from the photos
  model    with the mapping in people.py now
  aligned  with rows spread from the shoulder joint (seam) to the sleeve's end (cuff), as the outline loop lines them up
Lengths are along the sleeve; height is the lettering band's extent round the arm (it wraps over the outer fold).
"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

SEAM_T = 0.15                       # must match make_textures_real.py
REF_LEN_CM = {"L": 51.2, "R": 52.4}  # seam to cuff on the reference face each fused sleeve face was lined up on (report.json)


def print_rows_cols(path):
    """Rows (as t, 0 shoulder to 1 cuff) and columns (as a share of the girth) of the sleeve lettering."""
    bgr = cv2.imread(str(path))
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    m = (hsv[..., 1] < 110) & (hsv[..., 2] > 95)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    h, w = m.shape
    rows = np.nonzero(m.sum(1) > 0.01 * w)[0]
    # keep the main run of lettering rows (ignore stray specks)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m.astype(np.uint8), np.ones((25, 25), np.uint8)))
    main = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    m &= lab == main
    ys, xs = np.nonzero(m)
    t0, t1 = np.percentile(ys, [1, 99]) / (h - 1)
    # the band wraps across the image's left/right edge for one arm: unwrap round the arm before taking the span
    u = (xs + 0.5) / w
    if (u.max() - u.min()) > 0.5 and np.mean((u < 0.1) | (u > 0.9)) > 0.05:
        u = np.where(u < 0.5, u + 1, u)
    u0, u1 = np.percentile(u, [2, 98])
    rows_t = (ys / (h - 1))
    return {"t": [float(t0), float(t1)], "u": [float(u0), float(u1)], "rows_t": rows_t, "rows_u": u,
            "share_of_texture": float(m.mean())}


def width_at(cm, step_widths, step=5.0):
    xs = np.arange(len(step_widths)) * step
    return float(np.interp(cm, xs, step_widths))


def measure(arm, tex, profile, real_widths, real_len):
    t0, t1 = tex["t"]
    span = tex["u"][1] - tex["u"][0]
    # real: texture rows from SEAM_T are the photographed sleeve, seam to cuff
    seam_cm = lambda t: (t - SEAM_T) / (1 - SEAM_T) * real_len
    r0, r1 = seam_cm(t0), seam_cm(t1)
    mid = np.linspace(r0, r1, 20)
    real_h = span * 2 * np.mean([width_at(c, real_widths) for c in mid])
    real = {"start_from_seam_cm": r0, "end_from_seam_cm": r1, "length_cm": r1 - r0, "end_to_cuff_cm": real_len - r1,
            "height_cm": real_h, "sleeve_cm": real_len}
    rows = np.array(profile["sleeves"][arm])
    on = np.nonzero(rows[:, 1] > 1)[0]
    sleeve_end = float(rows[on[-1], 0])
    wrist = profile[f"wrist_from_shoulder_cm_{arm}"]
    model_w = lambda cm: float(np.interp(cm, rows[:, 0], rows[:, 1]))
    out = {"real": real}
    for name, to_cm, seam_at, cuff_at in (("model", lambda t: t * wrist, SEAM_T * wrist, sleeve_end),
                                          ("aligned", lambda t: (t - SEAM_T) / (1 - SEAM_T) * sleeve_end, 0.0, sleeve_end)):
        a, b = to_cm(t0), to_cm(t1)
        h = span * 2 * np.mean([model_w(c) for c in np.linspace(a, b, 20)])
        out[name] = {"start_from_seam_cm": a - seam_at, "end_from_seam_cm": b - seam_at, "length_cm": b - a,
                     "end_to_cuff_cm": cuff_at - b, "height_cm": h, "sleeve_cm": cuff_at - seam_at}
    for name in ("model", "aligned"):
        out[name]["ratio_to_real"] = {k: round(out[name][k] / real[k], 3) for k in ("length_cm", "height_cm", "start_from_seam_cm", "end_from_seam_cm")}
    for d in out.values():
        for k, v in list(d.items()):
            if isinstance(v, float):
                d[k] = round(v, 1)
    out["texture"] = {"t": [round(t0, 3), round(t1, 3)], "girth_share": round(span, 3)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("profile")
    ap.add_argument("outline_scores")
    ap.add_argument("--texdir", default=str(Path(__file__).resolve().parent / "out" / "real"))
    ap.add_argument("--cut", default=None, help="name in the profile file (default: the first)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    profiles = json.loads(Path(args.profile).read_text())
    profile = profiles[args.cut or next(iter(profiles))]
    real = json.loads(Path(args.outline_scores).read_text())["real"]
    res = {}
    for arm in "LR":
        tex = print_rows_cols(Path(args.texdir) / f"sleeve_{arm}.png")
        res[arm] = measure(arm, tex, profile, real["sleeve_flat_width_cm"], REF_LEN_CM[arm])
    for arm in "LR":
        print(f"== sleeve {arm}: texture rows t {res[arm]['texture']['t']}, {res[arm]['texture']['girth_share']} of the girth")
        print(f"   {'':8s} {'start':>6s} {'end':>6s} {'length':>7s} {'to cuff':>8s} {'height':>7s} {'sleeve':>7s}   ratio to real (length, height, start, end)")
        for name in ("real", "model", "aligned"):
            d = res[arm][name]
            ratio = d.get("ratio_to_real")
            rtxt = "" if not ratio else "   " + ", ".join(f"{ratio[k]:.2f}" for k in ("length_cm", "height_cm", "start_from_seam_cm", "end_from_seam_cm"))
            print(f"   {name:8s} {d['start_from_seam_cm']:6.1f} {d['end_from_seam_cm']:6.1f} {d['length_cm']:7.1f} {d['end_to_cuff_cm']:8.1f} {d['height_cm']:7.1f} {d['sleeve_cm']:7.1f}{rtxt}")
    if args.out:
        Path(args.out).write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
