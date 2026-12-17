"""Which properties of a real crop of the wearer go with a miss? (finding 227)   python -I tools/audit/real_miss_factors.py
The real crops of 2026-12-12 labelled target (read, not copied), the saved answers of the averaged models, found = over the
cut-off that lets through 2% of the real others. For each property: found by thirds, and where the rendered wearer crops sit."""
import csv, glob, os, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv

S = cv.REPO / "sim/shirt_render/runs/audit/scoreboard"
f = "sources/downloads/real_2026-12-12/crops"
paths, kind, _ = cv.crops(f)
rows = [r for r in csv.DictReader(open(cv.REPO / f / "index.csv", encoding="utf-8")) if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell")]
W, O = kind == 1, kind == 0


def look(p):
    im = cv2.imread(str(p)); h, w = im.shape[:2]; s = 192 / max(h, w)
    im2 = cv2.resize(im, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(im2, cv2.COLOR_BGR2HSV); H, Sa, V = [hsv[..., i].astype(float) for i in range(3)]
    m = (H >= 95) & (H <= 130) & (Sa > 70) & (V > 35); g = cv2.cvtColor(im2, cv2.COLOR_BGR2GRAY)
    c = (np.median(H[m]) * 2, np.median(Sa[m]) / 2.55, np.median(V[m]) / 2.55, np.percentile(V[m], 90) / 2.55 - np.percentile(V[m], 10) / 2.55) if m.sum() >= 150 else (np.nan,) * 4
    return (*c, 100 * m.mean(), g.std() / 2.55, g.mean() / 2.55, np.log10(1 + cv2.Laplacian(g, cv2.CV_64F).var()), max(h, w), w / h)


NAMES = ["cloth hue, degrees", "cloth saturation, %", "cloth brightness, %", "light to dark in the cloth, %", "blue cloth in the crop, %", "contrast of the crop, %", "brightness of the crop, %", "sharpness (log)", "size, px", "width over height"]
iw = np.where(W)[0]
X = np.array([look(paths[i]) for i in iw])
extra = {"somebody over 20% of the box": np.array([float(rows[i]["overlap"] or 0) > 0.2 for i in iw]), "hidden by an object": np.array([rows[i]["hidden_by_object"] == "1" for i in iw]),
         "cut by the picture's edge": np.array([rows[i]["edge"] == "1" for i in iw])}
R = cv.REPO / "sim/shirt_render/synthetic_data"
rend = {}
for n, p in (("3.2", R / "v3.2_2026-12-08_camera_grid/batches/a/crops/train/target"), ("3.6", R / "v3.6.2_2026-12-16_one_job_a_still/batches/first/crops/train/target")):
    fs = sorted(glob.glob(str(p / "*.jpg"))); rng = np.random.default_rng(1); fs = [fs[i] for i in rng.choice(len(fs), min(400, len(fs)), replace=False)]
    rend[n] = np.array([look(x) for x in fs])
MODELS = [sys.argv[sys.argv.index("--model") + 1]] if "--model" in sys.argv else ["cls_p_base_soup4", "cls_p_all_soup4"]
for model in MODELS:
    P = np.mean([np.load(S / f"{model}_192/answers_seed{i}.npz")["real 12-12"] for i in range(1, 6)], 0)
    cut = np.sort(P[O])[::-1][int(0.02 * O.sum())]; hit = P[iw] > cut
    print(f"\n== {model}: finds {100 * hit.mean():.0f}% of {len(iw)} real crops of the wearer (2% of the real others let through)")
    print("%-32s  lowest third        middle third       highest third      | real middle half      rendered 3.2          rendered 3.6" % "property")
    for j, nm in enumerate(NAMES):
        x = X[:, j]; ok = ~np.isnan(x); q = np.percentile(x[ok], [33.3, 66.7]); q3 = lambda a: "%5.1f (%5.1f-%5.1f)" % (np.nanmedian(a), *np.nanpercentile(a, [25, 75]))
        parts = [(x <= q[0]) & ok, (x > q[0]) & (x <= q[1]) & ok, (x > q[1]) & ok]
        print("%-32s  " % nm + "   ".join(("      -         " if not m.any() else "%3.0f%% (to %5.1f)" % (100 * hit[m].mean(), x[m].max()) if i < 2 else "%3.0f%% (over %5.1f)" % (100 * hit[m].mean(), q[1])) for i, m in enumerate(parts)) + "  | " + q3(x) + "  " + q3(rend["3.2"][:, j]) + "  " + q3(rend["3.6"][:, j]))
    nob = np.isnan(X[:, 0]); print("%-32s  no blue cloth found in the crop: %d crops, found %3.0f%%" % ("", nob.sum(), 100 * hit[nob].mean() if nob.any() else 0))
    for nm, m in extra.items():
        print("%-32s  yes %3.0f%% of %3d   no %3.0f%%" % (nm, 100 * hit[m].mean(), m.sum(), 100 * hit[~m].mean()))
    # all together: which stand when the others are held level (logistic fit on standardised values)
    Z = np.column_stack([np.nan_to_num((X[:, j] - np.nanmean(X[:, j])) / np.nanstd(X[:, j])) for j in range(len(NAMES))] + [m.astype(float) for m in extra.values()])
    Z = np.column_stack([np.ones(len(Z)), Z]); b = np.zeros(Z.shape[1])
    for _ in range(40):
        p = 1 / (1 + np.exp(-Z @ b)); Hm = Z.T @ (Z * (p * (1 - p))[:, None]) + 1e-3 * np.eye(Z.shape[1]); b += np.linalg.solve(Hm, Z.T @ (hit - p))
    se = np.sqrt(np.diag(np.linalg.inv(Hm)))
    print("   together (change in the odds of being found for one spread of the property, with its range):")
    for nm, c, s in sorted(zip(NAMES + list(extra), b[1:], se[1:]), key=lambda t: -abs(t[1] / t[2])):
        print("     %-32s x%.2f (%.2f to %.2f)%s" % (nm, np.exp(c), np.exp(c - 2 * s), np.exp(c + 2 * s), "" if abs(c) > 2 * s else "   not clear of none"))
