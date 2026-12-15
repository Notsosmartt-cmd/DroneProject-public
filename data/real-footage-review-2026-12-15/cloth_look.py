"""The look of the blue cloth in the real reviewed crops against the rendered training crops (read-only, 2026-12-15).
For every crop: the pixels that are blue cloth (hue 95-130 of 180, saturation over 70, value over 35), their median
hue, saturation and brightness, the spread of brightness inside the cloth (folds and shade), and the sharpness of the
crop at the classifier's size (variance of the Laplacian at 192 px on the long side). Real crops are reference only and
are never copied into a pool. Run from the repository root:
    tools/flight_evidence/.venv/Scripts/python.exe data/real-footage-review-2026-12-15/cloth_look.py
"""
import cv2, glob, numpy as np, random, csv
random.seed(1)
SETS = {
 'real, reviewed target (69)': glob.glob('sources/downloads/real_review_2642/reviewed/target/*.jpg'),
 'render v3.2 a, train target': glob.glob('sim/shirt_render/synthetic_data/v3.2_2026-12-08_camera_grid/batches/a/crops/train/target/*'),
 'render v3.5 pilot1, train target': glob.glob('sim/shirt_render/synthetic_data/v3.5_2026-12-09_near_follow_bundle/batches/pilot1/crops/train/target/*'),
}
def look(p):
    im = cv2.imread(p)
    if im is None: return None
    h, w = im.shape[:2]; s = 192 / max(h, w); im2 = cv2.resize(im, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(im2, cv2.COLOR_BGR2HSV); H, S, V = [hsv[..., i].astype(float) for i in range(3)]
    m = (H >= 95) & (H <= 130) & (S > 70) & (V > 35)
    if m.sum() < 150: return None
    g = cv2.cvtColor(im2, cv2.COLOR_BGR2GRAY)
    return (np.median(H[m]) * 2, np.median(S[m]) / 2.55, np.median(V[m]) / 2.55, np.percentile(V[m], 90) / 2.55 - np.percentile(V[m], 10) / 2.55, cv2.Laplacian(g, cv2.CV_64F).var(), m.mean() * 100, max(h, w))
rows = []
print('set                                  crops   hue deg   saturation %   brightness %   spread in cloth %   sharpness   long side px')
for name, files in SETS.items():
    files = sorted(files); files = random.sample(files, 400) if len(files) > 400 else files
    L = np.array([x for x in map(look, files) if x is not None])
    q = lambda i: '%5.0f (%3.0f-%3.0f)' % (np.median(L[:, i]), *np.percentile(L[:, i], [25, 75]))
    print(f'{name:36s} {len(L):4d}  {q(0)}  {q(1)}  {q(2)}  {q(3)}  {q(4)}  {q(6)}')
    rows += [(name, *r) for r in L]
with open('data/real-footage-review-2026-12-15/cloth_look.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow('set hue_deg saturation_pct brightness_pct spread_pct sharpness cloth_share_pct long_side_px'.split()); w.writerows(rows)
