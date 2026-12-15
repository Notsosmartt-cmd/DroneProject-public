import json, sys
ms = ['oracle', 'v32a', 'v35', 'v33']
S = {m: json.load(open(f'{m}/summary.json')) for m in ms}
print('pass marks', S['oracle']['pass_marks'])
for m in ms:
    print(m, 'verdicts', S[m]['verdicts'])
clips = [c['clip'] for c in S['oracle']['clips']]
def pct(v):
    return '-' if v is None else f'{100*v:.0f}'
print('clip | ' + ' | '.join(f'{m} lock/wrong/back' for m in ms))
for i, cl in enumerate(clips):
    row = []
    for m in ms:
        c = S[m]['clips'][i]
        row.append(f"{pct(c.get('locked_on_target_share'))}/{c.get('wrong_lock_s',0):.1f}/{pct(c.get('locked_share_back_view'))}")
    print(cl, '|', ' | '.join(row))
for m in ms:
    agg = {}
    for c in S[m]['clips']:
        for t, d in c['classifier_vs_truth'].items():
            for p, n in d.items():
                agg[(t, p)] = agg.get((t, p), 0) + n
    out = {}
    for t in ('target', 'not_target', 'cant_tell'):
        tot = sum(n for (a, b), n in agg.items() if a == t)
        out[t] = {p: round(100 * agg.get((t, p), 0) / max(1, tot)) for p in ('target', 'not_target', 'cant_tell')}
        out[t]['n'] = tot
    print(m, out)
