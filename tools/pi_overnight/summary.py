"""The Pi's night as tables, from the files copied here.   python -I tools/pi_overnight/summary.py RESULTS_DIR"""
import collections
import csv
import re
import sys
from pathlib import Path

import numpy as np

d = Path(sys.argv[1])
S = list(csv.DictReader(open(d / "system.csv", newline="")))
by = collections.defaultdict(list)
for r in S:
    by[r["phase"]].append(r)
L = collections.defaultdict(lambda: dict(rate=[], lat=[], det=[], ident=[], gf=[], ms=[], mx=[], runs=0))
for f in sorted((d / "logs").glob("*/*_vision.csv")):
    q = L[f.parent.name.split("_", 1)[1]]
    R = [r for r in csv.DictReader(open(f, newline="")) if r["done_s"]]
    if len(R) < 10:
        continue
    R = R[3:]                                       # the models warm up
    t = np.array([float(r["rx_s"]) for r in R])
    q["runs"] += 1
    q["rate"].append((len(t) - 1) / max(0.1, t[-1] - t[0]))
    q["lat"] += [1000 * (float(r["done_s"]) - float(r["rx_s"])) for r in R]
    q["det"] += [float(r["detect_ms"]) for r in R]
    q["ident"] += [float(r["identity_ms"]) for r in R]
for f in (d / "logs").glob("*/out.txt"):
    for m in re.finditer(r"\(([\d.]+) a second\), (\d+) estimates, ([\d.]+) ms a frame, longest ([\d.]+)", f.read_text(errors="replace")):
        q = L[f.parent.name.split("_", 1)[1]]
        q["gf"].append(float(m[1]))
        q["ms"].append(float(m[3]))
        q["mx"].append(float(m[4]))
p = lambda v, k: f"{np.percentile(v, k):.0f}" if v else "-"  # noqa: E731
print("| Part | runs | people pictures a second | delay ms, median / 95% | detector ms | classifiers ms | ground speed a second | its ms a frame | cores busy of 4 | temp, highest | throttled |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for k in ("idle", "detect", "soak", "all_t4", "all_t3", "all_t2", "all_t2_g25", "all_t2_c1", "live", "live_t2_g25", "chip", "chip14", "chip14_gf"):
    q, s = L[k], by.get(k, [])
    if not s:
        continue
    cores = np.mean([sum(float(r[f"core{i}"]) for i in range(4)) / 100 for r in s])
    print(f"| {k} | {q['runs'] or '-'} | {np.mean(q['rate']):.1f}" if q["rate"] else f"| {k} | - | -", end="")
    print(f" | {p(q['lat'], 50)} / {p(q['lat'], 95)} | {p(q['det'], 50)} | {p(q['ident'], 50)} | "
          + (f"{np.mean(q['gf']):.1f} | {np.mean(q['ms']):.0f}" if q["gf"] else "- | -")
          + f" | {cores:.1f} | {max(float(r['temp_c']) for r in s):.0f} | {'yes' if any(int(r['throttled'], 16) & 0xF for r in s) else 'no'} |")
c = d / "camera_numbers.csv"
if c.exists():
    C = list(csv.DictReader(open(c, newline="")))
    print(f"\nCamera, {len(C)} readings {C[0]['time']} to {C[-1]['time']}:")
    for k in ("brightness", "gain", "exposure_ms", "sharpness", "noise_sd_16_40", "noise_sd_40_80", "noise_sd_80_130", "frames_late", "moved_up_deg", "moved_side_deg"):
        v = [float(r[k]) for r in C if r[k] not in ("", None) and (not k.startswith("moved") or r["mount"] == "ok")]
        if v:
            print(f"  {k}: {min(v):g} to {max(v):g}, last {v[-1]:g} ({len(v)} readings)")
