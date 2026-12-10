"""Time from the target's first detection to the lock, and from a drop back to the lock (node vision logs)."""
import csv, glob, os, sys
def tgt(r):
    for part in r["truth"].split("|"):
        p = part.split(":")
        if p[0] == "target_blue" and len(p) > 8: return p
def view(f):
    f = abs(float(f)); return "front" if f < 60 else "side" if f < 120 else "back"
for folder in sys.argv[1:]:
    for f in sorted(glob.glob(os.path.join(os.path.expanduser(folder), "run_*_vision.csv"))):
        rows = list(csv.DictReader(open(f, newline="")))
        first_det = first_tgt = None; out = []; drop_t = None
        for r in rows:
            p = tgt(r); t = float(r["t_s"])
            if p and p[1] == "1" and r["tracks"]:
                x1, y1, x2, y2 = map(float, p[2:6])
                for tr in r["tracks"].split("|"):
                    a = tr.split(":")
                    if len(a) < 10 or not a[1]: continue
                    cx, cy = float(a[1]), float(a[2])
                    if x1 <= cx <= x2 and y1 <= cy <= y2:
                        if first_det is None: first_det = (t, view(p[6]), p[8])
                        if first_tgt is None and a[7] and float(a[7]) > 0.5: first_tgt = t
            ev = r["event"]
            if ev.startswith("lock") or " lock " in (" " + ev):
                if drop_t is None and first_det:
                    out.append(f"first lock {t - first_det[0]:.2f} s after the first detection ({first_det[1]} view, {float(first_det[2]):.1f} m); first 'target' answer after {(first_tgt - first_det[0]) if first_tgt is not None else float('nan'):.2f} s")
                elif drop_t is not None:
                    out.append(f"lock back {t - drop_t[0]:.2f} s after a drop (dropped in {drop_t[1]} view; back in {view(p[6]) if p else '?'} view)")
                drop_t = None
            if "drop" in ev:
                drop_t = (t, view(p[6]) if p else "?")
        if drop_t is not None: out.append(f"no lock again after the drop at {drop_t[0]:.1f} s ({drop_t[1]} view), run ended {float(rows[-1]['t_s']) - drop_t[0]:.1f} s later")
        print(os.path.basename(f)[13:19], "|", "; ".join(out))
