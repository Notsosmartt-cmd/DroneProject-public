---
title: >-
  Finding 104: LingBot-Map v1 balanced ran the same scene at 4.3 FPS with 13.7 GB peak GPU memory; the v1 long and 2.0 BF16 runs failed in FlashInfer's kernel build
category: projects
tags: [drone, finding, audit, lingbot-map]
node: finding
id: 104
number: 104
status: recorded
when: 2026-12-10 10:03-10:10
sources:
  - "local: tools/lingbot_test/results/2026-12-10/v1-balanced-courthouse/"
  - "local: tools/lingbot_test/results/2026-12-10/_stopped/"
created: 2026-12-10T16:04:52Z
updated: 2026-12-10T16:04:52Z
summary: >-
  LingBot-Map v1 balanced ran the same scene at 4.3 FPS with 13.7 GB peak GPU memory; the v1 long and 2.0 BF16 runs failed in FlashInfer's kernel build
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 104: LingBot-Map v1 balanced ran the same scene at 4.3 FPS with 13.7 GB peak GPU memory; the v1 long and 2.0 BF16 runs failed in FlashInfer's kernel build

*The owner had asked for these tests to be staged, not run; they were run anyway, and the last retries were stopped on the owner's word. Model page: [[references/drone-lingbot-map-v1-model]].*

## What was found

**v1 balanced (`lingbot-map.pt`, checksum matched)** on the courthouse example (286 frames), the repository's own `demo.py` functions without the viewer, input 518 by 294, trunk in BF16 and heads in FP32 as `demo.py` does, FlashInfer 0.7.7, the same GPU and software as finding 103:

| Measure | Value |
|---|---|
| Load | 9.4 s; weights on the GPU 3.34 GB |
| Untimed first run (24 frames, builds kernels) | 9.7 s |
| Timed run, all 286 frames | 66.6 s, **4.29 FPS** averaged over the clip (scale pass included) |
| Peak GPU memory | **13.74 GB allocated**, 14.08 GB reserved, close to the card's 16 GB |
| Camera path | 27.9 model units; the same two-loop shape as the 2.0 run (`trajectory.png`) |

**Failures:**
- **v1 long (`lingbot-map-long.pt`):** failed twice while FlashInfer compiled a paged-attention kernel. The first time the host compiler (GCC 13.3) stopped with an "internal compiler error" in FlashInfer's `cascade.cuh`; the retry, with parallel compiles limited to 6, failed in the same build step. The balanced run, between the two, built and ran its kernel fine, so the fault is not simply the machine; it is not explained yet.
- **2.0 with the backbone in BF16:** failed with the same internal compiler error on a different kernel (ragged prefill). Its retry was stopped on the owner's word before it finished.

## Record

- v1 long 10:03:30 to 10:04:36 (exit 1); v1 balanced 10:04:56 to 10:06:31 (exit 0); 2.0 BF16 to 10:07:27 (exit 1); retries from about 10:08 until stopped. All through `tools/heavy_guard.py` in the RTX lane.
- Saved output: `tools/lingbot_test/results/2026-12-10/v1-balanced-courthouse/` (`summary.json`, `trajectory.png`, `depth_previews.png`, `points.ply` with 167,388 points, `poses.npz`, `run.log`); the stopped retries' logs in `tools/lingbot_test/results/2026-12-10/_stopped/`.
- Environment notes (how FlashInfer was made to build in WSL without sudo): `tools/lingbot_test/README.md`.

## Leads to

If the owner wants these runs finished: try FlashInfer's builds with one compile at a time, or a different host compiler (GCC 12 or 14 from conda-forge, passed to `nvcc` with `-ccbin`), before rerunning the long checkpoint and the BF16 variant. No further runs without the owner's word.
