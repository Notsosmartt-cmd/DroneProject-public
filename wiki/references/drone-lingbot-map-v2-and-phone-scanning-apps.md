---
title: >-
  LingBot-Map v2 and the MI300X speed-up (PR 9), compared with phone scanning apps such as Polycam
category: references
tags: [drone, 3d-reconstruction, monocular, slam, lingbot-map, polycam, gpu, research]
sources:
  - conversation:2026-12-09
  - conversation:2026-12-10
  - https://github.com/Robbyant/lingbot-map-v2
  - https://github.com/Robbyant/lingbot-map-v2/pull/9
  - https://github.com/alexhegit/lingbot-map-v2/blob/upstream-mi300x-source-profile/experiments/mi300x_priority/README.md
  - https://github.com/alexhegit/lingbot-map-v2/blob/upstream-mi300x-source-profile/experiments/mi300x_priority/VALIDATION.md
  - https://poly.cam/blog/lidar-vs-photogrammetry-which-3d-scanning-method-is-right-for-you
  - https://learn.poly.cam/hc/en-us/articles/30549172696084
  - https://all3dp.com/4/polycam-update-brings-ai-powered-3d-scanning-to-your-regular-iphone/
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  What He Y.'s LinkedIn post and GitHub PR 9 actually are (a speed-up of the LingBot-Map v2 model on one AMD MI300X, not an app), and how that differs from Polycam: RGB-only streaming reconstruction with arbitrary scale on a datacenter GPU, against a phone app that uses a LiDAR sensor or cloud photogrammetry.
provenance:
  extracted: 0.65
  inferred: 0.3
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# LingBot-Map v2 and the MI300X speed-up, compared with phone scanning apps

> Researched 2026-12-09 and 2026-12-10 after the owner shared a LinkedIn post and a GitHub pull request. The PR text, file list, the repository README, the PR's reproduction and validation notes and two source files were read in full through the GitHub API. **Polycam was checked only through two search summaries**, not by reading its pages, and its internals are not public. Nothing was run here. Related: [[references/drone-gps-free-sensing-explained]] (sensors and GPS-free methods), [[references/drone-vision-tracking-landscape]]; requirements, memory and Pi fit: [[references/drone-lingbot-map-requirements-memory-and-pi-fit]]; how it is trained: [[concepts/drone-3d-reconstruction-model-training-explained]].

## What He Y.'s work is

- **The model** is LingBot-Map 2.0 (Robbyant, the "Geometric Streaming Base Model"). It takes RGB frames in order and returns, for each frame, a camera-to-world pose, camera intrinsics, a depth map and a depth confidence. Scale is arbitrary. It reads 512 by 288 input (576 patches plus 5 special tokens per frame) and attends over a 64-frame sliding window held in a paged key-value cache; frames marked as keyframes stay in the cache. Code licence: CC BY-NC 4.0 (non-commercial). The stock code needs a BF16-capable CUDA GPU.
- **The PR** (`Robbyant/lingbot-map-v2` pull request 9, "Add an opt-in MI300X streaming profile", by alexhegit, open and unreviewed, no checks run) adds an opt-in path for one AMD Instinct MI300X (gfx942). It changes 24 files, +5,779 and -140.
- **The post** says this takes the model from about 25 to about 48 FPS and shows the Bund sequence (480 frames) with its point cloud and camera path.

## How the speed-up is made

1. A Triton paged-attention kernel that splits the cached pages into groups, computes partial softmax results in parallel and merges them, with a head-major cache layout.
2. Hand-patched GPU assembly that raises wave priority between the Q-times-K and probability-times-V matrix steps, checked by hashing the loaded code object.
3. HIP Graph replay of the whole per-frame pass, with page tables read from GPU memory.
4. One-frame encoder lookahead, so the next frame is encoded while the current one is reconstructed.
5. A fix for intermittent wrong poses under parallel replay: FP32 Triton matrix-vector kernels for the camera head's linear layers (the PR notes show non-finite intrinsics and one 153% depth error before it).

**Measured (author's numbers, none reproduced here):** 47.5 to 48.5 FPS over six cold-cache runs on Courthouse, University and Bund, counted from frame 80, with P95 frame time about 21 ms. Depth agrees with the author's own earlier fast replay to a maximum of 0.38%, with finite outputs throughout. **Not in the PR:** the 25 FPS baseline, or any accuracy comparison with the stock model on this GPU. It is pinned to PyTorch 2.10.0+rocm7.0, HIP 7.0.51831 and Triton 3.6.0.

## Compared with Polycam

| | LingBot-Map v2 / He Y. | Polycam |
|---|---|---|
| What it is | A research model plus an unmerged speed-up patch | A finished consumer app: capture, view, measure, export |
| Input | RGB frames only, in order | LiDAR mode: the phone's depth sensor (iPhone 12 Pro or later, iPad Pro from 2020). Photo mode: still photos from any iPhone or iPad since 2015 |
| Output | Per-frame pose, intrinsics, depth and confidence; point cloud built from them | Textured meshes, Gaussian splats, floor plans, measurements |
| Scale | Arbitrary | LiDAR mode uses a depth sensor, so real. Photo mode: not confirmed |
| Where it runs | One MI300X datacenter GPU | LiDAR, Space and Floorplan scans on the phone, offline. Photo mode, object mode, 360 captures and splats on Polycam's servers |
| Speed claim | About 48 FPS of model throughput | Real-time mesh while scanning in LiDAR mode; cloud wait in the other modes |
| Typical subject | Long trajectories (streets, campuses, driving) where drift is the test | Objects, rooms, buildings |
| Availability | GitHub, non-commercial licence | App store, free tier plus paid plans |

- **Streaming against batch.** LingBot-Map reconstructs as frames arrive. Polycam's photo and splat modes process a finished set of images.
- **Pose source (background, not from a fetched source).** LingBot-Map estimates pose from images alone. Polycam's LiDAR mode very likely leans on the phone's own motion tracking, which fuses the inertial sensor, camera and LiDAR.
- **Where they overlap.** A 2026 Polycam update adds AI depth from video (All3DP). Quick lower-resolution results run on the phone and the highest detail still goes to the servers. No model is named.
- **The sources disagree** on whether some Polycam modes are on-device or cloud; Polycam's own help page is the one to trust, and the on-device and cloud split should be confirmed there.

## What applies here

Camera-only pose and depth fits this build's one-camera rule in kind, but the model needs a datacenter-class GPU and the Pi 4 cannot run it, and the build's person-following does not need a map. It is background for the camera-only side of [[references/drone-gps-free-sensing-explained]], not a design input.

## Sources

| Source | Read |
|---|---|
| PR 9 text, file list, repository README, the PR's reproduction and validation notes, the paged-attention and priority source files | in full, through the GitHub API |
| LinkedIn post and PR screenshots | as images supplied by the owner |
| Polycam blog on LiDAR against photogrammetry, Polycam help page on processing without internet, All3DP on the AI-depth update | search summaries only |

## History

- 2026-12-10: page made on the owner's request to log the comparison.
