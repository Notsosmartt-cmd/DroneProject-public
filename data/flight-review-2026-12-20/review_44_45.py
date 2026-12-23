"""Flights 44 and 45 (the 4 m follow, 2026-12-21): the video on the Pi's clock, the true distance and height from the clean video (as metrics.py),
and what the PC sees when the drone's chip sees nobody. MAVENV python (numpy, pyulog not needed). Writes nothing; prints."""
import csv, numpy as np
B = "G:/DroneProject/sim/flights/real/field_2026-12-21_far/"; F = 979.8; LENS = 1.0
FL = {44: ("run_20261220_084512", 45.40, 167.40), 45: ("run_20261220_084813", 17.02, 100.02)}
def rows(p): return [r for r in csv.DictReader(l for l in open(p, encoding="utf-8", errors="replace") if "\0" not in l)]
for no, (run, a, b) in FL.items():
    V = rows(B + run + "_vision.csv"); z = np.load(B + "video_measured_%d.npz" % no); bo, kp = z["box"], z["kp"]; p = z["pts"] - z["pts"][0]
    tv, bx, nd = [], [], []
    for v in V:
        tv.append(float(v["rx_s"])); nd.append(int(v["n_det"]) if (v["n_det"] or "").isdigit() else 0); x = np.nan
        for tr in filter(None, (v["tracks"] or "").split("|")):
            g = tr.split(":")
            if g[0] == v["locked_id"] and g[5] == "1": x = float(g[1])
        bx.append(x)
    tv, bx, nd = map(np.array, (tv, bx, nd)); cx = (bo[:, 0] + bo[:, 2]) / 2; ok = np.isfinite(bx); best = (9e9, 0)
    for off in np.arange(a - 60, a + 10, .01):
        x = p + off; q = np.isfinite(cx) & (x > a) & (x < b)
        if q.sum() > 50: best = min(best, (np.median(np.abs(np.interp(x[q], tv[ok], bx[ok]) - cx[q])), off))
    off = best[1]; t = p + off; print("\n== flight %d: video starts at Pi time %.2f (positions agree within %.0f px)" % (no, off, best[0]))
    at = np.load(B + "attitude_%d.npz" % no); P = np.degrees(np.interp(t, at["t"], at["pitch"]))
    an = kp[:, 15:17]; an = np.max(np.where(an[:, :, 2] > .5, an[:, :, 1], -1), 1)
    whole = np.isfinite(bo[:, 0]) & (an > 0) & (bo[:, 3] < 1265) & (bo[:, 3] > an - 15) & (bo[:, 3] - an < 120)
    fe = np.tan(np.arctan((bo[:, 3] - 640) / F) - np.radians(P + LENS)); he = np.tan(np.arctan((bo[:, 1] - 640) / F) - np.radians(P + LENS)); dist, high = 1.8 / (fe - he), 1.8 * fe / (fe - he)
    fol = (t >= a + 8) & (t < b); q = whole & fol
    pc = lambda v, k: np.percentile(v, k)
    print("   nearest true %.2f m, lowest height %.2f m" % (dist[q].min(), high[q].min())); ii = np.argsort(high[q])[:8]; print("     lowest at", [(round(float(t[q][i]), 1), round(float(high[q][i]), 2), round(float(dist[q][i]), 1)) for i in ii]); lp = np.load(B + "path_%d.npz" % no); print("     the Pixhawk height over take-off, lowest while following %.2f m" % (-lp["z"][(lp["t"] > a + 3) & (lp["t"] < b)].max() + lp["z"][0]))
    print("   true distance (whole person in view, %d pictures): middle %.2f m, 10%%-90%% %.2f-%.2f; height middle %.2f m (%.2f-%.2f)" % (q.sum(), np.median(dist[q]), pc(dist[q], 10), pc(dist[q], 90), np.median(high[q]), pc(high[q], 10), pc(high[q], 90)))
    chip = np.interp(t, tv, nd, left=np.nan, right=np.nan) ; j = np.searchsorted(tv, t).clip(0, len(tv) - 1); chip0 = nd[j] == 0
    pcsee = np.isfinite(bo[:, 0]); h = bo[:, 3] - bo[:, 1]; w = bo[:, 2] - bo[:, 0]
    k = fol & chip0; print("   chip saw nobody in %d of %d pictures (%.0f%%); of those the PC's detector finds a person in %.0f%%" % (k.sum(), fol.sum(), 100 * k.mean() / fol.mean(), 100 * pcsee[k].mean()))
    kk = k & pcsee
    if kk.any():
        edge = (bo[:, 0] < 15) | (bo[:, 2] > 945) | (bo[:, 1] < 15) | (bo[:, 3] > 1265)
        print("     those people: box height middle %.0f px (10%%-90%% %.0f-%.0f) against %.0f px when the chip sees them; touching an edge %.0f%%; bottom edge %.0f%%" % (np.median(h[kk]), pc(h[kk], 10), pc(h[kk], 90), np.median(h[fol & ~chip0 & pcsee]), 100 * edge[kk].mean(), 100 * (bo[kk, 3] > 1265).mean()))
        dd = np.where(whole, dist, np.nan)
        for lo, hi in ((0, 4), (4, 5), (5, 7), (7, 20)):
            m = fol & whole & (dist >= lo) & (dist < hi)
            if m.sum(): print("     true %g-%g m: %4d pictures, chip saw nobody %3.0f%%" % (lo, hi, m.sum(), 100 * chip0[m].mean()))
    # where the person sits in the picture (centre x over width), and when lost which side
    xs = cx / 960
    for lo, hi in ((0, .15), (.15, .85), (.85, 1.01)):
        m = fol & pcsee & (xs >= lo) & (xs < hi)
        print("     across the picture %.2f-%.2f: %4d pictures, chip saw nobody %3.0f%%" % (lo, hi, m.sum(), 100 * chip0[m].mean() if m.sum() else 0))
    sz = fol & pcsee
    for lo, hi in ((0, 150), (150, 250), (250, 400), (400, 2000)):
        m = sz & (h >= lo) & (h < hi)
        if m.sum(): print("     person %d-%d px tall: %4d pictures, chip saw nobody %3.0f%%" % (lo, hi, m.sum(), 100 * chip0[m].mean()))
    np.save(B + "video_on_pi_clock_%d.npy" % no, np.array([off]))
    # each time the person leaves the clean video for 0.5 s or more during the follow: where they were last seen
    gone = fol & ~pcsee; i = 0; n = len(t); ex = []
    while i < n:
        if gone[i]:
            j0 = i
            while i < n and gone[i]: i += 1
            if t[min(i, n - 1)] - t[j0] >= .5 and j0 > 0 and pcsee[j0 - 1]:
                l = j0 - 1; side = "left" if cx[l] < 200 else "right" if cx[l] > 760 else "bottom" if bo[l, 3] > 1240 else "middle"
                ex.append((round(t[j0], 1), round(t[min(i, n - 1)] - t[j0], 1), side, int(h[l])))
        i += 1
    print("   out of the clean video 0.5 s or more: %d times; last seen at the side %d, bottom %d, in the middle (small: far) %d; total %.0f s" % (len(ex), sum(e[2] in ("left", "right") for e in ex), sum(e[2] == "bottom" for e in ex), sum(e[2] == "middle" for e in ex), sum(e[1] for e in ex)))
    print("     ", ex)
