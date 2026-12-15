"""Cross-flight re-evaluation of the real logs 8-34 (2026-12-15). Read-only: reads the saved ULogs, writes text.
Run from the repository root:
    tools/flight_evidence/.venv/Scripts/python.exe -W ignore data/flight-review-2026-12-15/crossflight.py > data/flight-review-2026-12-15/crossflight.txt
Sections: 1 per-log table, 2 thrust against command and voltage, 3 battery, 4 barometer against thrust on the ground,
5 height bookkeeping in the air, 6 turning response against the simulated logs, 7 what the logs record and how fast.
"""
import glob, re, numpy as np
from pyulog import ULog
G = 9.80665
FILES = {int(re.search(r'log_(\d+)', s)[1]): s for s in glob.glob('data/flight-review*/**/log_*.ulg', recursive=True)}
# Airborne windows, seconds from the log's first motor sample. Each ends at least 0.3 s before the first kill.
# 13: the one climb of the third session; 23-32: climbs seen in the videos (findings 182, 189);
# 34: in the air from where the video shows it clear of the floor (video 110.5 s) to 1.2 s before the kill.
AIR = {13: (2.0, 3.3), 23: (8.5, 12.1), 27: (6.5, 9.3), 28: (5.5, 7.2), 29: (7.0, 8.4), 30: (5.5, 10.9), 32: (11.2, 12.7), 34: (11.0, 31.5)}
def ds(u, n, i=0):
    return next((d.data for d in u.data_list if d.name == n and d.multi_id == i), None)
class L:
    def __init__(s, n):
        s.n, s.u = n, ULog(FILES[n]); u = s.u
        s.m = ds(u, 'actuator_motors'); s.t0 = float(s.m['timestamp'][0]); s.T = lambda d: (d['timestamp'] - s.t0) / 1e6
        s.dur = (s.m['timestamp'][-1] - s.t0) / 1e6; s.g = np.arange(0, s.dur, .1); g = s.g
        sc = ds(u, 'sensor_combined'); a = np.stack([sc[f'accelerometer_m_s2[{i}]'] for i in range(3)], 1); bi = np.digitize(s.T(sc), g) - 1
        s.A = np.array([a[bi == k].mean(0) if (bi == k).any() else [np.nan] * 3 for k in range(len(g))])
        s.U = np.stack([np.interp(g + .05, s.T(s.m), np.nan_to_num(s.m[f'control[{i}]'])) for i in range(4)], 1); s.ur = np.sqrt((s.U ** 2).mean(1))
        b = ds(u, 'battery_status'); s.V = np.interp(g + .05, s.T(b), b['voltage_v']); s.I = np.interp(g + .05, s.T(b), b['current_a'])
        k = ds(u, 'actuator_armed'); s.kill = next(((k['timestamp'][np.argmax(k[q] > 0)] - s.t0) / 1e6 for q in ('kill', 'manual_lockdown', 'lockdown') if q in k and k[q].any()), None)
        s.arm = (k['timestamp'][np.argmax(k['armed'] > 0)] - s.t0) / 1e6 if k['armed'].any() else 0.0
        s.lp = ds(u, 'vehicle_local_position'); s.ad = ds(u, 'vehicle_air_data'); s.p = u.initial_parameters
logs = {n: L(n) for n in sorted(FILES) if n >= 8}

print('1. PER LOG   mode: 15 Stabilized, 1 Altitude. xy = share of the log with a valid horizontal position.')
for n, l in logs.items():
    gc = ds(l.u, 'estimator_gps_status'); fails = ','.join(q[11:] for q in gc if q.startswith('check_fail') and gc[q].mean() > .05) if gc is not None else '?'
    gp = ds(l.u, 'sensor_gps')
    print(f"{n:3d} {l.dur:5.1f} s  mode {np.unique(ds(l.u,'vehicle_status')['nav_state'])}  kill {l.kill and round(l.kill,1)}  V {l.V.min():.2f}-{l.V.max():.2f}  xy {l.lp['xy_valid'].mean():.2f}  sats {int(np.median(gp['satellites_used']))}  speed acc {np.median(gp['s_variance_m_s']):.2f} m/s (limit {l.p['EKF2_REQ_SACC']})  failing: {fails or 'none'}")
print('   logs with any valid horizontal position:', [n for n, l in logs.items() if l.lp['xy_valid'].any()], 'of', len(logs))

print('\n2. THRUST AGAINST COMMAND AND VOLTAGE   0.5 s blocks in the air; f = specific force in the x-z plane (m/s2); u = rms of the four motor commands')
rows = []
for n, (a, b) in AIR.items():
    l = logs[n]; k = np.where((l.g >= a) & (l.g < b))[0]
    for j in range(0, len(k) - 4, 5):
        s = k[j:j + 5]; rows.append((n, l.ur[s].mean(), l.V[s].mean(), np.hypot(l.A[s, 0], l.A[s, 2]).mean(), np.degrees(np.arctan2(l.A[s, 0].mean(), -l.A[s, 2].mean())), l.I[s].mean()))
D = np.array(rows); n_, u, V, f, tilt, I = D.T
def lofo(X, y, back):
    e = []
    for q in np.unique(n_):
        t = n_ != q; c = np.linalg.lstsq(X[t], y[t], rcond=None)[0]; e += list(back(X[~t] @ c, ~t) - f[~t])
    return np.sqrt(np.mean(np.square(e)))
one = np.ones((len(u), 1))
k1 = np.exp(np.mean(np.log(f) - 2 * np.log(u))); e1 = lofo(one, np.log(f) - 2 * np.log(u), lambda p, m: np.exp(p) * u[m] ** 2)
k2 = np.exp(np.mean(np.log(f) - 2 * np.log(u * V))); e2 = lofo(one, np.log(f) - 2 * np.log(u * V), lambda p, m: np.exp(p) * (u[m] * V[m]) ** 2)
X3 = np.stack([np.ones(len(u)), np.log(V)], 1); c3 = np.linalg.lstsq(X3, np.log(f) - 2 * np.log(u), rcond=None)[0]; e3 = lofo(X3, np.log(f) - 2 * np.log(u), lambda p, m: np.exp(p) * u[m] ** 2)
print(f'   blocks {len(D)} from {len(AIR)} flights')
print(f'   f = k u^2            k {k1:.1f}        error on the flight left out {e1:.2f} m/s2 rms')
print(f'   f = k (u V)^2        k {k2:.4f}      error on the flight left out {e2:.2f} m/s2 rms   <- used below')
print(f'   f = k u^2 V^p        k {np.exp(c3[0]):.4f} p {c3[1]:.2f}  error on the flight left out {e3:.2f} m/s2 rms')
print('   command that gives 1 g:', '  '.join(f'{v:.1f} V {np.sqrt(G / k2) / v:.3f}' for v in (12.4, 12.0, 11.5, 11.0, 10.5, 10.2)))
print(f'   full command at 11.1 V by the same law (an extrapolation, nothing above u 0.67 was flown in the air): {k2 * 11.1 ** 2 / G:.1f} g')
print('   per flight: volts, command for 1 g, PX4 own hover-thrust estimate (median while valid, in the window), thrust direction forward of the body z axis')
for q in np.unique(n_):
    l = logs[int(q)]; h = ds(l.u, 'hover_thrust_estimate'); hv = np.nan
    if h is not None:
        t = l.T(h); m = (t >= AIR[int(q)][0]) & (t < AIR[int(q)][1]) & (h['valid'] > 0); hv = np.median(h['hover_thrust'][m]) if m.any() else np.nan
    m = n_ == q; print(f'   {int(q):3d}  {V[m].mean():5.2f} V  {(u * np.sqrt(G / f))[m].mean():.3f}  PX4 {hv:.3f}  tilt {tilt[m].mean():5.1f} deg  blocks {m.sum()}')
print(f'   thrust direction over all blocks: {tilt.mean():.1f} deg forward, sd {tilt.std():.1f}')

print('\n3. BATTERY   volts against amps before the kill, per flight')
for q in AIR:
    l = logs[q]; m = l.g < (l.kill or l.dur) - .3; c = np.polyfit(l.I[m], l.V[m], 1); print(f'   {q:3d}  no-load {c[1]:.2f} V  resistance {-c[0]*1000:.0f} milliohm  amps in the air {l.I[(l.g>=AIR[q][0])&(l.g<AIR[q][1])].mean():.1f}')

print('\n4. BAROMETER ON THE GROUND   from arming until u first passes 0.38 (too little thrust to lift): barometer height minus its value before the motors')
print('   thrust = k (u V)^2 / g as a share of weight. slope = metres of false height per 1.0 of weight; end = the last second before u 0.38')
S = []
for n, l in logs.items():
    e = np.argmax(l.ur > .38)
    if e < 8 or n < 18: continue
    te = l.g[e]; t = l.T(l.ad); m = t < te; ba = l.ad['baro_alt_meter']; base = ba[t < min(l.g[np.argmax(l.ur > .02)], te)].mean() if (t < l.g[np.argmax(l.ur > .02)]).sum() > 2 else ba[:5].mean()
    th = k2 * np.interp(t[m], l.g, l.ur * l.V) ** 2 / G; y = ba[m] - base
    c = np.polyfit(th, y, 1); r = np.corrcoef(th, y)[0, 1]; S.append((n, c[0], y[t[m] > te - 1].mean(), r))
    print(f'   {n:3d}  slope {c[0]:6.2f} m  end {S[-1][2]:6.2f} m  r {r:5.2f}  thrust at end {th[-1]:.2f}')
S = np.array(S); print(f'   slope median {np.median(S[:,1]):.2f} m (quartiles {np.percentile(S[:,1],25):.2f} to {np.percentile(S[:,1],75):.2f}); reads low in {(S[:,2]<-0.05).sum()} of {len(S)}, high in {(S[:,2]>0.05).sum()}')

print('\n5. HEIGHT BOOKKEEPING IN THE AIR   change over the window: barometer, autopilot height, autopilot vertical speed added up')
for q, (a, b) in AIR.items():
    l = logs[q]; t = l.T(l.lp); m = (t >= a) & (t < b); tb = l.T(l.ad); mb = (tb >= a) & (tb < b)
    dz = -(l.lp['z'][m][-1] - l.lp['z'][m][0]); iv = -np.trapz(l.lp['vz'][m], t[m]); db = np.mean(l.ad['baro_alt_meter'][mb][-3:]) - np.mean(l.ad['baro_alt_meter'][mb][:3])
    sb = ds(l.u, 'estimator_sensor_bias'); ab = sb['accel_bias[2]'][(l.T(sb) >= a) & (l.T(sb) < b)] if sb is not None else [np.nan]
    print(f'   {q:3d}  {b-a:4.1f} s  barometer {db:+5.2f}  height {dz:+5.2f}  speed added up {iv:+5.2f}  gap {dz-iv:+5.2f} m ({(dz-iv)/(b-a):+.2f} m/s)  accel z bias {np.mean(ab):+.2f} m/s2')

print('\n6. TURNING RESPONSE   in the air; wobble = rate above 1 Hz (deg/s rms); gain = angular acceleration per unit of torque command (rad/s2), best delay')
def body(u, a, b, name):
    m = ds(u, 'actuator_motors'); t0 = float(m['timestamp'][0]); T = lambda d: (d['timestamp'] - t0) / 1e6
    av = ds(u, 'vehicle_angular_velocity'); t = T(av); w = np.stack([av[f'xyz[{i}]'] for i in range(3)], 1); s = (t >= a) & (t < b)
    ts = ds(u, 'vehicle_torque_setpoint'); tt = T(ts); tau = np.stack([ts[f'xyz[{i}]'] for i in range(3)], 1)
    nn = max(3, int(round(1 / np.median(np.diff(t))))); hp = w[s] - np.array([np.convolve(w[s][:, i], np.ones(nn) / nn, 'same') for i in range(3)]).T
    tg = np.arange(a, b, .02); o = []
    for i in (0, 1):
        dw = np.gradient(np.interp(tg, t, w[:, i]), .02); best = (-9, 0, 0)
        for d in np.arange(0, .12, .01):
            x = np.interp(tg - d, tt, tau[:, i]); X = np.stack([x, np.ones(len(x))], 1); c = np.linalg.lstsq(X, dw, rcond=None)[0]; r = 1 - np.var(dw - X @ c) / np.var(dw)
            if r > best[0]: best = (r, d, c[0])
        o.append(f'{"roll pitch".split()[i]} gain {best[2]:4.0f} delay {best[1]*1000:3.0f} ms r2 {best[0]:.2f}')
    print(f'   {name:26s} wobble roll/pitch {np.degrees(hp.std(0))[0]:5.1f}/{np.degrees(hp.std(0))[1]:5.1f}  {o[0]}  {o[1]}  gyro logged at {1/np.median(np.diff(t)):.0f} Hz')
for q in (23, 27, 30, 32, 34): body(logs[q].u, *AIR[q], f'real log {q}')
for s, a, b in [('data/flight-review-2026-12-14/test1.5/auto15.ulg', 18, 26), ('data/flight-review-2026-12-14/replay34_baseline/baseline34.ulg', 14, 22)]:
    body(ULog(s), a, b, 'simulated ' + s.split('/')[-1])

print('\n7. WHAT THE LOGS RECORD   log 34, samples a second')
l = logs[34]
for nme in ('sensor_combined', 'vehicle_angular_velocity', 'vehicle_attitude', 'actuator_motors', 'vehicle_local_position', 'vehicle_air_data', 'battery_status', 'manual_control_setpoint', 'sensor_gps'):
    d = ds(l.u, nme); print(f'   {nme:28s} {len(d["timestamp"]) / ((d["timestamp"][-1] - d["timestamp"][0]) / 1e6):6.1f}')
print('   SDLOG_PROFILE', l.p['SDLOG_PROFILE'], ' no esc_status (no motor speed), no distance_sensor, no optical flow')
print('   settings in log 34:', {q: round(float(l.p[q]), 3) for q in ('MPC_THR_HOVER', 'MPC_ALT_MODE', 'EKF2_HGT_REF', 'EKF2_GND_EFF_DZ', 'EKF2_GND_MAX_HGT', 'EKF2_BARO_NOISE', 'EKF2_PCOEF_Z', 'MIS_TAKEOFF_ALT', 'MPC_TKO_SPEED', 'COM_ARM_WO_GPS', 'BAT1_V_FILT', 'MC_BAT_SCALE_EN', 'THR_MDL_FAC', 'CA_ROTOR0_AX')})
