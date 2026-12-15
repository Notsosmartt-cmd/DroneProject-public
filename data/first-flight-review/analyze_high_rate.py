"""Read-only quantitative summary of the first flight ULog; no vehicle commands."""
from pathlib import Path
import numpy as np
from pyulog import ULog

root = Path('/mnt/g/DroneProject/data/first-flight-review')
u = ULog(str(root / 'log_7_2026-12-11-12-46-18.ulg'))
d = {x.name: x.data for x in u.data_list if x.multi_id == 0}
start = u.start_timestamp
def at(t, topic, key):
    a = d[topic]
    idx = np.searchsorted(a['timestamp'], t, side='right') - 1
    return a[key][np.clip(idx, 0, len(a['timestamp']) - 1)]
def span(mask, times):
    dt = np.diff(times, append=times[-1]) / 1e6
    return float(dt[mask].sum())

m = d['actuator_motors']
t = m['timestamp']
relative = (t-start)/1e6
nav = at(t, 'vehicle_status', 'nav_state')
armed = at(t, 'actuator_armed', 'armed').astype(bool)
kill = at(t, 'actuator_armed', 'kill').astype(bool)
thr = (at(t, 'manual_control_setpoint', 'throttle') + 1.0) / 2.0
values = np.stack([m[f'control[{i}]'] for i in range(4)], axis=1)
print('Long first-flight log; high-rate actuator timestamps; throttle is last recorded setpoint.')
for name, state in [('Stabilized',15), ('Altitude',1)]:
    mask = (relative >= 1) & (nav == state) & armed & ~kill & np.isfinite(thr) & np.all(np.isfinite(values), axis=1)
    if not mask.any(): continue
    print(f'{name}: {span(mask,t):.2f}s; {mask.sum()} actuator samples; max stick {100*np.max(thr[mask]):.1f}%')
    for cutoff in (0.7, 0.8): print(f'  stick >= {100*cutoff:.0f}%: {span(mask & (thr >= cutoff),t):.2f}s')
    print(f'  all four motor commands >= 0.9: {span(mask & np.all(values >= 0.9,axis=1),t):.2f}s')
    print('  per-motor time at >= 0.99:', ', '.join(f'M{i+1} {span(mask & (values[:,i]>=.99),t):.2f}s' for i in range(4)))
print('Commands are not measured speed or thrust; floor contact and the approximate timestamps limit interpretation.')
