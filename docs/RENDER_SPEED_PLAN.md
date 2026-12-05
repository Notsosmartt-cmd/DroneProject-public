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

## Notes
- Steps 1-4 do not change what is rendered, so they speed up more version 3 batches as well.
- Steps 5 and 6 change the images slightly; whatever passes becomes part of the next version's generator, together with the planned content changes (`wiki/references/drone-data-versions.md`, version 3 gaps).
- Measured figures above are from runs with three processes sharing the PC; single-process figures are lower (Grassland 105 s per still).
