---
title: >-
  Monocular obstacle sensing: what is already written up here, what is not staged, and the code, models and data to stage later (links checked 2026-12-10, nothing downloaded)
category: references
tags: [drone, obstacle-avoidance, monocular, staging, depth, optical-flow, imx500, research]
sources:
  - conversation:2026-12-10
  - https://github.com/DepthAnything/Depth-Anything-V2
  - https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf
  - https://github.com/isl-org/MiDaS
  - https://github.com/dwofk/fast-depth
  - https://github.com/noahzn/Lite-Mono
  - https://github.com/raspberrypi/imx500-models
  - https://github.com/SonySemiconductorSolutions/mct-model-optimization
  - https://github.com/pbonazzi/picosam3
  - https://github.com/tudelft/nanoflownet
  - https://github.com/pearwpi/EdgeFlowNet
  - https://github.com/natesimon/MonoNav
  - https://github.com/uzh-rpg/rpg_public_dronet
  - https://github.com/pulp-platform/pulp-dronet
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  The research on seeing obstacles with one camera is already in four pages; nothing is staged (no code, models or data downloaded). This page lists what a later staging would gather, each with a checked link, licence and why: small depth networks, the AI Camera's model tools and a segmentation model that fits its chip, optical-flow and learned-avoidance code, and the order to stage them in.
provenance:
  extracted: 0.55
  inferred: 0.4
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Monocular obstacle sensing: what exists here and what to stage later

> Written 2026-12-10. Repository and model links were checked through the GitHub and Hugging Face APIs that day (stars, last push, licence); **nothing was downloaded, installed or run**. Staging means preparing only; running waits for the owner's word. Index: [[references/drone-research-index-2026-12-10]].

## Already written up here

| Page | What it holds |
|---|---|
| [[references/drone-monocular-obstacle-avoidance-for-this-build]] | the options for this build, what each can and cannot do, the stopping arithmetic, the swappable interface in the node, what to try first |
| [[references/drone-monocular-depth-networks-on-small-hardware]] | depth networks measured on a Pi 4 and the AI Camera's chip limits; failure on twigs; training on renders |
| [[references/drone-monocular-obstacle-cues-flow-geometry-learned]] | optical flow and looming, learned avoidance, woodland flights, geometry cues, braking logic, why twigs are missed |
| [[references/drone-gps-for-boundary-only]] | PX4's collision prevention does not act on Offboard setpoints, so braking lives in the node |

**Nothing is staged:** no obstacle code in the node, no models or data downloaded, no test scripts. The roadmap's own steps are checkpoint 4 item 4 and checkpoint 5 in `docs/STAGED_PLAN.md`; the under-canopy renders they score on are a planned data version that needs the owner's agreement.

## What a later staging would gather

| Item | Link | Licence, size, last push | Why |
|---|---|---|---|
| **Depth Anything V2 Small** | `https://github.com/DepthAnything/Depth-Anything-V2`; weights `https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf` | Apache-2.0 (Small only; larger ones are non-commercial); 24.8M parameters; code pushed 2026-03 | the reference small relative-depth network; no Pi 4 figure exists, so it would be the first thing to time |
| MiDaS (small variants) | `https://github.com/isl-org/MiDaS` | MIT; pushed 2024-08 | an older small depth baseline with TFLite and ONNX paths |
| FastDepth | `https://github.com/dwofk/fast-depth` | MIT; 1.34M parameters; pushed 2022-12 | tiny, made for embedded boards; indoor training |
| Lite-Mono | `https://github.com/noahzn/Lite-Mono` | MIT; 3.1M parameters; pushed 2023-12 | small self-supervised depth; could be retrained on renders |
| **AI Camera model zoo** | `https://github.com/raspberrypi/imx500-models` | no licence field on GitHub; pushed 2025-07 | the chip's ready models, including a 320 by 320 segmentation model |
| **Sony Model Compression Toolkit** | `https://github.com/SonySemiconductorSolutions/mct-model-optimization` | Apache-2.0; pushed 2026-12 | the step that turns a model into one the AI Camera's chip can run |
| PicoSAM2 and PicoSAM3 | `https://github.com/pbonazzi/picosam3` | Apache-2.0; pushed 2026-10 | segmentation models that already run on the IMX500 chip (about 14 ms reported) |
| NanoFlowNet | `https://github.com/tudelft/nanoflownet` | MIT; pushed 2023-09 | tiny dense optical flow made for a nano drone |
| EdgeFlowNet | `https://github.com/pearwpi/EdgeFlowNet` | MIT; pushed 2024-11 | small dense flow flown on a 210 mm quad |
| MonoNav | `https://github.com/natesimon/MonoNav` | MIT; pushed 2024-02 | a whole pipeline: monocular depth, a fused 3D map, motion primitives (ran on a desktop GPU) |
| DroNet | `https://github.com/uzh-rpg/rpg_public_dronet` | MIT; pushed 2019-06 | steering and collision probability from one image |
| PULP-DroNet | `https://github.com/pulp-platform/pulp-dronet` | Apache-2.0; pushed 2025-07 | the nano-drone version, with its braking rule |
| OpenCV (already installed in the project) | Lucas-Kanade tracking | BSD | the no-training looming cue, no download needed |

## The order to stage them in (inference, matching the options page)

1. **No download needed:** the interface in the node and a truth-depth producer from Gazebo (the plan already describes it), and a looming test with OpenCV's tracker.
2. **Pi timing kit (downloads only):** Depth Anything V2 Small and one tiny network (FastDepth or Lite-Mono) exported for the Pi's runtimes (NCNN or ONNX Runtime), with a script that times them at 256 to 320 pixels **while the person detector runs**. No run until the owner says.
3. **AI Camera kit:** the model zoo's segmentation model, PicoSAM, and Sony's compression toolkit, ready for when the camera arrives (problem H5).
4. **Flow kit:** NanoFlowNet or EdgeFlowNet code, for a later comparison with OpenCV's tracker.

## Not covered

Datasets for scoring (the planned under-canopy renders are the intended set; public forest sets such as TartanAir's forest scenes or Mid-Air were not checked here), and any timing on this PC or the Pi.

## History

- 2026-12-10: page made on the owner's question whether anything on monocular obstacle sensing is compiled or staged.
