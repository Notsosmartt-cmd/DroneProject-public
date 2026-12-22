"""The wearer's walk of a real follow, rebuilt from the clean video and the Pixhawk's path, as a timed walk for the simulators (problem S46).
python -I rebuild_walk.py 40   writes sim/flights/real/rebuilt/walk_40.json (private: the paths show the yard's shape; never commit).
Place = the camera (0.08 m ahead of the body centre) + the distance along the yaw + the bearing (pole_place.py's geometry).
Distance: the feet and head rows where the whole person is in view (metrics.py: 1.80 m wearer, lens +1.0 deg, fy 979.8); else the torso's
length in the picture (shoulders to hips), scaled on the whole pictures. The camera's turn off the nose and the picture's age are fitted so
that the walk does not swing when the drone turns. Gaps filled straight and marked. Frame: PX4 north/east from the take-off spot."""
import json, sys, numpy as np
R = "G:/DroneProject/sim/flights/real/"; F = 979.8; LENS = 1.0
FL = {40: dict(run="run_20261219_211732", d="field_2026-12-20_follow", video=46.84, ab=(62.85, 156.85), vm="video_measured.npz", att="attitude.npz", path="path.npz"),
      41: dict(run="run_20261219_213742", d="field_2026-12-20_pole", video=80.15, ab=(95.34, 128.54), vm="video_measured.npz", att="attitude.npz", path="path.npz"),
      42: dict(run="run_20261219_235048", d="field_2026-12-20_fix", video=10.45, ab=(20.20, 39.20), vm="video_measured.npz", att="attitude.npz", path="path.npz"),
      43: dict(run="run_20261220_012735", d="field_2026-12-21_fix2", video=100.62, ab=(114.97, 195.97), vm="video_measured.npz", att="attitude.npz", path="path.npz"),
      44: dict(run="run_20261220_084512", d="field_2026-12-21_far", video=28.97, ab=(45.40, 167.40), vm="video_measured_44.npz", att="attitude_44.npz", path="path_44.npz"),
      45: dict(run="run_20261220_084813", d="field_2026-12-21_far", video=12.80, ab=(17.02, 100.02), vm="video_measured_45.npz", att="attitude_45.npz", path="path_45.npz")}
no = int(sys.argv[1]); f = FL[no]; D = R + f["d"] + "/"
z = np.load(D + f["vm"]); bo, kp = z["box"], z["kp"]; t = z["pts"] - z["pts"][0] + f["video"]
at = np.load(D + f["att"]); P = np.degrees(np.interp(t, at["t"], at["pitch"]))
p = np.load(D + f["path"]); Y = np.unwrap(p["yaw"]); I = lambda q, k: np.interp(q, p["t"], Y if k == "yaw" else p[k])
see = np.isfinite(bo[:, 0]); an = kp[:, 15:17]; an = np.max(np.where(an[:, :, 2] > .5, an[:, :, 1], -1), 1)
whole = see & (an > 0) & (bo[:, 3] < 1265) & (bo[:, 3] > an - 15) & (bo[:, 3] - an < 120)
fe = np.tan(np.arctan((bo[:, 3] - 640) / F) - np.radians(P + LENS)); he = np.tan(np.arctan((bo[:, 1] - 640) / F) - np.radians(P + LENS))
dist = np.where(whole, 1.8 / (fe - he), np.nan); high = np.where(whole, 1.8 * fe / (fe - he), np.nan)
ok = lambda j: kp[:, j, 2] > .5
sh, hp = (kp[:, 5, 1] + kp[:, 6, 1]) / 2, (kp[:, 11, 1] + kp[:, 12, 1]) / 2; tor = np.where(ok(5) & ok(6) & ok(11) & ok(12), hp - sh, np.nan)
k = np.nanmedian((dist * tor)[whole & (tor > 20)]); dtor = np.where(tor > 20, k / tor, np.nan)
d = np.where(whole, dist, dtor); src = np.where(whole, "feet", np.where(np.isfinite(dtor), "torso", "none"))
cx = (bo[:, 0] + bo[:, 2]) / 2; bear = np.arctan((cx - 480) / F)
# the wearer only: the box the drone was locked on (run log, by the picture's capture time) within 40 px of the PC's largest box; others' boxes out
import csv
Rr = [r for r in csv.DictReader(l for l in open(D + f["run"] + ".csv", encoding="utf-8", errors="replace") if "\0" not in l)]
fl = lambda r, k: float(r[k]) if r.get(k) not in (None, "", "nan") else np.nan
rc = np.array([fl(r, "capture_s") for r in Rr]); rx = np.array([fl(r, "box_cx") for r in Rr]); rs = np.array([r["state"] == "tracking" for r in Rr])
o = np.argsort(rc); rc, rx, rs = rc[o], rx[o], rs[o]; j = np.clip(np.searchsorted(rc, t), 1, len(rc) - 1); j = np.where(np.abs(rc[j - 1] - t) < np.abs(rc[j] - t), j - 1, j)
locked = rs[j] & (np.abs(rc[j] - t) < .1) & (np.abs(rx[j] - cx) < 40)
alone = see & ~np.isfinite(rx[j])          # nobody locked then (before the follow, or lost): the largest box is kept only where nobody else was about
see = see & (locked | (t < f["ab"][0]) | (no == 40))       # before Follow: the largest person, standing in front of the drone (the field card)
def place(lag, turn):
    y = I(t - lag, "yaw"); a = y + bear + np.radians(turn); cn = I(t - lag, "n") + .08 * np.cos(y); ce = I(t - lag, "e") + .08 * np.sin(y)
    return cn + d * np.cos(a), ce + d * np.sin(a)
a, b = f["ab"]; use = see & np.isfinite(d) & (t >= a - 5) & (t < b)
def swing(v):
    n, e = place(*v); q = use.copy(); tt = t[q]; n, e = n[q], e[q]
    # what a 0.5 s smoothing takes out, against the drone's turn rate: a wrong turn or age makes the walk swing with the drone
    sm = lambda x: np.convolve(x, np.ones(7) / 7, "same"); r = np.hypot(n - sm(n), e - sm(e))[3:-3]
    return np.median(r)
best = min(((swing((lg, tu)), lg, tu) for lg in np.arange(0, .31, .025) for tu in np.arange(-12, 8.1, .5)))
lag, turn = best[1], best[2]
if no != 40 and "--fit" not in sys.argv:      # the mount was not touched between the flights: flight 40's fit (nobody else about, 3% filled) for all
    lag, turn = 0.05, -4.0; best = (swing((lag, turn)), lag, turn)
n, e = place(lag, turn)
# a place more than 1 m from the middle of its neighbours (1.2 s round it) is a wrong reading (a torso misread, a box cut by the edge): out
k_ = np.flatnonzero(use); mn = np.array([np.median(n[k_[max(0, i - 9):i + 10]]) for i in range(len(k_))]); me = np.array([np.median(e[k_[max(0, i - 9):i + 10]]) for i in range(len(k_))])
bad = np.hypot(n[k_] - mn, e[k_] - me) > 1.0; use[k_[bad]] = False; dropped = float(bad.mean())
yaw0 = float(I(t[0], "yaw"))
# a timed walk: 0.5 s medians on a 0.25 s grid, gaps over 1 s filled straight and marked
g = np.arange(a - 5, b + .01, .25); W = []
for q in g:
    m = use & (np.abs(t - q) <= .25)
    W.append((q, np.median(n[m]), np.median(e[m]), int(m.sum())) if m.sum() >= 2 else (q, np.nan, np.nan, 0))
W = np.array(W); have = np.isfinite(W[:, 1]); filled = ~have
for c in (1, 2): W[filled, c] = np.interp(W[filled, 0], W[have, 0], W[have, c])
sm = lambda x: np.convolve(np.r_[[x[0]] * 2, x, [x[-1]] * 2], np.ones(5) / 5, "valid"); W[:, 1], W[:, 2] = sm(W[:, 1]), sm(W[:, 2])
sp = np.hypot(np.diff(W[:, 1]), np.diff(W[:, 2])) / .25
gh = np.interp(g, t[whole], np.where(whole, high, 0)[whole]); dz = -np.interp(g, p["t"], p["z"]) ; ground = dz - gh   # the ground under the wearer, above the take-off spot
out = dict(about=__doc__.splitlines()[0], flight=no, frame="PX4 north/east m from the take-off spot; t on the Pi's clock", follow=[a, b], takeoff_yaw_deg=round(float(np.degrees(I(p["t"][0], "yaw"))), 1),
           fitted=dict(picture_age_s=round(float(lag), 3), camera_turn_deg=round(float(turn), 1), swing_m=round(float(best[0]), 3), torso_scale_m_px=round(float(k), 1)),
           shares=dict(feet=float(np.mean(src[use] == "feet")), torso=float(np.mean(src[use] == "torso")), filled=float(filled.mean()), dropped=dropped),
           speed_m_s=dict(middle=round(float(np.median(sp)), 2), p90=round(float(np.percentile(sp, 90)), 2), most=round(float(sp.max()), 2)),
           t=[round(float(x), 2) for x in W[:, 0]], n=[round(float(x), 2) for x in W[:, 1]], e=[round(float(x), 2) for x in W[:, 2]], filled=[int(x) for x in filled],
           ground_m=[None if not np.isfinite(x) else round(float(x), 2) for x in ground],
           drone=dict(t=[round(float(x), 2) for x in p["t"][::5]], n=[round(float(x), 2) for x in p["n"][::5]], e=[round(float(x), 2) for x in p["e"][::5]], z=[round(float(x), 2) for x in p["z"][::5]], yaw_deg=[round(float(np.degrees(x)), 1) for x in Y[::5]]))
json.dump(out, open(R + "rebuilt/walk_%d.json" % no, "w"))
print("dropped %.0f%% of readings as jumps; " % (100 * dropped), end=""); print("flight %d: picture age %.3f s, camera turned %+.1f deg (swing %.3f m); distance from feet %.0f%%, torso %.0f%%; filled %.0f%%; pace middle %.2f, 90%% %.2f, most %.2f m/s; walk spans %.1f x %.1f m" % (
    no, lag, turn, best[0], 100 * out["shares"]["feet"], 100 * out["shares"]["torso"], 100 * filled.mean(), *out["speed_m_s"].values(), np.ptp(W[:, 1]), np.ptp(W[:, 2])))
