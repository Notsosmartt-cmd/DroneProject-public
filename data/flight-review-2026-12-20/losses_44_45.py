# Each loss in flights 44 and 45 (tracking -> lost): did the chip see nobody, or someone it did not take for the wearer? The PC's look at the same picture.
import csv, re, glob, numpy as np, collections
B = "G:/DroneProject/sim/flights/real/field_2026-12-21_far/"
def rows(p): return [r for r in csv.DictReader(l for l in open(p, encoding="utf-8", errors="replace") if "\0" not in l)]
for no, run, a, b in ((44, "run_20261220_084512", 45.4, 167.4), (45, "run_20261220_084813", 17.02, 100.02)):
    svc = open(sorted(glob.glob(B + "service_" + run[4:17] + "*.txt"))[-1], encoding="utf-8", errors="replace").read().replace("\0", "")
    ev = [(float(m.group(1)), m.group(2)) for m in re.finditer(r"\[ *([\d.]+)\] (.*)", svc)]
    lost = [x for x, s in ev if a <= x < b and "tracking -> lost" in s]; back = [x for x, s in ev if a <= x < b and "-> tracking" in s]
    V = rows(B + run + "_vision.csv"); vt = np.array([float(v["t_s"]) for v in V])
    z = np.load(B + "video_measured_%d.npz" % no); off = float(np.load(B + "video_on_pi_clock_%d.npy" % no)[0]); pt = z["pts"] - z["pts"][0] + off; bo = z["box"]
    kinds = collections.Counter(); dur = collections.defaultdict(list); out = []
    for x in lost:
        y = min([t for t in back if t > x], default=b); k = (vt >= x - 0.6) & (vt < x + 0.05); W = [V[i] for i in np.flatnonzero(k)]
        nd = [int(v["n_det"] or 0) for v in W]; ls = [v["locked_seen"] for v in W]; locked = W[-1]["locked_id"] if W else ""
        ps = []
        for v in W:
            for tr in filter(None, (v["tracks"] or "").split("|")):
                g = tr.split(":")
                if len(g) >= 10 and g[7]: ps.append((g[0] == v["locked_id"], float(g[7]), float(g[4])))
        j = np.argmin(np.abs(pt - x)); pcsee = np.isfinite(bo[j, 0]); h = bo[j, 3] - bo[j, 1] if pcsee else 0
        if nd and max(nd[-3:]) == 0: kind = "chip saw nobody" + (" (PC sees a person %d px tall)" % h if pcsee else " (PC neither)")
        elif nd and nd[-1] > 0 and ls and ls[-1] in ("0", ""): kind = "chip saw someone, not taken for the wearer"
        else: kind = "seen but too briefly / old"
        k2 = kind.split(" (")[0]; kinds[k2] += 1; dur[k2].append(y - x)
        out.append("   %6.1f s, lost %.1f s: %s; detections %s; shirt chance of people seen %s" % (x, y - x, kind, nd[-6:], [(("W" if m else "o"), round(p, 2), int(hh)) for m, p, hh in ps[-4:]]))
    print("\n== flight %d: %d losses" % (no, len(lost)))
    for k, n in kinds.items(): print("   %-45s %2d, lost for a middle %.1f s, total %.0f s" % (k, n, np.median(dur[k]), sum(dur[k])))
    print("\n".join(out))
