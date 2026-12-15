"""Height of the drone from the phone videos of the Altitude-mode flights (2026-12-14), against the autopilot and the
barometer. One method for every flight (it replaces the two single-flight scripts for new work):

  - frames five times a second from the log's start to 6 s after the kill; the phone stands still;
  - two pictures of the room: one from before the motors (drone at its start) and one from after the kill (drone where
    it ended). A pixel belongs to the flying drone when it differs from both, so neither resting place shows up;
  - the largest such patch is the drone; its width in pixels gives the scale, so the lens does not enter:
        height = W_air * (540 - y) / width  -  W_rest * (540 - y0) / width0        (540: the picture's middle row)
    W_air: the drone's width in the air with the props blurred, 0.25 m (0.21 to 0.29);
    W_rest: with the props standing, 0.34 m (0.30 to 0.38). y0, width0: the drone at its start.
Limits: the phone is taken as level (3 degrees of tilt is 0.3 m at 6 m); heights are good to about a fifth.
Run from the repository root:  tools/flight_evidence/.venv/Scripts/python.exe -W ignore data/flight-review-2026-12-15/video_height_all.py [log ...]
Writes video_height_<log>.csv and check_<log>.jpg (the cut-outs) beside this file, and prints a summary.
"""
import cv2, numpy as np, csv, sys, glob
from pathlib import Path
from pyulog import ULog
HERE = Path(__file__).parent; G = 9.80665; K = 0.2549      # the thrust law of crossflight.py
VIDEOS = {'Fourth': ('FourthManualFlight.MOV', 99.75, [(430, 430, 760, 780)]),          # the dog in the archway
          'Fifth': ('FifthManualFlight.MOV', 27.90, [(0, 0, 150, 1080), (1560, 0, 1920, 1080)]),
          'Sixth': ('SixthManualFlight.MOV', 53.65, [(0, 0, 700, 600)])}                 # the tree's lights and the screen
FLIGHTS = {23: 'Fourth', 27: 'Fifth', 28: 'Fifth', 29: 'Fifth', 30: 'Fifth', 31: 'Sixth', 32: 'Sixth', 33: 'Sixth', 34: 'Sixth'}
WA, WR = 0.25, 0.34
def ds(u, n): return next(d.data for d in u.data_list if d.name == n and d.multi_id == 0)
def run(n):
    sess = FLIGHTS[n]; video, off, masks = VIDEOS[sess]
    u = ULog(glob.glob(f'data/flight-review-2026-12-14/{sess}/log_{n}.ulg')[0])
    vt = lambda d: d['timestamp'] / 1e6 - off
    m = ds(u, 'actuator_motors'); cmd = np.sqrt(np.nanmean([np.nan_to_num(m[f'control[{i}]']) ** 2 for i in range(4)], 0)); tm = vt(m)
    arm = ds(u, 'actuator_armed'); kq = next(q for q in ('kill', 'manual_lockdown', 'lockdown') if q in arm and arm[q].any()); tkill = vt(arm)[np.argmax(arm[kq] > 0)]
    tstart = tm[0]; tspin = tm[np.argmax(cmd > 0.03)]
    cap = cv2.VideoCapture(video); cap.set(cv2.CAP_PROP_POS_MSEC, (tstart - 0.2) * 1000)
    T, Fr = [], []; tick = tstart
    while True:
        ok, f = cap.read(); t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000      # after a read: the time of the frame just read
        if not ok or t > tkill + 6: break
        if t >= tick: T.append(t); Fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)); tick += 0.2
    T = np.array(T); keep = np.ones(Fr[0].shape, bool)
    for x0, y0, x1, y1 in masks: keep[y0:y1, x0:x1] = False
    # The empty room: the middle value of every pixel over frames one second apart from 25 s before the log to 25 s
    # after the kill. The drone, a person or the dog is at any one place for well under half of that time.
    dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS); E = []
    for t in np.arange(max(0.5, tstart - 25), min(dur - 0.5, tkill + 25), 1.0):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
        if ok: E.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
    empty = np.median(np.stack(E), 0).astype(np.uint8)
    def blobs(img):
        mask = (cv2.absdiff(img, empty) > 22) & keep
        mask = cv2.dilate(cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), np.ones((5, 5), np.uint8))
        k, lab, st, cen = cv2.connectedComponentsWithStats(mask)
        return [(st[i][4], st[i][0] + st[i][2] / 2, st[i][1] + st[i][3] / 2, st[i][2] - 4, st[i][3] - 4) for i in range(1, k) if st[i][4] >= 70 and 8 < st[i][2] - 4 < 420 and st[i][3] - 4 < 260]
    # the drone at its start: the patch that stays put through the frames before the motors turn
    pre = [i for i in range(len(T)) if T[i] < tspin]; cand = blobs(Fr[pre[-1]])
    stay = [q for q in cand if all(any(np.hypot(q[1] - r[1], q[2] - r[2]) < 6 for r in blobs(Fr[i])) for i in pre[-4:])]
    if not stay: print(n, 'no drone found at the start'); return None
    stay.sort(key=lambda q: -q[0]); _, x0, y0, w0, _ = stay[0]
    rows, crops, last, wide = [], [], (x0, y0), [w0]
    for i, t in enumerate(T):
        if t < tspin - 0.4 or t > tkill + 0.3: continue
        bl = blobs(Fr[i])
        wref = np.median(wide[-5:])       # a patch much narrower than the last ones is a part of the drone, or something else
        bl = [q for q in bl if np.hypot(q[1] - last[0], q[2] - last[1]) < 260 and 0.6 * wref < q[3] < 1.6 * wref]
        if not bl: rows.append((t, np.nan, np.nan, np.nan)); continue
        bl.sort(key=lambda q: np.hypot(q[1] - last[0], q[2] - last[1]) - 0.03 * q[0])
        _, x, y, w, h = bl[0]; rows.append((t, x, y, w)); last = (x, y); wide.append(w)
        cx, cy = int(x), int(y); c = np.zeros((96, 96), np.uint8); sc = Fr[i][max(0, cy - 48):cy + 48, max(0, cx - 48):cx + 48]; c[:sc.shape[0], :sc.shape[1]] = sc
        crops.append(cv2.putText(c, '%.1f' % t, (1, 10), 0, .33, 255, 1))
    R = np.array(rows)
    lp, ad, bt = ds(u, 'vehicle_local_position'), ds(u, 'vehicle_air_data'), ds(u, 'battery_status')
    pre = lambda d, col: np.mean(d[col][vt(d) < tspin]) if (vt(d) < tspin).sum() > 1 else d[col][0]
    ekf = -(np.interp(R[:, 0], vt(lp), lp['z']) - pre(lp, 'z')); baro = np.interp(R[:, 0], vt(ad), ad['baro_alt_meter']) - pre(ad, 'baro_alt_meter')
    thr = K * (np.interp(R[:, 0], tm, cmd) * np.interp(R[:, 0], vt(bt), bt['voltage_v'])) ** 2 / G
    hw = (540 - R[:, 2]) / R[:, 3]; f0 = (540 - y0) / w0
    h = WA * hw - WR * f0; hlo = 0.21 * hw - 0.30 * f0; hhi = 0.29 * hw - 0.38 * f0
    xm = WA * (R[:, 1] - 960) / R[:, 3]; rng = WA / R[:, 3]          # sideways place (m) and range in units of the focal length
    out = np.column_stack([R[:, 0], R[:, 0] + off - u.start_timestamp / 1e6, R[:, 1:4], h, hlo, hhi, xm, ekf, baro, thr])
    with open(HERE / f'video_height_{n}.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow('video_s log_s x_px y_px width_px height_m height_low_m height_high_m sideways_m autopilot_m barometer_m thrust_share'.split()); w.writerows(np.round(out, 3))
    cols = 16; sheet = np.zeros((96 * ((len(crops) + cols - 1) // cols), 96 * cols), np.uint8)
    for i, c in enumerate(crops): sheet[96 * (i // cols):96 * (i // cols) + 96, 96 * (i % cols):96 * (i % cols) + 96] = c
    cv2.imwrite(str(HERE / f'check_{n}.jpg'), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
    ok = ~np.isnan(h); onfloor = R[:, 0] < tspin + 0.3
    print(f'log {n} {sess}: empty room from {len(E)} frames; start y {y0:.0f} px width {w0:.0f} px; seen in {ok.sum()} of {len(R)} samples; before the motors the method reads {np.nanmedian(h[onfloor]) if ok[onfloor].any() else float("nan"):.2f} m; highest {np.nanmax(h):.2f} m at video {R[np.nanargmax(h), 0]:.1f} s; motors at {tspin:.1f}, kill at {tkill:.2f}')
    return out
if __name__ == '__main__':
    for n in ([int(x) for x in sys.argv[1:]] or list(FLIGHTS)): run(n)
