"""Barometer and autopilot height against the height from the videos, nine Altitude-mode flights pooled (2026-12-15).
Reads the video_height_<log>.csv files written by video_height_all.py. Run from the repository root:
    tools/flight_evidence/.venv/Scripts/python.exe data/flight-review-2026-12-15/baro_error.py > data/flight-review-2026-12-15/baro_error.txt
Errors are reading minus video height. On the ground (before the video shows the drone rise) the video height is 0.
"""
import numpy as np, csv
LOGS = (23, 27, 28, 29, 30, 31, 32, 33, 34); A = {}; END = {23: 182.85, 27: 157.3}
for n in LOGS:
    r = np.array([[float(x[k]) for k in ('video_s', 'height_m', 'height_low_m', 'height_high_m', 'autopilot_m', 'barometer_m', 'thrust_share', 'sideways_m', 'width_px')] for x in csv.DictReader(open(f'data/flight-review-2026-12-15/video_height_{n}.csv'))])
    t, h, lo, hi, ekf, baro, thr, side, w = r.T
    pre = np.nanmedian(h[thr < 0.05]); up = (h - pre > 0.06) & (thr > 0.6); i0 = np.argmax(up) if up.any() else len(t)
    ground = np.arange(len(t)) < i0
    for v in (h, lo, hi): v[ground] = 0.0
    # Tracking slips, found by looking at the cut-outs (check_<log>.jpg): a jump of 0.6 m in 0.2 s, and the samples after
    # END, where the drone goes behind the wall edge (flight 23) or the patch is only a part of it (flight 27).
    bad = np.zeros(len(t), bool); bad[1:] |= np.abs(np.diff(np.nan_to_num(h, nan=-9))) > 0.6; bad |= t > END.get(n, 1e9)
    sp = np.full(len(t), np.nan); v = ~np.isnan(side); sp[v] = np.abs(np.gradient(side[v], t[v]))
    A[n] = dict(t=t, h=h, lo=lo, hi=hi, ekf=ekf, baro=baro, thr=thr, ground=ground, ok=~np.isnan(h) & ~bad, lift=t[i0] if i0 < len(t) else np.nan, sp=sp)
print('1. EACH FLIGHT   heights in metres at the highest good video sample, and the errors over the whole time in the air')
print('   log  lift-off  highest at   video (low-high)     autopilot  barometer   autopilot error: at highest, range in the air     barometer error in the air: middle, range')
for n, a in A.items():
    air = a['ok'] & ~a['ground'] & (a['h'] > 0.15)
    if not air.any(): print(f'   {n}  never clear of the floor in the picture'); continue
    j = np.where(air)[0][np.argmax(a['h'][air])]; ee = a['ekf'][air] - a['h'][air]; eb = a['baro'][air] - a['h'][air]
    print(f"   {n}   {a['lift']:6.1f}   {a['t'][j]:6.1f}      {a['h'][j]:.2f} ({a['lo'][j]:.2f}-{a['hi'][j]:.2f})      {a['ekf'][j]:5.2f}     {a['baro'][j]:5.2f}        {a['ekf'][j] - a['h'][j]:+.2f}, {ee.min():+.2f} to {ee.max():+.2f}                       {np.median(eb):+.2f}, {eb.min():+.2f} to {eb.max():+.2f}   ({air.sum()} samples)")
P = {k: np.concatenate([a[k][a['ok']] for a in A.values()]) for k in ('h', 'ekf', 'baro', 'thr', 'ground', 'sp')}; P['sp'] = np.nan_to_num(P['sp']); fl = np.concatenate([[n] * a['ok'].sum() for n, a in A.items()])
eb, ee = P['baro'] - P['h'], P['ekf'] - P['h']
print('\n2. BAROMETER ERROR BY WHERE THE DRONE IS   all flights pooled, five samples a second')
def row(name, m):
    if m.sum() < 5: print(f'   {name:44s} too few'); return
    print(f'   {name:44s} middle {np.median(eb[m]):+.2f} m   middle half {np.percentile(eb[m], 25):+.2f} to {np.percentile(eb[m], 75):+.2f}   sample to sample sd {np.std(np.diff(eb[m])) / np.sqrt(2):.2f}   {m.sum():3d} samples, {len(set(fl[m]))} flights')
g = P['ground'].astype(bool)
row('on the ground, thrust under 0.3 of the weight', g & (P['thr'] < 0.3)); row('on the ground, thrust 0.3 to 0.6', g & (P['thr'] >= 0.3) & (P['thr'] < 0.6)); row('on the ground, thrust over 0.6', g & (P['thr'] >= 0.6))
row('in the air, up to 0.3 m', ~g & (P['h'] <= 0.3)); row('in the air, 0.3 to 0.6 m', ~g & (P['h'] > 0.3) & (P['h'] <= 0.6)); row('in the air, 0.6 to 1.2 m', ~g & (P['h'] > 0.6) & (P['h'] <= 1.2)); row('in the air, over 1.2 m', ~g & (P['h'] > 1.2))
m = ~g & (P['h'] > 0.6)
print(f"   above 0.6 m: error against sideways speed in the picture r {np.corrcoef(eb[m], P['sp'][m])[0, 1]:+.2f}; against thrust r {np.corrcoef(eb[m], P['thr'][m])[0, 1]:+.2f}; against height r {np.corrcoef(eb[m], P['h'][m])[0, 1]:+.2f}")
print('\n3. AUTOPILOT HEIGHT ERROR   in the air')
for name, m in (('up to 0.6 m', ~g & (P['h'] <= 0.6)), ('0.6 to 1.2 m', ~g & (P['h'] > 0.6) & (P['h'] <= 1.2)), ('over 1.2 m', ~g & (P['h'] > 1.2))):
    print(f'   {name:14s} middle {np.median(ee[m]):+.2f} m   middle half {np.percentile(ee[m], 25):+.2f} to {np.percentile(ee[m], 75):+.2f}   worst {ee[m][np.argmax(np.abs(ee[m]))]:+.2f}   {m.sum()} samples, {len(set(fl[m]))} flights')
print('   per flight, 3 s after lift-off:', '  '.join(f"{n}: {np.interp(a['lift'] + 3, a['t'][a['ok']], (a['ekf'] - a['h'])[a['ok']]):+.2f}" for n, a in A.items() if not np.isnan(a['lift'])))
