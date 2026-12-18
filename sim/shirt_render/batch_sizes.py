"""Render sizes: one place to choose how many stills a batch gets, so a quick look and a training set are never confused.

    python -I batch_sizes.py VERSION SIZE BATCH [--seed BASE] [--hip 1] [--workers 2] [--run]     (--hip: processes on the AMD card)

VERSION  a pool name from data_pools.json (v3.2, v3.3, ...); its pool.json lists the training and test-only places.
SIZE     one of SIZES below.
BATCH    the batch folder's name (calib, pilot1, a, b, val, ...).
Prints the render_queue.py command (and runs it with --run). Times are measured on this PC with two Blender processes
(version 3.2 batch a: about 8 stills a minute, 13 s a still inside each process, about a minute to start each run of
25 stills); they double when training shares the graphics card. Disk: about 2.1 MB a still (the PNG frames; crops are
about 2% of that).

Sizes and what each one answers:
  smoke     does every place render with this generator?       2 a place, not a pool (runs/speed/), ~20 min for 13 places
  calib     what does the label rule do on this version?      ~150, test only, ~20-25 min, ~0.3 GB
  pilot     does this change help a model, by a lot?          ~600 (50 a training place, 100 for Pine Ridge and City, 25 a test place), ~1.2 h, ~1.3 GB;
            trained over five seeds and compared with the previous version's crops cut to the same number of stills
            (a recipe source may carry "share": 0.3, a fixed share of the stills); shows large effects only (seed spread on ~130 targets is wide)
  full      the training set for a version that won its pilot  ~2,000 (the version 3.2 / 3.3 batch a mix), ~4 h, ~4 GB
  coverage  the plan's 30 target crops in every grid cell     ~22,000 in several batches (a, b, c, ...), ~45 h, ~45 GB;
            only for a version the scoreboard has accepted, rendered a batch at a time
  val       a validation split from runs of its own           ~540 from the training places, every still val, ~1.1 h
  first     the first batch of an idea or a version (the owner, 2026-12-16: 2,500 stills in all): ~1,750 training stills, ~3.6 h
  modtest   its other part: ~750 test stills from the test-only places, ~1.6 h; rendered once, used by every later version
  near      more close look-alikes to test on (3.6 on)        ~144 from the test-only places, 80% of them near
"""
import json
import subprocess
import zlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRAIN_HEAVY = {"pine_ridge": 2.0, "city_day": 2.0}          # the places with the most layouts get double shares
SIZES = {
    # stills per training place, per test-only place, chunk (stills per Blender run), extra env_render options
    "calib": (12, 8, 12, ""),
    "pilot": (50, 25, 25, "--val-every 10"),
    "full": (150, 110, 25, "--val-every 0"),
    "coverage": (1500, 0, 50, "--val-every 0"),
    "val": (60, 0, 25, "--split-all val"),
    "near": (0, 24, 12, ""),
    # 2,500 together. One job a still, from a shuffled deck (wiki plan page data-version-process): 30% core in training, 14% each other job
    "first": (194.4, 0, 12, "--split-all train --jobs core:15,close:7,back:7,beside:7,cover:7,pose:7"),
    "modtest": (0, 125, 12, "--jobs close:5,back:5,beside:5,cover:5,pose:5"),
}
# --no-persistent from version 3.3 on: with people's worn things shown and hidden per still, Blender crashed in 8 of about
# 32 runs on the afternoon of 2026-12-09 with Cycles' persistent data on (same images without it; the flight-playback
# renders crashed the same way until it was turned off)
# a version may deal its own jobs at a standard size. 3.7 (wiki plan page data-version-3-7): 700 plain, 420 follow, 350 close, 280 beside in
# training; 400 follow and 350 plain in the test; the calibration batch shows every job in every place
SIZES_BY_VERSION = {("v3.7", "first"): (194.4, 0, 12, "--split-all train --jobs plain:20,follow:12,close:10,beside:8"),
                    ("v3.7", "modtest"): (0, 125, 12, "--jobs follow:8,plain:7 --strangers roles"),
                    ("v3.7", "calib"): (12, 8, 12, "--split-all train --jobs plain:5,follow:5,close:1,beside:1")}
GEN = {"v3.2": "--v32 --weather mix --no-target 0.25", "v3.3": "--v33 --weather mix --no-target 0.25 --no-persistent",
       "v3.4": "--v34 --weather mix --no-target 0.25 --no-persistent",
       "v3.5": "--v35 --weather mix --no-target 0.25 --no-persistent",
       "v3.6": "--v36 --weather mix --no-target 0.25 --no-persistent",
       "v3.6.2": "--v36 --weather mix --no-target 0.15 --no-persistent",
       "v3.7": "--v37 --weather mix --no-target 0.15 --no-persistent"}
# version 3.5 (row 10, C17): the woodland, where the later checkpoints fly, gets a double share as well
HEAVY_BY_VERSION = {"v3.5": {"woodland": 2.0}, "v3.6": {"woodland": 2.0}}
# version 3.6: 12 stills a Blender run, because every second block of 12 is tall (row 6), and more near stills in the
# batches that set and test the cut-off (rows 3 and 4)
CHUNK_BY_VERSION = {"v3.6": 12, "v3.6.2": 12, "v3.7": 12}
# the pilot: the wearer leads half of the near stills, so at least a quarter of the wearer's crops stay at 2-4 m (row 1)
EXTRA_BY_VERSION = {**{("v3.6", s): "--near-share 0.45 --lead-roles target:2,print_long:1,blue_long_exact:1" for s in ("pilot", "full")},
                    ("v3.6", "val"): "--near-share 0.6", ("v3.6", "near"): "--near-share 0.8"}


def plan(version, size, batch, seed, hip=0):
    reg = json.loads((HERE / "data_pools.json").read_text(encoding="utf-8"))
    pool_dir = HERE / reg["pools"][version]["path"]
    scenes = json.loads((pool_dir / "pool.json").read_text(encoding="utf-8"))["scenes"]
    per_train, per_test, chunk, extra = SIZES_BY_VERSION.get((version, size), SIZES[size])
    chunk = min(chunk, CHUNK_BY_VERSION.get(version, chunk))
    extra = f"{extra} {EXTRA_BY_VERSION.get((version, size), '')}".strip()
    jobs, k = [], 0
    for name in scenes["train_and_val"] if per_train else []:
        n = int(round(per_train * {**TRAIN_HEAVY, **HEAVY_BY_VERSION.get(version, {})}.get(name, 1.0)))
        jobs.append(f"{name}:{n}:{seed + k}")
        k += 1
    for name in scenes["test_only"] if per_test else []:
        jobs.append(f"{name}:{per_test}:{seed + k}")
        k += 1
    total = sum(int(j.split(":")[1]) for j in jobs)
    out = pool_dir.relative_to(HERE).as_posix() + f"/batches/{batch}"
    gen = f"{GEN[version]} {extra}".strip()
    # the queue stops itself under 10 GB of free memory (other work shares this PC); the same command resumes it
    cmd = ["python", "-I", "render_queue.py", out, *jobs, "--chunk", str(chunk), "--workers", "2", "--min-free-gb", "10", "--gen", gen]
    if hip:      # extra processes on the AMD card (docs/RENDER_SPEED_PLAN.md): places it renders well first, never the grass-heavy
        cmd[-2:-2] = ["--hip-workers", str(hip), "--hip-prefer", "city_day,street,street_test,desert_highway,woodland_test",
                      "--hip-skip", "winter_forest,grassland,grass_trees,yard,yard_test,summer_garden"]
    return cmd, total


def main():
    args = sys.argv[1:]
    if len(args) < 3 or args[1] not in SIZES:
        sys.exit(__doc__)
    version, size, batch = args[:3]
    # a batch's seeds come from its name, so two batches never repeat each other's stills (pilot1 and pilot2 differ)
    seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 10_000 + (zlib.crc32(f"{version}/{batch}".encode()) % 9000) * 100
    hip = int(args[args.index("--hip") + 1]) if "--hip" in args else 0
    cmd, total = plan(version, size, batch, seed, hip)
    if "--workers" in args:              # one Blender process at a time when other work holds the memory
        cmd[cmd.index("--workers") + 1] = args[args.index("--workers") + 1]
    hours = total / 8 / 60
    print(f"{version} {size} batch {batch}: {total} stills, about {hours:.1f} h with two processes, about {total * 2.1 / 1000:.1f} GB")
    print(" ".join(f'"{c}"' if " " in c else c for c in cmd))
    if "--run" in args:
        sys.exit(subprocess.call(cmd, cwd=HERE))


if __name__ == "__main__":
    main()
