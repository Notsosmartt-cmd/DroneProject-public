"""Does cover hurt the shirt model on the real crops, and how often does the renders' wearer have cover? (2026-12-15)
Read-only. Real: pool real_2026-12-12 (labels.csv) and the saved answers of version 3.2 a, seed 2 (boxes.csv, top class).
Rendered: crops/index.csv and det/*/labels of version 3.2 a and version 3.5 pilot1.
"person" = the box of somebody else covers more than 20% of the wearer's box (a second box on the wearer is not counted).
Run from the repository root: tools/flight_evidence/.venv/Scripts/python.exe data/real-footage-review-2026-12-15/cover_effect.py
"""
import csv, glob, collections
R = list(csv.DictReader(open('sources/downloads/real_2026-12-12/labels.csv'))); B = {x['id']: x for x in csv.DictReader(open('sources/downloads/real_review_2642/boxes.csv'))}
byf = collections.defaultdict(list)
for r in R: byf[r['video'], r['second']].append(r)
def cov(a, b):
    i = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1])); return i / max(1e-9, (a[2] - a[0]) * (a[3] - a[1]))
bx = lambda r: [float(r[q]) for q in ('x1', 'y1', 'x2', 'y2')]
W = [r for r in R if r['who'] == 'wearer']
for r in W:
    r['person'] = max([cov(bx(r), bx(o)) for o in byf[r['video'], r['second']] if o['who'] in ('other', 'unsure')] or [0]) > .2
    r['object'] = r['hidden_by_object'] == '1'; r['pred'] = B[r['id']]['prediction']
T = [r for r in W if r['label'] == 'target']
def rate(g): n = len(g); k = sum(r['pred'] == 'target' for r in g); return f'{k}/{n}' + (f' ({100*k/n:.0f}%)' if n else '')
print('1. REAL: the wearer with the print in view; how many the model called target')
for v in sorted({r['video'] for r in T}) + ['all']:
    g = [r for r in T if v in ('all', r['video'])]
    print(f"   {v:9s} clear {rate([r for r in g if not r['person'] and not r['object']]):16s} person {rate([r for r in g if r['person']]):16s} object {rate([r for r in g if r['object']])}")
print('2. REAL: print hidden (label can\'t tell) among the wearer\'s crops: clear', *[f"{n} {sum(r['label']=='cant_tell' for r in g)}/{len(g)}" for n, g in (('', [r for r in W if not r['person'] and not r['object']]), ('| person', [r for r in W if r['person']]), ('| object', [r for r in W if r['object']]))])
print('3. REAL: somebody else called target', sum(B[r['id']]['prediction'] == 'target' for r in R if r['label'] == 'not_target'), 'of which the wearer\'s box covers over 20%:', end=' ')
fa = [(r, max([cov(bx(r), bx(o)) for o in byf[r['video'], r['second']] if o['who'] in ('wearer', 'both')] or [0]) > .2) for r in R if r['label'] == 'not_target' and r['who'] == 'other']
for f, n in ((True, 'beside the wearer'), (False, 'elsewhere')):
    g = [r for r, c in fa if c == f]; print(n, f"{sum(B[r['id']]['prediction'] == 'target' for r in g)}/{len(g)}", end='; ')
print('\n4. RENDERED: the wearer')
for name, root in (('v3.2 a', 'sim/shirt_render/synthetic_data/v3.2_2026-12-08_camera_grid/batches/a'), ('v3.5 pilot1', 'sim/shirt_render/synthetic_data/v3.5_2026-12-09_near_follow_bundle/batches/pilot1')):
    I = [x for x in csv.DictReader(open(root + '/crops/index.csv')) if x['target'] == 'True']; det = [x for x in I if x['reason'] != 'missed by the detector']; dr = [x for x in det if x['reason'] == 'two people in the crop']
    n = k = 0
    for f in glob.glob(root + '/det/*/labels/*.txt'):
        L = [list(map(float, l.split())) for l in open(f) if l.strip()]; q = [(l[0], [l[1] - l[3] / 2, l[2] - l[4] / 2, l[1] + l[3] / 2, l[2] + l[4] / 2]) for l in L]
        for i, (c, b) in enumerate(q):
            if c == 2: n += 1; k += max([cov(b, o) for j, (_, o) in enumerate(q) if j != i] or [0]) > .2
    rc = [float(x['visible_raycast']) for x in I if x['visible_raycast']]
    print(f"   {name}: dropped as two people (over 20% of the box's pixels) {len(dr)}/{len(det)} ({100*len(dr)/len(det):.1f}%); by the real footage's box measure, print in view {k}/{n} ({100*k/n:.0f}%); under 0.85 visible {sum(v < .85 for v in rc)}/{len(rc)} ({100*sum(v < .85 for v in rc)/len(rc):.0f}%)")
t = [r for r in T]; print(f"   real, same box measure, print in view: {sum(r['person'] for r in t)}/{len(t)} ({100*sum(r['person'] for r in t)/len(t):.0f}%)")
