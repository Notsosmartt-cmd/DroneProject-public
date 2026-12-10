"""Read card_bench.sh results and project render times for the standard sizes (batch_sizes.py) under each card set-up.

    python -I card_bench_report.py [--json OUT.json]

For each configuration in runs/speed/cards/: wall time and stills a minute for the benchmark workload; seconds a still by
place and card (render + identification pass + camera search, from the still records); start-up seconds a run (a run's
wall time, from its log file's creation and last write, less its stills); lowest free memory the queue saw.
Projection: a small simulation of render_queue.py (its heavy-first order, 45 s between starts, the card routing) with the
measured start-up and per-still times, for each standard size. The simulation is first checked against the benchmark's
own measured wall time. Test places not in the benchmark take the time of their training twin.
"""
import json
import os
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batch_sizes  # noqa: E402
from render_queue import HEAVY  # noqa: E402

CARDS = HERE / "runs" / "speed" / "cards"
TWIN = {"yard_test": "yard", "street_test": "street", "woodland_test": "woodland"}
PREFER = {"city_day", "woodland", "street", "desert_highway", "street_test", "woodland_test"}
SKIP = {"winter_forest", "grassland", "grass_trees", "yard", "yard_test", "pine_ridge", "summer_garden"}
WORKERS = {"n2": (2, 0), "n3": (3, 0), "n4": (4, 0), "n2a1": (2, 1), "n3a1": (3, 1), "n2a2": (2, 2), "n1a1": (1, 1)}


def read(cfg):
    folder = CARDS / cfg
    res = json.loads((folder / "result.json").read_text())
    still, startup = defaultdict(list), defaultdict(list)
    for meta_file in folder.glob("frames/*/meta.json"):
        meta = json.loads(meta_file.read_text())
        place = meta["scene"]
        by_start = {r["start"]: r for r in meta["runs"]}
        for start, run in by_start.items():
            card = "amd" if str(run.get("device", "")).startswith("HIP") else "rtx"
            ims = [m for m in meta["images"] if start <= int(m["file"].split("_")[1]) < start + run["stills"]]
            per = [m["seconds"] + m["id_seconds"] + m["search_seconds"] for m in ims]
            still[(place, card)] += per
            log = folder / "logs" / f"{place}_{start:04d}.txt"
            if log.exists() and ims:
                wall = os.path.getmtime(log) - os.path.getctime(log)
                startup[card].append(max(0.0, wall - sum(per)))
    free = [float(x) for x in re.findall(r"free (\d+) GB", (folder / "queue.log").read_text())]
    video = [float(x) for x in re.findall(r"video ([\d.]+) GB", (folder / "queue.log").read_text())]
    retries = len(re.findall(r"exit -?\d+, [1-9]\d* left", (folder / "queue.log").read_text()))
    return {"result": res, "still": {k: st.mean(v) for k, v in still.items()}, "n": {k: len(v) for k, v in still.items()},
            "startup": {k: st.mean(v) for k, v in startup.items()}, "min_free_gb": min(free) if free else None,
            "min_video_gb": min(video) if video else None, "retries": retries}


def simulate(jobs, n_rtx, n_amd, d):
    """jobs: [(place, stills)]; returns wall seconds. Mirrors render_queue.py: heavy places first, one start per 45 s,
    the AMD card takes preferred places first and never the skipped ones, the RTX card leaves preferred places to it."""
    queue = sorted(jobs, key=lambda j: HEAVY.index(j[0]) if j[0] in HEAVY else 99)
    t, last_start, busy = 0.0, -1e9, []                 # busy: (end time, card)

    def cost(place, n, card):
        place = TWIN.get(place, place) if (place, card) not in d["still"] else place
        per = d["still"].get((place, card))
        if per is None:                                 # a place this card never rendered in the benchmark
            per = d["still"].get((place, "rtx"), 15.0) * (1.0 if card == "rtx" else 1.6)
        return d["startup"].get(card, d["startup"].get("rtx", 60.0)) + n * per

    while queue or busy:
        busy = [b for b in busy if b[0] > t]
        if queue and t - last_start >= 45:
            amd_running = sum(1 for b in busy if b[1] == "amd")
            rtx_running = len(busy) - amd_running
            pick = None
            if amd_running < n_amd:
                k = next((k for k, j in enumerate(queue) if j[0] in PREFER), None)
                if k is None:
                    k = next((k for k, j in enumerate(queue) if j[0] not in SKIP), None)
                if k is not None:
                    pick = (k, "amd")
            if pick is None and rtx_running < n_rtx:
                k = next((k for k, j in enumerate(queue) if j[0] not in PREFER), 0) if n_amd else 0
                pick = (k, "rtx")
            if pick is not None:
                place, n = queue.pop(pick[0])
                busy.append((t + cost(place, n, pick[1]), pick[1]))
                last_start = t
        nxt = [b[0] for b in busy]
        if queue:
            nxt.append(max(t + 1, last_start + 45))
        if not nxt:
            break
        t = min(x for x in nxt if x > t) if any(x > t for x in nxt) else t + 1
    return t


def usage(data):
    """Processor and memory use during each configuration, from usage.csv (a sample every few seconds, when it was running)."""
    f = CARDS / "usage.csv"
    if not f.exists():
        return
    rows = []
    for line in f.read_text().splitlines()[1:]:
        p = line.split(",")
        try:
            h, m, s = (int(x) for x in p[0].split(":"))
            rows.append((h * 3600 + m * 60 + s, float(p[1]), float(p[4])))
        except (ValueError, IndexError):
            continue
    for cfg, d in data.items():
        r = d["result"]
        hh, mm = (int(x) for x in r["started"].split(" ")[1].split(":"))
        a = hh * 3600 + mm * 60
        mine = [x for x in rows if a <= x[0] <= a + r["wall_s"] + 60]
        if len(mine) >= 10:
            cpu = sorted(x[1] for x in mine)
            d["usage"] = {"samples": len(mine), "cpu_mean_pct": round(sum(cpu) / len(cpu)), "cpu_p90_pct": round(cpu[int(len(cpu) * 0.9)]),
                          "cpu_over_90_share": round(sum(1 for c in cpu if c >= 90) / len(cpu), 2), "min_free_gb": round(min(x[2] for x in mine), 1)}
            print(f"{cfg}: processor mean {d['usage']['cpu_mean_pct']}%, 90th percentile {d['usage']['cpu_p90_pct']}%, at 90% or more in "
                  f"{d['usage']['cpu_over_90_share']:.0%} of samples; lowest free memory {d['usage']['min_free_gb']} GB ({len(mine)} samples)")


def chunks(plan_cmd):
    jobs_spec = [a for a in plan_cmd if re.fullmatch(r"\w+:\d+:\d+", a)]
    chunk = int(plan_cmd[plan_cmd.index("--chunk") + 1])
    out = []
    for spec in jobs_spec:
        place, n, _ = spec.split(":")
        n = int(n)
        out += [(place, min(chunk, n - k)) for k in range(0, n, chunk)]
    return out


def main():
    data = {c.name: read(c.name) for c in sorted(CARDS.iterdir()) if (c / "result.json").exists()}
    stopped = {k: v for k, v in data.items() if v["result"]["stills"] < 120}
    data = {k: v for k, v in data.items() if k not in stopped}
    for k, v in stopped.items():
        print(f"{k}: stopped at {v['result']['stills']} of 120 stills after {v['result']['wall_s']} s (see its queue.log); left out below")
    usage(data)
    bench = [(p, 10) for p, n in (("pine_ridge", 20), ("city_day", 20), ("grassland", 10), ("grass_trees", 10), ("yard", 10), ("woodland", 10),
                                  ("street", 10), ("summer_garden", 10), ("winter_forest", 10), ("desert_highway", 10)) for _ in range(n // 10)]
    base = data.get("n2", {}).get("result", {}).get("wall_s")
    print(f"{'config':6s} {'wall s':>7s} {'stills':>6s} {'a min':>6s} {'vs n2':>6s} {'sim s':>6s} {'min free GB':>11s} {'min video GB':>12s} {'retries':>7s}  start-up s (rtx/amd)")
    out = {}
    for cfg, d in data.items():
        r = d["result"]
        sim = simulate(bench, *WORKERS[cfg], d)
        print(f"{cfg:6s} {r['wall_s']:7d} {r['stills']:6d} {r['stills'] / r['wall_s'] * 60:6.1f} {base / r['wall_s'] if base else 0:6.2f} {sim:6.0f} "
              f"{d['min_free_gb'] or 0:11.0f} {d['min_video_gb'] or 0:12.1f} {d['retries']:7d}  "
              f"{d['startup'].get('rtx', 0):.0f} / {d['startup'].get('amd', 0):.0f}")
        out[cfg] = {"wall_s": r["wall_s"], "stills": r["stills"], "sim_s": round(sim), "startup_s": d["startup"],
                    "min_free_gb": d["min_free_gb"], "min_video_gb": d["min_video_gb"], "retries": d["retries"],
                    "seconds_a_still": {f"{p}/{c}": round(v, 1) for (p, c), v in sorted(d["still"].items())}}
    places = sorted({p for d in data.values() for p, _ in d["still"]})
    print("\nseconds a still (render + identification pass + search), by place: rtx / amd")
    print(f"{'place':15s} " + " ".join(f"{c:>13s}" for c in data))
    for p in places:
        print(f"{p:15s} " + " ".join(f"{d['still'].get((p, 'rtx'), float('nan')):6.1f}/{d['still'].get((p, 'amd'), float('nan')):6.1f}" for d in data.values()))
    print("\nprojected hours for the standard sizes (version 3.3 plans from batch_sizes.py)")
    print(f"{'size':9s} {'stills':>6s} " + " ".join(f"{c:>6s}" for c in data))
    proj = {}
    for size in ("calib", "pilot", "val", "full"):
        cmd, total = batch_sizes.plan("v3.3", size, "x", 1)
        js = chunks(cmd)
        hours = {cfg: simulate(js, *WORKERS[cfg], d) / 3600 for cfg, d in data.items()}
        proj[size] = {"stills": total, **{k: round(v, 2) for k, v in hours.items()}}
        print(f"{size:9s} {total:6d} " + " ".join(f"{hours[c]:6.2f}" for c in data))
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps({"configs": out, "projected_hours": proj}, indent=1))


if __name__ == "__main__":
    main()
