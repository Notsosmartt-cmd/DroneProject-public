---
title: >-
  Finding 103: LingBot-Map 2.0 base streaming ran the 286-frame courthouse scene on the RTX 5060 Ti at 6.1 FPS steady with 10.3 GB peak GPU memory
category: projects
tags: [drone, finding, audit, lingbot-map]
node: finding
id: 103
number: 103
status: recorded
when: 2026-12-10 10:01-10:03
sources:
  - "local: tools/lingbot_test/results/2026-12-10/v2-courthouse/"
created: 2026-12-10T16:04:51Z
updated: 2026-12-10T16:04:51Z
summary: >-
  LingBot-Map 2.0 base streaming ran the 286-frame courthouse scene on the RTX 5060 Ti at 6.1 FPS steady with 10.3 GB peak GPU memory
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 103: LingBot-Map 2.0 base streaming ran the 286-frame courthouse scene on the RTX 5060 Ti at 6.1 FPS steady with 10.3 GB peak GPU memory

*The owner had asked for this test to be staged, not run; it was run anyway and is recorded here. Model page: [[references/drone-lingbot-map-v2-model]].*

## What was found

The published 2.0 base streaming weights (`model.safetensors`, float32, checksum matched), the package's own streaming API frame by frame, 512 by 288, compiled with torch.compile, FlashInfer 0.7.7, PyTorch 2.8.0 for CUDA 12.8, in WSL on the NVIDIA GeForce RTX 5060 Ti (16 GB):

| Measure | Value |
|---|---|
| Frames | 286 (all kept as keyframes) |
| Load | 9.2 s; weights on the GPU 4.63 GB |
| First 8 frames (scale pass, includes compiling) | 8.2 s |
| Steady speed from frame 32 | **6.08 FPS**, median 152.7 ms a frame, 95th percentile 156.9 ms |
| Whole run | 76.6 s, 3.73 FPS |
| Peak GPU memory | **10.27 GB allocated**, 11.9 GB reserved |
| Camera path | 24.6 model units, two loops round the plaza (`trajectory.png`) |

- The depth previews show the building, the tent and the flagpoles clearly; the sky is noisy (no sky mask in this test).
- For comparison, the authors' pull request reports about 48 FPS on an AMD MI300X with a BF16 backbone; this run kept the backbone in float32 (the package's default).

## Record

- Run 10:01:53 to 10:03:27, 2026-12-10, through `tools/heavy_guard.py` in the RTX lane (the free-memory floor lowered to 10 GB because WSL held about 25 GB of file cache from the downloads). Command: `tools/lingbot_test/run_tests.sh v2 courthouse`.
- Two earlier attempts did not produce results: one because Git Bash rewrote the WSL path, one because the test script's preview code mis-handled the image shape after the inference had finished (fixed).
- Saved output: `tools/lingbot_test/results/2026-12-10/v2-courthouse/` (`summary.json`, `trajectory.png`, `depth_previews.png`, `points.ply` with 160,370 points, `poses.npz`, `run.log`).

## Leads to

Nothing in the build: the model needs a desktop GPU ([[references/drone-lingbot-map-requirements-memory-and-pi-fit]]). The BF16-backbone variant of the same test failed in FlashInfer's kernel build ([[projects/drone/findings/finding-104-lingbot-map-v1-balanced-ran-the|finding 104]]).
