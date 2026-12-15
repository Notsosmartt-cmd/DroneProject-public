"""Contact sheets for labelling the real footage by eye (2026-12-15). Nothing here shows a model's answer.

Which crops are looked at:
  - every person found in the three outdoor clips of 2026-12-12 (IMG_2642, 2643, 2645);
  - in the three mall clips (IMG_2646-2648): those with blue on the upper body (over 4% of the pixels from 12 to 62% down
    and the middle half across), those the shirt model did not call a plain "not target" (used only to choose what is
    looked at, never as a label), and the 202 labelled before;
  - the 256 crops of 2026-12-03 (labelled by who it is; they need the three-way label).
The other mall crops are marked "not target" by that colour rule, and 288 of them drawn at random are looked at as a check.
Two passes: A in time order, B shuffled inside each clip, with different sheet boundaries.
Also: every sampled frame in which the detector found nobody, 20 to a sheet.
Writes under sources/downloads/real_2026-12-12/work/ (kept on this machine): sheets/*.jpg and sheets.json.
Run from the repository root:  tools/flight_evidence/.venv/Scripts/python.exe data/real-footage-review-2026-12-15/labels/make_sheets.py
"""
import cv2, csv, json, random, numpy as np, glob, os
from pathlib import Path
R = Path('sources/downloads/real_review_2642'); D3 = Path('sources/downloads/target_shirt_2026-12-03'); W = Path('sources/downloads/real_2026-12-12/work')
B = list(csv.DictReader(open(R / 'boxes.csv'))); RV = {x['id'] for x in csv.DictReader(open(R / 'reviewed.csv'))}
OUTDOOR = ('IMG_2642', 'IMG_2643', 'IMG_2645')
def blue(im):
    s = im.shape[0]; t = im[int(.12 * s):int(.62 * s), int(.25 * s):int(.75 * s)]
    hsv = cv2.cvtColor(t, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(float); H, S, V = hsv[:, 0] * 2, hsv[:, 1] / 2.55, hsv[:, 2] / 2.55
    return float(((H >= 185) & (H <= 265) & (S > 22) & (V > 12)).mean())
look, auto, why = [], [], {}
for x in B:
    i = x['id']; f = str(R / 'crops' / (i + '.jpg'))
    if x['video'] in OUTDOOR: look.append((i, f)); why[i] = 'outdoor clip'; continue
    b = blue(cv2.imread(f)); flag = float(x['target']) > 0.15 or float(x['cant_tell']) > 0.5
    if b > 0.04 or flag or i in RV: look.append((i, f)); why[i] = 'blue %.2f' % b if b > 0.04 else ('labelled before' if i in RV else 'model unsure')
    else: auto.append((i, f)); why[i] = 'no blue (%.2f)' % b
d3 = [('D3_' + os.path.basename(f)[:-4], f) for f in sorted(glob.glob(str(D3 / 'labels/crops/target/*.jpg')))]
random.seed(20261215); check = random.sample(auto, 288)
TILE, COLS, ROWS = 150, 8, 6
def sheet(items, path):
    im = np.full((ROWS * (TILE + 16), COLS * TILE, 3), 40, np.uint8)
    for k, (i, f) in enumerate(items):
        c = cv2.resize(cv2.imread(f), (TILE, TILE), interpolation=cv2.INTER_AREA); x, y = (k % COLS) * TILE, (k // COLS) * (TILE + 16)
        im[y + 16:y + 16 + TILE, x:x + TILE] = c; cv2.putText(im, str(k + 1), (x + 4, y + 13), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(str(path), im, [cv2.IMWRITE_JPEG_QUALITY, 90])
S = {}
def make(name, items, first_short=0):
    n = 0; k = 0
    while k < len(items):
        size = first_short if (n == 0 and first_short) else COLS * ROWS; part = items[k:k + size]; k += size; n += 1
        key = f'{name}_{n:03d}'; sheet(part, W / 'sheets' / (key + '.jpg')); S[key] = [i for i, _ in part]
a = look + d3
make('A', a)
rb = random.Random(7); b = []
for clip in ('IMG_2642', 'IMG_2643', 'IMG_2645', 'IMG_2646', 'IMG_2647', 'IMG_2648', 'D3_'):
    part = [t for t in a if t[0].startswith(clip)]; rb.shuffle(part); b += part
make('B', b, first_short=24)
make('C', check)
# frames with nobody found: 20 to a sheet, each 300 px high; IMG_2642's saved frames from 0004 on lie on their side
FR = [x for x in csv.DictReader(open(R / 'frames.csv')) if int(x['boxes']) == 0]
def frame(x):
    im = cv2.imread(str(R / 'frames' / x['video'] / (x['second'] + '.jpg')))
    if im is None:
        g = glob.glob(str(R / 'frames' / x['video'] / ('*' + x['second'] + '*'))); im = cv2.imread(g[0]) if g else None
    if im is None: return None
    if x['video'] == 'IMG_2642' and int(x['second']) >= 4: im = cv2.rotate(im, cv2.ROTATE_90_COUNTERCLOCKWISE)
    h, w = im.shape[:2]; s = 300 / h; return cv2.resize(im, (int(w * s), 300), interpolation=cv2.INTER_AREA)
n = 0
for k in range(0, len(FR), 20):
    part = FR[k:k + 20]; ims = [frame(x) for x in part]; n += 1; key = f'F_{n:03d}'
    wmax = max(i.shape[1] for i in ims if i is not None); im = np.full((4 * 316, 5 * wmax, 3), 40, np.uint8)
    for j, t in enumerate(ims):
        if t is None: continue
        x, y = (j % 5) * wmax, (j // 5) * 316; im[y + 16:y + 316, x:x + t.shape[1]] = t; cv2.putText(im, str(j + 1), (x + 4, y + 13), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(str(W / 'sheets' / (key + '.jpg')), im, [cv2.IMWRITE_JPEG_QUALITY, 88]); S[key] = [x['video'] + '_' + x['second'] for x in part]
json.dump({'sheets': S, 'why': why, 'auto': [i for i, _ in auto], 'looked_at': [i for i, _ in a]}, open(W / 'sheets.json', 'w'))
import collections
print('looked at', len(look), 'of', len(B), '+', len(d3), 'of 2026-12-03; marked by colour', len(auto), '; check sample', len(check), '; frames with nobody', len(FR))
print('sheets:', dict(collections.Counter(k.split('_')[0] for k in S)))
