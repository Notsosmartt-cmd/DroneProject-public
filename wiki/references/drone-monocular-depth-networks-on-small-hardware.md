---
title: >-
  Monocular depth networks on small hardware: what runs on a Pi 4 and on the AI Camera's chip, how metric scale is obtained, and how they fail on trunks, branches and wires
category: references
tags: [drone, monocular-depth, obstacle-avoidance, raspberry-pi-4, imx500, depth-anything, forest, research]
sources:
  - conversation:2026-12-10
  - https://arxiv.org/abs/2105.08630
  - https://arxiv.org/abs/2211.04470
  - https://arxiv.org/abs/1903.03273
  - https://github.com/isl-org/MiDaS
  - https://github.com/DepthAnything/Depth-Anything-V2
  - https://github.com/raspberrypi/imx500-models
  - https://github.com/sony/model_optimization
  - https://arxiv.org/abs/2509.08159
  - https://arxiv.org/abs/2404.16831
  - https://arxiv.org/abs/2604.13722
  - https://arxiv.org/abs/2403.06621
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Only small purpose-built depth networks (1.5 to 3.4 MB, relative depth, not woodland data) are reported fast on a Pi 4; Depth Anything and metric networks have no Pi 4 figure and UniDepthV2 took about 7 s a frame. The AI Camera chip has about 8 MB and no depth model. Every monocular depth method reported misses or thickens twigs and wires, and synthetic-only trunk detection lost four fifths of its score on real images.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Monocular depth networks on small hardware

> Researched 2026-12-10 by a helper agent. Pages were fetched through a summarising tool, so none was read as raw text end to end ([F] = fetched, [S] = search summary only). Several PDFs did not extract. Where this fits: [[references/drone-monocular-obstacle-avoidance-for-this-build]]; the other cues (flow, geometry, learned policies) are on [[references/drone-monocular-obstacle-cues-flow-geometry-learned]]. Existing Pi 4 detector numbers: [[references/drone-pi4-bench-metrics]].

## What was measured on a Raspberry Pi 4

| Network | Result | Output and training |
|---|---|---|
| Mobile AI 2021 depth challenge winner [F] | 3.4 MB, 97 ms at 640 by 480, TFLite 2.5 (over 10 FPS) | scale-invariant score, so not shown to be metric; about 8.3K stereo-pair images "in the wild" |
| Mobile AI 2022 winners [F] | 1.5 MB at 37 ms (over 27 FPS); 2.9 MB at 46 ms; 1.0 MB at 54 ms | same setup and caveats; parameter counts not given |
| LiteDepth [S] | 1.4 MB, 27 FPS; input normalisation alone took 19 ms | |
| UniDepthV2 through ONNX [F abstract] | about 0.1 FPS (7 to 10 s a frame) next to a 10 FPS person detector on the same Pi; the 7 s figure is from a search snippet | metric, CC BY-NC |

**Not found on a Pi 4:** MiDaS, Depth Anything V1 or V2, Depth Pro, ZoeDepth, Metric3D or Lite-Mono. The Depth Anything V2 Small figures are all on other hardware: 96 inferences a second at 336 by 252 in INT8 on a Luxonis RVC4 [F]; 5 FPS (20 with TensorRT) on a Jetson AGX Orin [F]; 21.6 FPS on a Pi 5 with a Hailo-8L accelerator (vendor build, [F]), which this build does not have. FastDepth (1.34M parameters, indoor data) took 37 ms at 224 by 224 on a Jetson TX2's CPU [F].

**Licences:** Depth Anything V2 Small, MiDaS and Metric3D code are permissive (Apache-2.0, MIT, BSD-2); the larger Depth Anything models, UniDepth and Depth Pro are non-commercial or research-only [F, S]. Depth Pro and UniDepth predict their own camera intrinsics; Metric3D needs the true focal length.

## The AI Camera's chip (Sony IMX500)

- Models go through Sony's Model Compression Toolkit and converter, then a packaging step on the Pi; results arrive as tensors in each frame's metadata [F].
- **About 8 MB for the model and its activations** [F, Ultralytics page]: YOLO11n at 640 uses 7.17 of 8.00 MB; at 256 it uses 3.45 MB. Whether two networks fit at once: not found.
- The Raspberry Pi model zoo has detection, a 320 by 320 DeepLabv3Plus segmentation model, pose and classification, **and no depth model** [F]. Ultralytics lists segmentation and depth as unsupported in its own export path.
- **PicoSAM2**, a 1.3M-parameter segmentation model, ran in 14.3 ms on the IMX500 at 51.9% mIoU on COCO [F abstract]: the scale of model that fits. Timing for DeepLabv3Plus on the chip: not found. Ultralytics' own 58.8 ms for YOLO11n is carried over from other versions, not re-run [F].

## Getting metric scale from one image

- Metric networks carry their own scale but need intrinsics or a canonical camera.
- **Camera height and the ground plane** [S, F]: range to the point where an obstacle meets the floor. One 2026 robot network does exactly this and admits it only works for obstacles that touch the floor [F]; another scaled depth from ground-plane detection with 14.4 cm mean distance error in a 5 by 4 m lab with cardboard obstacles [F abstract].
- **Sparse visual-inertial points** [F, arXiv 2509.08159]: fit a monotonic curve from relative disparity (Depth Anything V2 Small, no fine-tuning) to metric using at least 10 tracked features a frame. Error 0.136 and 0.132 on indoor and sewer data, 0.264 on a simulated outdoor drone set; fails in open scenes with too few features; only two real flights, in a pillared tunnel.
- Scaling from a known object size: no paper found.

## Thin structures and woodland: where it fails

- A 2025 comparison of seven models on synthetic forest sets [F]: Metric3D drew the best trunk and branch edges but underestimated depth. Real forest was judged only qualitatively because its ground truth was not accurate enough. No speeds.
- A 2022 test on forest sequences [F]: branches and leaves came out too thick or merged.
- The 2024 monocular depth challenge [F]: for Depth Anything-based entries "trees and branches are not well recovered". A 2026 wire study found wire segmentation IoU 0.138, on synthetic data only [F].
- **Not found:** a trustworthy real-world benchmark of any metric network on real twigs or wires.

## Frame-to-frame behaviour

Per-frame depth chatters. The robot-network and sparse-fit papers feed it straight to a motion-primitive planner with no filtering or map and a 1 m safety radius in simulation [F]. Video Depth Anything cuts the jitter with a temporal loss but stays relative [F]. No small-drone project fusing monocular depth into a measured local map was found.

## Training on renders

- **Closest to this build** [F, MGTD, 2026]: a model trained on 53,521 Unreal Engine forest images lost 80.5% of its trunk-segmentation score on real images (AP 0.753 simulated to 0.147 real); real-label training with synthetic help lifted it from 0.396 to 0.429.
- A forest-inspection set [F, 2024] found pretraining on synthetic then fine-tuning on real gave small gains (about 0.6 to 0.9 IoU) over real-only; synthetic-only was not evaluated.
- **No source shows a small depth or trunk network trained only on renders and scored on real woodland with numbers.**

## What applies here (inference)

- A dense metric depth map from the Pi 4 is not supported by any source found. The measured Pi 4 results are for 1.5 to 3.4 MB relative-depth networks trained on other scenes.
- A brake needs "something is in the path within about 4 m", not a depth map, which points to the cues in [[references/drone-monocular-obstacle-cues-flow-geometry-learned]].
- If a network is trained on this project's renders, the evidence says to expect a large drop on real trees; the real score comes from carried and flown tests.

## History

- 2026-12-10: page made from the research session on boundary-only GPS and monocular obstacle sensing.
