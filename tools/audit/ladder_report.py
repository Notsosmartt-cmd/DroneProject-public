"""Per-run report of the follow ladder sets (tools/chain_gazebo_leg.sh lad_*; audit finding 81): for every run, when
the drone first had the target inside its rung's band, the distance held, the nearest approach, the shares inside the
band and under the floor, the offset from the picture's centre, how often the frame cut the feet or the head, where the
range came from, and where the true target was when the run ended. Run in WSL:

    python3 -I tools/audit/ladder_report.py <chain out dir>/manifest.tsv
"""
import csv, glob, os, statistics, sys

def truth(cell, name="target_blue"):
    for part in cell.split("|"):
        p = part.split(":")
        if p[0] == name and len(p) >= 9:
            return dict(vis=p[1] == "1", box=tuple(float(v) for v in p[2:6]), facing=float(p[6]), cov=float(p[7]), dist=float(p[8]))
    return None

def run_report(node_csv, lo, hi, floor):
    rows = list(csv.DictReader(open(node_csv, newline="")))
    vis = {int(r["seq"]): r for r in csv.DictReader(open(node_csv[:-4] + "_vision.csv", newline=""))}
    act = [r for r in rows if r["state"] in ("tracking", "lost", "holding")]
    if not act:
        return None
    t0 = float(act[0]["t_s"])
    dur = float(act[-1]["t_s"]) - t0
    seen, pts = set(), []
    for r in act:
        if not r["frame_id"]:
            continue
        seq = int(r["frame_id"])
        if seq in seen or seq not in vis:
            continue
        seen.add(seq)
        g = truth(vis[seq]["truth"])
        if g:
            pts.append((float(r["t_s"]) - t0, g, r))
    d_all = [g["dist"] for t, g, r in pts if t >= 10 and g["vis"]]
    first = next((k for k, (t, g, r) in enumerate(pts) if t >= 10 and lo <= g["dist"] <= hi), None)
    held = [g["dist"] for t, g, r in pts[first:]] if first is not None else []
    under = sum(1 for d in held if d < floor)
    src = {}
    for t, g, r in pts:
        if r["state"] == "tracking":
            src[r["range_source"] or "-"] = src.get(r["range_source"] or "-", 0) + 1
    n = sum(src.values()) or 1
    errx = [abs(float(r["error_x_used"])) for t, g, r in pts if r["state"] == "tracking" and r.get("error_x_used")]
    # where the true target was at the end
    last = [(t, g) for t, g, r in pts if t > dur - 4]
    cx = [((g["box"][0] + g["box"][2]) / 2 - 640) / 640 for t, g in last]
    cut_feet = sum(1 for t, g, r in pts if g["box"][3] > 957) / max(1, len(pts))
    cut_head = sum(1 for t, g, r in pts if g["box"][1] < 3) / max(1, len(pts))
    return dict(dur=dur, arrive=pts[first][0] if first is not None else float("nan"),
                d50=statistics.median(held) if held else float("nan"), dmin=min(d_all, default=float("nan")),
                inside=sum(lo <= d <= hi for d in held) / len(held) if held else 0.0, under=under / len(held) if held else 0.0,
                src={k: round(100 * v / n) for k, v in sorted(src.items(), key=lambda kv: -kv[1])},
                errx95=sorted(errx)[int(0.95 * len(errx))] if errx else float("nan"),
                end_cx=(round(min(cx), 2), round(max(cx), 2)) if cx else None,
                end_dist=round(last[-1][1]["dist"], 1) if last else None, end_vis=last[-1][1]["vis"] if last else None,
                cut_feet=cut_feet, cut_head=cut_head)

if __name__ == "__main__":
    import json, subprocess
    man = sys.argv[1]
    prof = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sim", "flight_profile.json")))["follow"]["rungs"]
    print("set | run | s | arrives s | dist held 50 / min | in band | under floor | 95% of |offset| | feet cut / head cut | range from | end: target at (offset min..max), m, in view")
    for line in open(man).read().splitlines()[1:]:
        f = line.split("\t")
        if not f[0].startswith("lad_") or f[4] != "done":
            continue
        rung = prof[f[0][4:].split("_")[0]]
        lo, hi = rung["band_m"]
        for csvf in sorted(glob.glob(os.path.join(f[5], "run_*[0-9].csv"))):
            r = run_report(csvf, lo, hi, rung["floor_m"])
            if not r:
                print(f"{f[0]} | {os.path.basename(csvf)[4:19]} | never tracked"); continue
            print(f"{f[0]} | {os.path.basename(csvf)[13:19]} | {r['dur']:.0f} | {r['arrive']:.0f} | {r['d50']:.1f} / {r['dmin']:.1f} | {100*r['inside']:.0f}% | {100*r['under']:.0f}% | "
                  f"{r['errx95']:.2f} | {100*r['cut_feet']:.0f}% / {100*r['cut_head']:.0f}% | {r['src']} | {r['end_cx']}, {r['end_dist']}, {r['end_vis']}")
