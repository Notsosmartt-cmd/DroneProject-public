"""Height of the drone in SixthManualFlight.MOV (log 34) measured from the picture, against the autopilot's height.

The phone stands still on the floor, so the drone is the only thing that moves in the right half of the picture.
Each sampled frame is compared with a background (the median of frames after the drone has left the picture);
the largest changed patch is the drone. Its width in pixels gives the scale (the focal length cancels):
    height above the reference frame = W * (y_ref - y) / width_px,   W = the drone's real width seen side-on.
W is 0.25 m (motor to motor on the diagonal) to 0.38 m (with the blurred props), so heights carry about +-25 %.
Run from the repository root:  tools/flight_evidence/.venv/Scripts/python.exe data/flight-review-2026-12-15/video_height34.py
Writes video_height34.csv, video_height34.png (crops for checking) and prints the table.
"""
import cv2, numpy as np, csv, sys
from pathlib import Path
from pyulog import ULog
HERE = Path(__file__).parent
VIDEO, LOG = 'SixthManualFlight.MOV', 'data/flight-review-2026-12-14/Sixth/log_34.ulg'
BOOT_MINUS_VIDEO = 53.65          # data/flight-review-2026-12-14/sync.txt (audio against motor commands, r = 0.83)
X0, X1, Y0, Y1 = 850, 1520, 0, 700  # where the drone flies; leaves out the tree's lights and the counter
T0, T1, STEP = 100.0, 124.5, 0.25
cap = cv2.VideoCapture(VIDEO)
def grab(t):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    return cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[Y0:Y1, X0:X1].astype(np.int16) if ok else None
bg = np.median(np.stack([grab(t) for t in np.arange(126, 131, 0.5)]), 0)
rows, crops = [], []
for t in np.arange(T0, T1, STEP):
    g = grab(t)
    if g is None: continue
    d = (np.abs(g - bg) > 22).astype(np.uint8)
    d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    d = cv2.dilate(d, np.ones((5, 5), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(d)
    if n < 2: rows.append((t, np.nan, np.nan, np.nan, np.nan, 0)); continue
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); x, y, w, h, a = st[k]
    rows.append((t, x + w / 2 + X0, y + h / 2 + Y0, w - 4, h - 4, a))   # -4: the dilation
    cx, cy = int(x + w / 2), int(y + h / 2)
    c = np.zeros((80, 80), np.uint8); s = g[max(0, cy - 40):cy + 40, max(0, cx - 40):cx + 40].astype(np.uint8)
    c[:s.shape[0], :s.shape[1]] = s; crops.append(cv2.putText(cv2.resize(c, (160, 160), interpolation=cv2.INTER_NEAREST), '%.1f' % t, (2, 12), 0, .4, 255, 1))
R = np.array(rows)
u = ULog(LOG); boot0 = u.start_timestamp / 1e6
def ds(n):
    return next(d.data for d in u.data_list if d.name == n and d.multi_id == 0)
lp, ad = ds('vehicle_local_position'), ds('vehicle_air_data')
vt = lambda d: d['timestamp'] / 1e6 - BOOT_MINUS_VIDEO
ekf = np.interp(R[:, 0], vt(lp), -lp['z']); baro = np.interp(R[:, 0], vt(ad), ad['baro_alt_meter'])
ok = (R[:, 5] > 30) & (R[:, 3] > 8) & (R[:, 3] < 120)
ref = np.where(ok & (R[:, 0] >= 109) & (R[:, 0] < 112))[0]
yref, wref = np.median(R[ref, 2]), np.median(R[ref, 3])
out = []
for i, r in enumerate(R):
    hw = (yref - r[2]) / r[3] if ok[i] else np.nan     # in drone widths
    out.append((r[0], r[0] + BOOT_MINUS_VIDEO - boot0, r[1], r[2], r[3], r[4], hw, hw * 0.25, hw * 0.38, ekf[i] - np.mean(ekf[ref]), baro[i] - np.mean(baro[ref])))
with open(HERE / 'video_height34.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow('video_s log_s x_px y_px width_px height_px rise_widths rise_m_W025 rise_m_W038 ekf_rise_m baro_rise_m'.split()); w.writerows(out)
print('reference 109-112 s: y %.0f px, width %.0f px; width over the track: median %.0f, 10-90 %% %.0f-%.0f px' % (yref, wref, np.nanmedian(R[ok, 3]), *np.nanpercentile(R[ok, 3], [10, 90])))
print('video_s log_s  y_px width_px  rise(W=0.25) rise(W=0.38)  autopilot  barometer')
O = np.array(out)
for a in np.arange(T0, T1, 1.0):
    m = (O[:, 0] >= a) & (O[:, 0] < a + 1) & ~np.isnan(O[:, 6])
    if m.any(): print('%6.0f %5.1f %5.0f %5.0f   %6.2f %6.2f     %6.2f %6.2f   n=%d' % (a, np.mean(O[m, 1]), *np.median(O[m][:, [3, 4, 7, 8, 9, 10]], 0), m.sum()))
    else: print('%6.0f   drone not found' % a)
n = len(crops); cols = 14; sheet = np.zeros((160 * ((n + cols - 1) // cols), 160 * cols), np.uint8)
for i, c in enumerate(crops): sheet[160 * (i // cols):160 * (i // cols) + 160, 160 * (i % cols):160 * (i % cols) + 160] = c
cv2.imwrite(str(HERE / 'video_height34.png'), sheet)
