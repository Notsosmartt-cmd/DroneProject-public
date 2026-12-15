"""Height of the drone in FifthManualFlight.MOV (log 30) from the picture, against the autopilot and the barometer.
Same method as video_height34.py; here the drone also moves away from the phone, so the height is taken from the
picture's middle row (the phone stands on the floor, about level):  height = W * (540 - y) / width_px, minus the same
for the drone standing on the floor before the flight. W = 0.25 to 0.38 m. A phone tilted by 3 degrees shifts the
result by about 0.3 m at 6 m. Run from the repository root with tools/flight_evidence/.venv/Scripts/python.exe.
"""
import cv2, numpy as np, csv
from pathlib import Path
from pyulog import ULog
HERE = Path(__file__).parent
VIDEO, LOG, BOOT_MINUS_VIDEO = 'FifthManualFlight.MOV', 'data/flight-review-2026-12-14/Fifth/log_30.ulg', 27.90
X0, X1, Y0, Y1 = 150, 1560, 0, 1040
cap = cv2.VideoCapture(VIDEO)
def grab(t, color=False):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    if color: return f
    return cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[Y0:Y1, X0:X1].astype(np.int16)
# Background without the drone: the room while the drone stands at its start, with the start patch taken from frames
# in which the drone is in the air.
bg = np.median(np.stack([grab(t) for t in np.arange(226.0, 230.0, 0.5)]), 0)
air = np.median(np.stack([grab(t) for t in np.arange(235.5, 238.0, 0.5)]), 0)
PX0, PX1, PY0, PY1 = 360 - X0, 660 - X0, 850 - Y0, 1020 - Y0
bg[PY0:PY1, PX0:PX1] = air[PY0:PY1, PX0:PX1]
rows, crops = [], []
for t in np.arange(226.0, 240.5, 0.25):
    g = grab(t); d = (np.abs(g - bg) > 22).astype(np.uint8)
    d = cv2.dilate(cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), np.ones((5, 5), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(d)
    best = None
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if a < 60: continue
        if best is None or a > best[4]: best = (x, y, w, h, a)
    if best is None: rows.append((t, np.nan, np.nan, np.nan)); continue
    x, y, w, h, a = best; rows.append((t, x + w / 2 + X0, y + h / 2 + Y0, w - 4))
    cx, cy = int(x + w / 2), int(y + h / 2); s = g[max(0, cy - 60):cy + 60, max(0, cx - 60):cx + 60].astype(np.uint8); c = np.zeros((120, 120), np.uint8); c[:s.shape[0], :s.shape[1]] = s
    crops.append(cv2.putText(c, '%.1f' % t, (2, 12), 0, .4, 255, 1))
R = np.array(rows)
u = ULog(LOG); boot0 = u.start_timestamp / 1e6
ds = lambda n: next(d.data for d in u.data_list if d.name == n and d.multi_id == 0)
lp, ad, m = ds('vehicle_local_position'), ds('vehicle_air_data'), ds('actuator_motors')
vt = lambda d: d['timestamp'] / 1e6 - BOOT_MINUS_VIDEO
ekf = np.interp(R[:, 0], vt(lp), -lp['z']); baro = np.interp(R[:, 0], vt(ad), ad['baro_alt_meter']); cmd = np.interp(R[:, 0], vt(m), np.nanmean([m[f'control[{i}]'] for i in range(4)], 0))
Yw = (540 - R[:, 2]) / R[:, 3]; fl = (R[:, 0] < 229.5) & ~np.isnan(Yw); y0 = np.median(Yw[fl])
print('on the floor 226-229.5 s: y %.0f px, width %.0f px; motors start at video %.1f s; kill at 238.99 s' % (np.median(R[fl, 2]), np.median(R[fl, 3]), vt(m)[np.argmax(cmd > .05)] if False else R[np.argmax(cmd > .05), 0]))
e0, b0 = np.mean(ekf[fl]), np.mean(baro[fl])
print('video_s  x_px y_px width_px  height(W=0.25) height(W=0.38)  autopilot barometer  motor command')
out = []
for a in np.arange(226, 240.5, 0.5):
    k = (R[:, 0] >= a) & (R[:, 0] < a + .5) & ~np.isnan(Yw)
    if not k.any(): print('%6.1f  not found' % a); continue
    r = (a, np.median(R[k, 1]), np.median(R[k, 2]), np.median(R[k, 3]), 0.25 * (np.median(Yw[k]) - y0), 0.38 * (np.median(Yw[k]) - y0), np.mean(ekf[k]) - e0, np.mean(baro[k]) - b0, np.mean(cmd[k]))
    out.append(r); print('%6.1f  %5.0f %4.0f %4.0f      %6.2f %6.2f        %6.2f %6.2f     %.2f' % r)
with open(HERE / 'video_height30.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow('video_s x_px y_px width_px height_m_W025 height_m_W038 ekf_m baro_m command'.split()); w.writerows(out)
cols = 12; sheet = np.zeros((120 * ((len(crops) + cols - 1) // cols), 120 * cols), np.uint8)
for i, c in enumerate(crops): sheet[120 * (i // cols):120 * (i // cols) + 120, 120 * (i % cols):120 * (i % cols) + 120] = c
cv2.imwrite(str(HERE / 'video_height30.png'), sheet)
f = grab(238.5, True); cv2.imwrite(str(HERE / 'video_height30_frame238.jpg'), f[0:700, 700:1500])
