"""Turn the labelling passes into two labelled, test-only pools of real crops (2026-12-15).

  sources/downloads/real_2026-12-12/             the footage of 2026-12-12: every person found, labelled
  sources/downloads/real_2026-12-03_evidence3/   the 256 crops of 2026-12-03, labelled again by what they show
    labels.csv            one row a crop: where it is, what shows, who it is, how the label was reached
    frames.csv            (12 Dec only) one row a sampled frame: people found, the wearer's box, what the check of the
                          frames with nobody found saw
    crops/test/<class>/   the crops, copied (never moved) from the review folder or the frozen pool
    crops/index.csv       what pools.py reads
    MANIFEST.md           what this is, why and how
Also writes labels_<pool>.json beside this script (ids and labels only, no pictures) so the labels are in git.
The label of a crop that both passes gave the same code is that code; any other is settled by a third look
(work/settled.json). Crops marked by the colour rule are "not target"; the 288 of them looked at keep what was seen.
Run from the repository root, after merge_labels.py:
    tools/flight_evidence/.venv/Scripts/python.exe data/real-footage-review-2026-12-15/labels/organize.py
"""
import json, csv, shutil, collections, sys, hashlib
from pathlib import Path
HERE = Path(__file__).parent; R = Path('sources/downloads/real_review_2642'); D3 = Path('sources/downloads/target_shirt_2026-12-03')
P12 = Path('sources/downloads/real_2026-12-12'); P03 = Path('sources/downloads/real_2026-12-03_evidence3'); W = P12 / 'work'
M = json.load(open(W / 'merged.json')); S = json.load(open(W / 'sheets.json')); SET = json.load(open(W / 'settled.json')) if (W / 'settled.json').exists() else {}
EV = {'T': 'target', 'N': 'not_target', 'C': 'cant_tell', 'X': 'no_person'}; WHO = {'W': 'wearer', 'O': 'other', 'U': 'unsure', 'B': 'both'}   # both: one box holds the wearer and another person, neither clearly its subject
def parse(c):
    c = str(c).strip()
    if c.upper().startswith('X') or len(c) < 2: return ['X', 'O', False]
    return [c[0].upper(), c[1].upper(), 'h' in c[2:].lower()]
def final(i):
    a, b = M['A'].get(i), M['B'].get(i)
    if a is None or b is None: raise SystemExit(f'{i}: a pass is missing')
    if a[:2] == b[:2]: return a[0], a[1], int(a[2] and b[2]), 'two passes agree', a, b, ''
    if i not in SET: raise SystemExit(f'{i}: the passes differ and no third look is recorded')
    s = parse(SET[i]); return s[0], s[1], int(s[2]), 'settled by a third look', a, b, SET[i]
code = lambda p: (p[0] + (p[1] if p[0] != 'X' else '') + ('h' if p[2] else '')) if p else ''
B = list(csv.DictReader(open(R / 'boxes.csv'))); OLD = {x['id']: x['label'] for x in csv.DictReader(open(R / 'reviewed.csv'))}
frames = collections.defaultdict(list)
for x in B: frames[(x['video'], x['second'])].append(x)
def overlap(a, others):
    ax1, ay1, ax2, ay2 = [float(a[q]) for q in ('x1', 'y1', 'x2', 'y2')]; area = (ax2 - ax1) * (ay2 - ay1); m = 0.0
    for b in others:
        if b is a: continue
        bx1, by1, bx2, by2 = [float(b[q]) for q in ('x1', 'y1', 'x2', 'y2')]; m = max(m, max(0, min(ax2, bx2) - max(ax1, bx1)) * max(0, min(ay2, by2) - max(ay1, by1)) / area)
    return round(m, 3)
looked = set(S['looked_at']); rows = []
for x in B:
    i = x['id']
    if i in looked: ev, who, hid, how, a, b, third = final(i)
    elif i in M['C']: c = M['C'][i]; ev, who, hid, how, a, b, third = c[0], c[1], int(c[2]), 'colour rule, checked by eye', None, None, ''
    else: ev, who, hid, how, a, b, third = 'N', 'O', 0, 'colour rule', None, None, ''
    rows.append({'id': i, 'video': x['video'], 'second': x['second'], 'x1': x['x1'], 'y1': x['y1'], 'x2': x['x2'], 'y2': x['y2'], 'height': x['height'], 'edge': x['edge'],
                 'overlap': overlap(x, frames[(x['video'], x['second'])]), 'label': EV[ev], 'who': WHO[who] if ev != 'X' else 'none', 'hidden_by_object': hid, 'how': how,
                 'pass_a': code(a), 'pass_b': code(b), 'third_look': third, 'label_2026_12_12': OLD.get(i, ''), 'why_looked_at': S['why'].get(i, '')})
def write_pool(root, rows, src_of, name, extra_cols):
    (root / 'crops').mkdir(parents=True, exist_ok=True)
    for c in ('target', 'not_target', 'cant_tell'):
        d = root / 'crops' / 'test' / c
        if d.exists(): shutil.rmtree(d)
        d.mkdir(parents=True)
    idx = []
    for r in rows:
        if r['label'] == 'no_person': continue
        f = r['id'] + '.jpg'; shutil.copy2(src_of(r['id']), root / 'crops' / 'test' / r['label'] / f)
        idx.append({'file': f, 'split': 'test', 'label': r['label'], **{k: r[k] for k in extra_cols}})
    for path, data in ((root / 'labels.csv', rows), (root / 'crops' / 'index.csv', idx)):
        with open(path, 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    json.dump({r['id']: {k: r[k] for k in ('label', 'who', 'hidden_by_object', 'how') if k in r} for r in rows}, open(HERE / f'labels_{name}.json', 'w'), indent=0)
write_pool(P12, rows, lambda i: R / 'crops' / (i + '.jpg'), 'real_2026-12-12', ('who', 'hidden_by_object', 'overlap', 'edge', 'height', 'video', 'second', 'how'))
# frames: the wearer's box in each sampled frame
F = []; byf = collections.defaultdict(list)
for r in rows: byf[(r['video'], r['second'])].append(r)
for x in csv.DictReader(open(R / 'frames.csv')):
    k = (x['video'], x['second']); w = sorted([r for r in byf.get(k, []) if r['who'] in ('wearer', 'both')], key=lambda r: (r['who'] != 'wearer', -float(r['height'])))
    F.append({'video': x['video'], 'second': x['second'], 'people_found': x['boxes'], 'wearer_box': w[0]['id'] if w else '', 'wearer_boxes': len(w), 'wearer_label': w[0]['label'] if w else '',
              'nobody_found_check': {'E': 'nobody', 'P': 'people, not the wearer', 'W': 'the wearer', 'U': 'unsure'}.get(str(M['F'].get(x['video'] + '_' + x['second'], '')).upper()[:1], '')})
with open(P12 / 'frames.csv', 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=list(F[0])); w.writeheader(); w.writerows(F)
# the crops of 2026-12-03, labelled again by what shows
r03 = []
for i in sorted(looked):
    if not i.startswith('D3_'): continue
    ev, who, hid, how, a, b, third = final(i)
    r03.append({'id': i[3:], 'label': EV[ev], 'who': WHO[who] if ev != 'X' else 'none', 'hidden_by_object': hid, 'how': how, 'pass_a': code(a), 'pass_b': code(b), 'third_look': third})
write_pool(P03, r03, lambda i: D3 / 'labels' / 'crops' / 'target' / (i + '.jpg'), 'real_2026-12-03_evidence3', ('who', 'hidden_by_object', 'how'))
c = collections.Counter; print('12 Dec:', len(rows), dict(c(r['label'] for r in rows)), '| who', dict(c(r['who'] for r in rows)), '| how', dict(c(r['how'] for r in rows)))
print('3 Dec:', len(r03), dict(c(r['label'] for r in r03)), '| how', dict(c(r['how'] for r in r03)))
print('frames:', len(F), 'with the wearer boxed', sum(1 for f in F if f['wearer_box']), '| two wearer boxes in one frame', sum(1 for f in F if f['wearer_boxes'] > 1), '| check of empty frames', dict(c(f['nobody_found_check'] for f in F if f['nobody_found_check'])))
