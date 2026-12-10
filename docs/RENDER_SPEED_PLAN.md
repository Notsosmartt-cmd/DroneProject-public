# Render speed plan: faster training renders without losing quality

Ordered tests to make the scene renders (`sim/shirt_render/env_render.py`, run by `render_queue.py`) faster on this PC. Each step has a pass mark. Findings and measurements go in `wiki/references/drone-data-versions.md`; data rules are in `docs/DATA_POOLS.md`.

## The machine (read 2026-12-04)
- Intel Core i9-13900K: 8 performance cores (logical processors 0-15, two per core) and 16 efficiency cores (16-31).
- 64 GB RAM (16 + 16 + 32 GB at 5200 MT/s); 48 GB page file on C:.
- NVIDIA RTX 5060 Ti 16 GB renders (OptiX). An AMD RX 6700 XT 12 GB is installed and unused for rendering.
- NVMe SSDs C: and G: (187 and 168 GB free); a SATA HDD B:.

## Where the time goes (measured 2026-12-04)
Three stills per scene, three Blender processes at once, Cycles timing log (`--debug-cycles`), peak memory read by the process list. Each still is four renders: two exposure previews, the image, the identification pass. "Hand-over" is Cycles copying the scene from Blender before each render, which runs on one core.

| Scene | Objects handed over | Hand-over per render | Final image path tracing | Seconds per still | Peak memory |
|---|---|---|---|---|---|
| Grassland | 6.1 million | 39 s (21-25 s with less load) | 2.1 s | 200-215 (105 earlier) | 14.8 GB |
| Grass and trees | 3.4 million | 12.6 s | 10-11 s | 65-79 | 9.1 GB |
| Winter Forest | 471,000 | 2.3 s | 5-7.5 s | 135-165 | 8.9 GB |
| Summer Garden | 45,000 | 0.4 s | 3.2-3.9 s | 41-48 | 17.3 GB |
| Desert Highway | about 230 | 0.1 s | 1.3-2.1 s | 12-14 | 13.5 GB |
| City | about 310 | 0.03 s | 2.8-3.0 s | 10-11 | 13.8 GB |
| Pine Ridge | 7,300 | 0.04 s | 2.4-4.5 s | 8-10.5 | 7.5 GB |

- Grassland and Grass and trees: the hand-over (object count) is the bottleneck.
- Winter Forest and Summer Garden: rendering is under a tenth of the time; the rest is in Python, most likely the camera-spot search (ray casts against every tree and snow surface). Not yet profiled.
- City, Desert Highway, Pine Ridge: fast per still, but a new process takes 27-57 s before its first still, which is a large share of a 15-still run.
- Core placement: Pine Ridge pinned to a performance core took 6.8-8.4 s per still and 27 s to start; pinned to an efficiency core 10.8-11.4 s and 57 s. During the run Windows put much of the work on efficiency cores while performance cores were mostly idle.
- Each process keeps about one core busy; the graphics card is idle between short bursts.

## Pass marks
- **Same images** (steps 1-4): with the same seed, every still has the same camera, people and sky, and the image differs from the baseline no more than two baseline runs differ from each other (measured: PSNR 65-68 dB, no pixel off by more than 8 of 255), with identical label measures. Such a change may be used for more version 3 batches.
- **Near-identical images** (steps 5-6): PSNR at least 45 dB against the baseline on every test still, mean difference under 1 of 255, at least 99.5% of crops keep their label, and visible-pixel counts within 2%. Such a change starts a new version (`docs/DATA_POOLS.md` rule 1).
- Every test uses fixed seeds, at least 3 stills per scene in all seven scenes, and renders into a scratch folder, never into a pool.

## Steps
1. **Run Blender on the performance cores.** (Tried in version 3.1 batch `a` with `render_queue.py --pin`; the PC blue-screened about 70 minutes in (stop 0x7F, double fault). Cause not proven; pinning is off until the PC passes a memory and stability test under the same load.) Pin each process to one logical processor of its own performance core (0, 2, 4 ... 14) and raise its priority one step; leave the efficiency cores to the rest of the PC. Pass: same images, and seconds per still fall in every scene with three processes.
2. **Number of processes and run length.** With step 1, try 3, 4, 5 and 6 processes and runs of 15 and 40 stills, per scene (light scenes need fewer restarts; heavy scenes still crash in long runs). Limits: RAM at most 85%, video memory at most 90%, no crash. Pass: same images; record stills per hour per scene and pick the best setting per scene.
3. **Profile the slow Python part.** Profile two stills each of Winter Forest and Summer Garden (Python profiler, as was done for Grassland). If the camera-spot search dominates, build the search's ray-cast structure once per process from the same evaluated geometry instead of asking the whole scene for every ray. Pass: same images (same seeds pick the same camera spots), and the search time drops.
4. **The second graphics card.** Render extra processes on the RX 6700 XT (Cycles HIP) when the RTX card's memory is the limit. Pass: same images as the RTX card at the noise level above; if the two cards' images differ more than that, use it only within one new version. Record stills per hour gained.
5. **Camera culling (new version).** Turn on Blender's Simplify camera culling for scenery (tested in Grassland: hand-over 25 s to 3.7 s, still 128 s to 32 s, memory 14.8 to 10.2 GB, PSNR 46-60 dB). Test margins 0.1 and 0.2 in all seven scenes. Pass: near-identical images; pick the smallest margin that passes everywhere.
6. **One render per still (new version).** (a) Set exposure from the final render: render once at exposure 0, meter the full image, then save it again with the exposure applied (no extra render). (b) Take the identification masks from the same render (object index and shader output passes) instead of a second render. Pass: near-identical images, exposure within 0.1 stop of the preview method, and label agreement as above.
7. **Combined run.** All passing steps together, one batch of all seven scenes in a scratch folder. Pass: stills per hour against the baseline for each scene, images and labels within the pass marks, no crash; then the settings go into the next version's `MANIFEST.md` and `pool.json`.

## Second graphics card (step 4), tested 2026-12-09
- **Built:** `env_common.setup_cycles` reads `SHIRT_RENDER_DEVICE` (OPTIX, the default, or HIP for the RX 6700 XT; `SHIRT_HIPRT=1` turns on AMD hardware ray tracing) and records the card in each run's record; `render_queue.py --hip-workers N` runs N more Blender processes on the AMD card beside `--workers` on the RTX card, keeping Winter Forest and Grassland off its 12 GB (`--hip-skip`).
- **Speed (version 3.3, same seeds):** City 6-13 s a still on the AMD card against 6-14 s on the RTX card; the yard (Grass and trees lawn) 33-43 s against 21-23 s. HIP RT gave nothing on the yard (33.9 and 35.1 s against 32.9 and 35.5 s).
- **Images:** same camera, people and sky. With the same exposure (the yard) 47.7 and 50.8 dB against the RTX card's images, above the near-identical mark of 45 dB; in City the exposure, metered from each card's own render, came out 0.02-0.03 stop apart, which shifts the whole picture's brightness (27-32 dB). Label pixel counts differ by a few pixels. So the cards may share a batch within one version, with the card recorded per run.
- **What it adds:** a third process on a card that was idle; worth most in places without dense grass (City, Pine Ridge, the test scenes), little in the grass-heavy places, where it is about half the RTX card's speed.

### Card configurations timed (2026-12-09 12:02-12:49)
`sim/shirt_render/card_bench.sh` renders the same 120 version 3.3 stills (ten places, runs of 10, fixed seeds) under each configuration with nothing else running; `card_bench_report.py` reads it. Saved: `tools/audit/results/2026-12-09/card_bench.txt`.

| Configuration | 120 stills | Against two RTX processes | Lowest free memory | Lowest free RTX memory |
|---|---|---|---|---|
| 2 RTX processes (the batches so far) | 875 s | 1.00 | 30 GB | 9.6 GB |
| 2 RTX + 1 AMD, routed | 760 s | 1.15 | 20 GB | 8.3 GB |
| 3 RTX | 815 s | 1.07 | 23 GB | 4.3 GB |
| 3 RTX + 1 AMD | stopped at 50 stills | not finished | under 8 GB (the queue's low-memory stop) | 4.9 GB |

- **The RTX card is the limit, not the processor.** With three RTX processes the processor averaged 22% (90th percentile 37%) while the card sat at 97-99% whenever a render was in flight, and every place's seconds a still rose (yard 23.6 to 27.6, Winter Forest 13.1 to 15.7, street 9.6 to 11.9). Blender prepares each still on one thread, so one process uses about one core.
- **Start-up is 22-24 s a run** (not the minute assumed earlier), so longer runs save little.
- **The AMD card** matches the RTX card in City (8.8 s a still against 7.8-8.7) and is 2-3 times slower in Desert Highway (12.7 against 5.3) and the woodland (31.2 against 9.7); with other work on the processor it was slower still (the pilot render of the same morning: City 20 s, Pine Ridge 26 s).
- **Four processes do not fit in memory** with the heavy places (64 GB, about 42 GB free at rest).
- **Projected for the standard sizes** (a simulation of the queue with these timings; it reproduces the benchmark's own wall times within 3%): pilot 1.01 h with two RTX processes, 0.87 h with the AMD card added, 0.81 h with three RTX; full 3.40, 2.83 and 2.60 h. The two faster set-ups are within the projection's error of each other; two RTX + one AMD leaves twice the free RTX memory and is the one `batch_sizes.py --hip 1` gives.
- `render_queue.py --min-free-gb N` stops the queue when Windows has under N GB free; `tools/usage_log.py` logs the processor by process, clock speeds, memory and the RTX card during a run.

### AMD hardware ray tracing, Gazebo's card and ZLUDA (2026-12-09 afternoon)
- **HIP-RT** (`sim/shirt_render/hiprt_test.sh`, `hiprt_report.py`; five stills a place, the same seeds as plain HIP, plain HIP again and HIP-RT; other work was running, so the times are rough): woodland 27.9-33.6 s a still plain against 21.3 s with HIP-RT; Pine Ridge 15.9-21.0 against 12.0; the test woodland 24.1 against 22.0. Label pixel counts differ by at most 2-3 px, the same as between two plain runs. Images: two plain runs agree at 53-75 dB; HIP-RT against plain 33-43 dB in the woodland (a patch of leaf cards renders differently), 41-58 dB in Pine Ridge. Against the RTX card's render of the same woodland stills plain HIP is at 29.3-41.8 dB and HIP-RT at 31.4-41.8 dB: the two cards already differ that much in foliage, and HIP-RT is no further from the RTX card than plain HIP. So the queue's AMD process now renders with HIP-RT (`SHIRT_HIPRT`, recorded per run), and AMD-rendered stills of tree places are not near-identical to RTX ones (under the 45 dB mark): they stay inside one version, with the card recorded.
- **Gazebo's card:** Gazebo draws on the AMD card (`sim/gazebo/run_sim.sh`; `ogre2.log` reads `D3D12 (AMD Radeon RX 6700 XT)`), so an AMD render process shares the simulator's card. A Gazebo server crashed in the card's driver on 2026-12-09 while one ran. `render_queue.py` now starts no AMD render process while a `gz sim` is running. Stale lines in `docs/SIM_SETUP.md` and `docs/SIM_PLAN.md` that named the NVIDIA card were corrected.
- **ZLUDA** (Blender's CUDA path on AMD cards), read 2026-12-09: the latest build is a pre-release (v7-preview.21) whose quick start says it "will likely not work with your application yet"; it needs AMD's HIP SDK, which is not installed here (`HIP_PATH` points at a folder that does not exist) and which community guides treat as not officially covering the RX 6700 XT (replacement library files from a third party). Nothing was downloaded. Not pursued: Blender's own HIP path has a kernel for this card, and the one speed test found put ZLUDA a few percent ahead of HIP on Blender 4.0.

## Results (2026-12-08)
Steps 3, 5 and 6(a) were built for version 3.2 (`render_speed.py`, `raycast_bvh.py`, options of `env_render.py`), plus one change the steps above did not list: fewer grass blades.
- **Fewer grass blades:** Grassland's render-time grass density is multiplied by a share drawn per run from 0.3-0.6 (its viewport density, which the ray casts see, is unchanged); Grass and trees renders 30% of its child tufts (Blender's Simplify). Trees, bushes and the ground are not touched. At 30% Grass and trees looks the same at drone distance; Grassland shows visibly more bare ground, so its share is drawn per run for variety rather than fixed.
- **Camera culling (step 5):** for the scattered grass only (margin 0.1, grass within 4 m of the camera kept for its shadows); trees are never culled, so their shadows from outside the frame stay.
- **One render for the exposure (step 6a):** the image is rendered once at exposure 0, saved again with other view exposures (`save_render`, no new render) and metered the same centre-weighted way, in place of two quarter-size previews that each handed the whole scene over again. The previews had metered City about 2 stops too bright (mean brightness 155-166 of 255 against the 0.40 target); the image's own render hits the target (101-107).
- **One ray-cast tree for the camera-place search (step 3):** built once per process from every solid rendered object; the labels' own ray casts still use the scene. Measured in the version 3.2 smoke test (below).

Same seeds and stills as version 3.1 batch `a` (three per scene), one Blender process at a time, 2026-12-08 21:32-22:04 (`speed_test.sh`, table by `speed_report.py`; same camera, people and sky in both, checked against batch `a`). Seconds per still, "search" including the exposure previews when they are used:

| Scene | Version 3.1 options: search / image / identification = total | Speed options | Faster |
|---|---|---|---|
| Grassland | 70.9 / 33.0 / 30.9 = 134.7 | 5.6 / 4.2 / 1.3 = 11.1 | 12.2 x |
| Grass and trees | 22.4 / 20.5 / 13.9 = 56.8 | 0.5 / 10.7 / 5.1 = 16.4 | 3.5 x |
| Winter Forest | 89.4 / 8.8 / 3.8 = 101.9 | 72.7 / 10.0 / 3.4 = 86.1 | 1.2 x |
| Summer Garden | 22.6 / 4.8 / 3.6 = 31.1 | 11.8 / 7.4 / 3.1 = 22.3 | 1.4 x |
| City | 6.1 / 3.8 / 1.2 = 11.1 | 0.9 / 7.7 / 1.4 = 10.0 | 1.1 x |
| Pine Ridge | 4.4 / 3.4 / 0.9 = 8.7 | 1.8 / 4.6 / 0.7 = 7.0 | 1.2 x |
| Desert Highway | 6.0 / 3.1 / 1.6 = 10.7 | 1.1 / 4.7 / 1.4 = 7.2 | 1.5 x |

- Grassland's whole Blender process for three stills took 52 s against 434 s.
- In the light scenes the image itself now carries the first render's start-up cost, which the previews used to carry, so the image time rises while the total falls.
- Winter Forest stays slow in that table: its time is the camera-place search. A profile (2026-12-08 22:20, two stills) put 265 of 336 s in `env_common.cast`: Blender's `scene.ray_cast` took about 0.1 s a ray against about 880,000 scattered instances, for the search and for the labels' visibility probes alike.
- **The ray-cast trees (step 3, `raycast_bvh.py`):** one tree per process of every solid rendered object (copies smaller than 0.25 m left out; a mesh repeated so often that its copies would pass 1.5 million triangles goes in as its bounding box, so the search treats it as slightly larger, never smaller; over 16 million triangles the search falls back to `scene.ray_cast`), and a small tree of the people shown, built per still, for the visibility probes. Version 3.2 smoke test, two stills each, all version 3.2 options on (`v32_smoke.sh`, 22:25-22:27): Winter Forest 12.5 s a still (search 0.8 s; the tree of 13.7 million triangles takes 18.6 s to build once per process), Summer Garden 10.2 s (search 0.8 s), against 101.9 and 31.1 s with the version 3.1 options.
- Version 3.2 adds work of its own (the camera model's image processing, the 4:3 frame, more grass in Grassland, whose share is drawn from 0.3-0.6): Grassland 21.0 s, Grass and trees 22.5 s, City 10.4 s, Pine Ridge 8.4 s, Desert Highway 10.2 s a still. Over the seven downloaded scenes, one still each: 355 s with the version 3.1 options, 95 s with version 3.2's.
- Images differ from batch `a` in the grass and the exposure only; visible person pixels changed by 0-4% in the grass scenes (less grass in front of legs), 0% elsewhere.

## Notes
- Steps 1-4 do not change what is rendered, so they speed up more version 3 batches as well.
- Steps 5 and 6 change the images slightly; whatever passes becomes part of the next version's generator, together with the planned content changes (`wiki/references/drone-data-versions.md`, version 3 gaps).
- Measured figures above are from runs with three processes sharing the PC; single-process figures are lower (Grassland 105 s per still).
