"""What the real footage of 2026-12-12 shows against the rendered training stills (read-only, 2026-12-15).
Real: the 4,695 person proposals of sources/downloads/real_review_2642 (boxes.csv, crops/, reviewed.csv).
Rendered: version 3.2 batch a and version 3.5 pilot1 (crops/index.csv, crops/train, det/train/labels).
No real crop is copied anywhere. Run from the repository root:
    tools/flight_evidence/.venv/Scripts/python.exe data/real-footage-review-2026-12-15/real_vs_render.py > data/real-footage-review-2026-12-15/real_vs_render.txt
"""
import cv2, csv, glob, os, random, collections, numpy as np
random.seed(1)
R = 'sources/downloads/real_review_2642'
SETS = {'v3.2 a': 'sim/shirt_render/synthetic_data/v3.2_2026-12-08_camera_grid/batches/a', 'v3.5 pilot1': 'sim/shirt_render/synthetic_data/v3.5_2026-12-09_near_follow_bundle/batches/pilot1'}
B = list(csv.DictReader(open(R + '/boxes.csv'))); FR = list(csv.DictReader(open(R + '/frames.csv'))); RV = {x['id']: x['label'] for x in csv.DictReader(open(R + '/reviewed.csv'))}
PLACE = {'IMG_2642': 'park and woods', 'IMG_2643': 'playground', 'IMG_2645': 'parking lot, dusk', 'IMG_2646': 'mall', 'IMG_2647': 'mall', 'IMG_2648': 'mall'}
q = lambda a, lo=25, hi=75: '%.0f (%.0f-%.0f)' % (np.median(a), np.percentile(a, lo), np.percentile(a, hi))
def top_colour(im):
    """The colour of what is worn on the upper body: the middle third across, 22-50% down the square crop."""
    s = im.shape[0]; t = im[int(.22 * s):int(.50 * s), int(.38 * s):int(.62 * s)]
    hsv = cv2.cvtColor(t, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(float); H, S, V = hsv[:, 0] * 2, hsv[:, 1] / 2.55, hsv[:, 2] / 2.55
    dark = V < 25; pale = (~dark) & (S < 18); blue = (~dark) & (~pale) & (H >= 190) & (H <= 260); other = ~(dark | pale | blue)
    share = np.array([dark.mean(), pale.mean(), blue.mean(), other.mean()]); return ('dark', 'grey or white', 'blue', 'another colour')[int(np.argmax(share))], blue.mean()
def sharp(im, side=160):
    g = cv2.cvtColor(cv2.resize(im, (side, side), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); c = g[side // 5:4 * side // 5, side // 3:2 * side // 3]
    return cv2.Laplacian(c, cv2.CV_64F).var(), c.std() / 2.55

print('1. HOW LARGE PEOPLE ARE   the side of the square cut round each person, in pixels')
print('   The follow distance (3.2 m from the mounted camera, 980 px focal length) gives a 1.75 m person about 535 px.')
for clip in sorted(PLACE):
    h = np.array([float(x['height']) for x in B if x['video'] == clip]); print(f'   real {clip} ({PLACE[clip]:18s}) {len(h):5d} people   height {q(h)} px')
hw = np.array([float(x['height']) for x in B if RV.get(x['id']) == 'target']); print(f'   real, the 69 labelled target                 height {q(hw)} px;  over 400 px: {(hw > 400).mean() * 100:.0f}%')
IDX = {}
for name, root in SETS.items():
    rows = list(csv.DictReader(open(root + '/crops/index.csv'))); IDX[name] = rows
    s = np.array([float(x['side_px']) for x in rows if x['side_px']]); t = np.array([float(x['side_px']) for x in rows if x['side_px'] and x['role'] == 'target'])
    print(f'   rendered {name:12s} {len(s):5d} people   side {q(s)} px;  the wearer {q(t)} px;  wearer over 400 px: {(t > 400).mean() * 100:.0f}%')

print('\n2. HOW SHARP   people cut to the same size band (side 150-320 px), shrunk to 160 px; spread of brightness in the cut = contrast')
def band(files_sides):
    out = [sharp(cv2.imread(f)) for f, s in files_sides if 150 <= s <= 320]; return np.array(out)
real = [(f'{R}/crops/{x["id"]}.jpg', max(float(x['height']), float(x['x2']) - float(x['x1']))) for x in B]; real = random.sample([r for r in real if 150 <= r[1] <= 320], 500)
a = band(real); print(f'   real phone video        {len(a):4d} people   sharpness {q(a[:, 0])}   contrast {q(a[:, 1])}%')
for name, root in SETS.items():
    fs = [(f, cv2.imread(f).shape[0]) for f in (lambda g: random.sample(g, min(1200, len(g))))(glob.glob(root + '/crops/train/*/*.jpg'))]; a = band(fs)
    bl = np.array([float(x['blur_px']) for x in IDX[name] if x['blur_px']]); nz = np.array([float(x['noise_255']) for x in IDX[name] if x['noise_255']])
    print(f'   rendered {name:12s}   {len(a):4d} people   sharpness {q(a[:, 0])}   contrast {q(a[:, 1])}%   (blur drawn {q(bl * 100)} hundredths of a px, noise {q(nz * 10)} tenths of a level)')

print('\n3. SHAPE AND EDGES   width of the person box over its height; boxes that touch the picture edge')
ar = np.array([(float(x['x2']) - float(x['x1'])) / (float(x['y2']) - float(x['y1'])) for x in B]); ed = np.array([int(x['edge']) for x in B])
print(f'   real: width/height {np.median(ar):.2f} (middle half {np.percentile(ar, 25):.2f}-{np.percentile(ar, 75):.2f}); wider than 0.6 (bent, sitting, cut or partly hidden): {(ar > .6).mean() * 100:.0f}%; touching an edge: {ed.mean() * 100:.0f}%')
for clip in sorted(PLACE):
    m = np.array([x['video'] == clip for x in B]); print(f'      {clip} ({PLACE[clip]}): wider than 0.6: {(ar[m] > .6).mean() * 100:.0f}%; touching an edge: {ed[m].mean() * 100:.0f}%')
PER = {}
for name, root in SETS.items():
    W, Hh = 1344, 1008; a2, e2, per = [], [], []
    for f in glob.glob(root + '/det/train/labels/*.txt'):
        L = [l.split() for l in open(f) if l.strip()]; per.append(len(L))
        for l in L:
            cx, cy, w, h = map(float, l[1:5]); a2.append(w * W / (h * Hh)); e2.append((cx - w / 2) * W < 3 or (cx + w / 2) * W > W - 3 or (cy - h / 2) * Hh < 3 or (cy + h / 2) * Hh > Hh - 3)
    a2, e2 = np.array(a2), np.array(e2); PER[name] = np.array(per)
    print(f'   rendered {name}: width/height {np.median(a2):.2f} ({np.percentile(a2, 25):.2f}-{np.percentile(a2, 75):.2f}); wider than 0.6: {(a2 > .6).mean() * 100:.0f}%; touching an edge: {e2.mean() * 100:.0f}%')

print('\n4. HOW MANY PEOPLE IN A PICTURE')
for clip in sorted(PLACE):
    n = np.array([int(x['boxes']) for x in FR if x['video'] == clip]); print(f'   real {clip} ({PLACE[clip]}): {q(n)} a frame, most {n.max()}; frames with nobody found {(n == 0).mean() * 100:.0f}%')
for name in SETS: print(f'   rendered {name}: {q(PER[name])} a still, most {PER[name].max()}')

print('\n5. WHAT OTHER PEOPLE WEAR ON TOP   the main colour of the upper body')
def colours(files):
    c = collections.Counter(); bl = []
    for f in files:
        im = cv2.imread(f)
        if im is None: continue
        k, b = top_colour(im); c[k] += 1; bl.append(b)
    n = sum(c.values()); return {k: round(100 * v / n) for k, v in c.items()}, np.array(bl), n
notw = [x for x in B if RV.get(x['id']) != 'target' and x['video'] in ('IMG_2646', 'IMG_2647', 'IMG_2648')]
c, bl, n = colours([f'{R}/crops/{x["id"]}.jpg' for x in random.sample(notw, 900)]); print(f'   real, people in the mall ({n} of {len(notw)}):   {c}')
c, bl, n = colours([f'{R}/crops/{i}.jpg' for i, l in RV.items() if l == 'not_target']); print(f'   real, the 80 labelled not target:        {c}')
for name, root in SETS.items():
    fs = glob.glob(root + '/crops/train/not_target/*.jpg'); c, bl, n = colours(random.sample(fs, min(900, len(fs)))); print(f'   rendered {name}, not target ({n}):   {c}')

print('\n6. WHAT IS LABELLED')
lab = collections.Counter(RV.values()); print(f'   frames sampled {len(FR)} (one a second); with at least one person found {sum(int(x["boxes"]) > 0 for x in FR)}; people found {len(B)}')
print(f'   labelled by eye: {len(RV)} ({dict(lab)}) = {100 * len(RV) / len(B):.1f}% of the people found; one reviewer, who could see the model\'s answer')
un = [x for x in B if x['id'] not in RV]; c, bl, n = colours([f'{R}/crops/{x["id"]}.jpg' for x in un])
print(f'   not labelled: {len(un)}; of them with a mainly blue top {int((bl > .5).sum())}, with some blue (over 15% of the upper body) {int((bl > .15).sum())}; the rest wear {c}')
by = collections.Counter(x['video'] for x in un if True); print('   not labelled, by clip:', dict(by))
