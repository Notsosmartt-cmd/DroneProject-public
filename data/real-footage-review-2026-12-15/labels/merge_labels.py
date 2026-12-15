"""Join the two labelling passes of the real footage, measure how far they agree, and list what a third look must settle.
Reads sources/downloads/real_2026-12-12/work/sheets.json and work/out/*.json. Writes work/merged.json, and with --sheets
the contact sheets of the crops the passes disagree on (work/sheets/D_*.jpg, 24 larger tiles each, time order).
Run from the repository root:  tools/flight_evidence/.venv/Scripts/python.exe data/real-footage-review-2026-12-15/labels/merge_labels.py [--sheets]
A code is two letters and an optional h: what shows (T print in view, N visibly not the shirt, C cannot tell), who
(W the wearer, O someone else, U unsure), h torso partly hidden by an object. X: no person in the crop.
"""
import json, glob, sys, csv, collections, numpy as np
from pathlib import Path
W = Path('sources/downloads/real_2026-12-12/work'); R = Path('sources/downloads/real_review_2642')
S = json.load(open(W / 'sheets.json')); SH = S['sheets']
raw = {}
for f in glob.glob(str(W / 'out' / '*.json')):
    try: raw.update(json.load(open(f)))
    except Exception as e: print('unreadable', f, e)
def parse(c):
    c = str(c).strip()
    if c.upper().startswith('X') or len(c) < 2: return ('X', 'O', False)
    ev, who = c[0].upper(), c[1].upper()
    return (ev if ev in 'TNC' else '?', who if who in 'WOU' else '?', 'h' in c[2:].lower())
P = {'A': {}, 'B': {}, 'C': {}, 'F': {}}; bad = []
for key, ids in SH.items():
    if key not in raw: bad.append((key, 'missing')); continue
    if len(raw[key]) != len(ids): bad.append((key, f'{len(raw[key])} codes for {len(ids)} tiles')); continue
    for i, c in zip(ids, raw[key]): P[key[0]][i] = c if key[0] == 'F' else parse(c)
print('sheets with codes:', {k: len({s for s in SH if s[0] == k and s in raw}) for k in 'ABCF'}, 'of', dict(collections.Counter(k[0] for k in SH)))
print('problems:', bad or 'none')
both = [i for i in S['looked_at'] if i in P['A'] and i in P['B']]
def kappa(a, b):
    lab = sorted(set(a) | set(b)); n = len(a); po = np.mean([x == y for x, y in zip(a, b)]); pe = sum((a.count(l) / n) * (b.count(l) / n) for l in lab); return po, (po - pe) / (1 - pe) if pe < 1 else 1.0
if both:
    for name, k in (('what shows', 0), ('who', 1)):
        a = [P['A'][i][k] for i in both]; b = [P['B'][i][k] for i in both]; po, ka = kappa(a, b)
        print(f'{name}: the two passes agree on {po * 100:.1f}% of {len(both)} crops (kappa {ka:.2f});  pass A {dict(collections.Counter(a))}  pass B {dict(collections.Counter(b))}')
        t = collections.Counter((x, y) for x, y in zip(a, b) if x != y); print('   disagreements:', dict(t.most_common(8)))
    for grp, test in (('12 Dec outdoor', lambda i: i[:8] in ('IMG_2642', 'IMG_2643', 'IMG_2645')), ('12 Dec mall', lambda i: i[:8] in ('IMG_2646', 'IMG_2647', 'IMG_2648')), ('3 Dec', lambda i: i.startswith('D3_'))):
        g = [i for i in both if test(i)]
        if g: print(f'   {grp}: {len(g)} crops, same code for what shows {np.mean([P["A"][i][0] == P["B"][i][0] for i in g]) * 100:.0f}%, for who {np.mean([P["A"][i][1] == P["B"][i][1] for i in g]) * 100:.0f}%')
    hid = [(P['A'][i][2], P['B'][i][2]) for i in both]; print('hidden by an object: pass A', sum(a for a, _ in hid), 'pass B', sum(b for _, b in hid), 'both', sum(a and b for a, b in hid))
dis = [i for i in both if P['A'][i][:2] != P['B'][i][:2]]
print('to settle by a third look:', len(dis))
old = {x['id']: x['label'] for x in csv.DictReader(open(R / 'reviewed.csv'))}; M = {'T': 'target', 'N': 'not_target', 'C': 'cant_tell', 'X': 'none'}
for p in 'AB':
    g = [i for i in old if i in P[p]]
    if g: print(f'the 202 labels of 2026-12-12 against pass {p}: same {np.mean([M.get(P[p][i][0]) == old[i] for i in g]) * 100:.0f}% of {len(g)};', dict(collections.Counter((old[i], M.get(P[p][i][0])) for i in g if M.get(P[p][i][0]) != old[i])))
if P['C']:
    c = collections.Counter(v[:2] for v in P['C'].values()); blue = [i for i, v in P['C'].items() if v[1] != 'O' or v[0] == 'T']
    print('check of the colour rule:', len(P['C']), 'crops looked at:', {a + b: n for (a, b), n in c.items()}, '| wearer or possible wearer among them:', blue)
if P['F']:
    print('frames where the detector found nobody:', dict(collections.Counter(P['F'].values())), '| wearer visible:', sorted(i for i, v in P['F'].items() if str(v).upper().startswith('W')))
json.dump({'A': P['A'], 'B': P['B'], 'C': P['C'], 'F': P['F'], 'disagree': dis}, open(W / 'merged.json', 'w'))
if '--sheets' in sys.argv and dis:
    import cv2, os
    D3 = Path('sources/downloads/target_shirt_2026-12-03/labels/crops/target'); T = 200; n = 0; key = {}
    dis.sort()
    for k in range(0, len(dis), 24):
        part = dis[k:k + 24]; n += 1; im = np.full((4 * (T + 16), 6 * T, 3), 40, np.uint8)
        for j, i in enumerate(part):
            f = D3 / (i[3:] + '.jpg') if i.startswith('D3_') else R / 'crops' / (i + '.jpg'); c = cv2.resize(cv2.imread(str(f)), (T, T), interpolation=cv2.INTER_AREA)
            x, y = (j % 6) * T, (j // 6) * (T + 16); im[y + 16:y + 16 + T, x:x + T] = c; cv2.putText(im, str(j + 1), (x + 4, y + 13), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.imwrite(str(W / 'sheets' / f'D_{n:03d}.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 92]); key[f'D_{n:03d}'] = part
    json.dump(key, open(W / 'settle.json', 'w')); print('sheets to settle:', n)
