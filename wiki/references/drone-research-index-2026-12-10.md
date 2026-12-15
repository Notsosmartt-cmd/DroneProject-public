---
title: >-
  Research notes of 2026-12-10: GPS-free flight, obstacles and position from one camera, follow-me projects and 3D reconstruction models (index)
category: references
tags: [drone, research, index, gps-denied, obstacle-avoidance, slam, lingbot-map, follow-me]
sources:
  - conversation:2026-12-10
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  One place that lists the research pages written on 2026-12-10, grouped by question: what Virginia Tech and Purdue do without GPS, using GPS for the boundary only, seeing obstacles and getting position from one camera, open follow-me projects against this node, and the LingBot-Map models.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Research notes of 2026-12-10 (index)

Back to the [[projects/drone/drone-project-overview|project hub]]. Each page says which of its sources were read in full and which only as search summaries; nothing here was flown or run on the drone.

## GPS-free flight and detecting drones

| Page | What it covers |
|---|---|
| [[references/drone-vt-purdue-research-2026]] | Entry page: what Virginia Tech and Purdue published, the answer on GPS-free detection, every sensor named. Detail: [[references/drone-vt-counter-uas-center]], [[references/drone-vt-navigation-and-detection-projects]], [[references/drone-purdue-facilities-and-tsunomi]], [[references/drone-purdue-forest-tracking-demo]] |
| [[references/drone-gps-free-sensing-explained]] | Each sensor in plain terms (IMU, lidar, odometry, magnetic, radio, radar, camera, microphones) and whether it needs GPS |
| [[references/drone-search-drones-with-and-without-gps]] | How search drones work, with and without GPS (background, no fetched sources) |
| [[references/drone-wifi-sensing-for-floor-distance]] | Why Wi-Fi sensing on the Pi 4 does not give a height above ground |

## GPS for the boundary only, and position from one camera

| Page | What it covers |
|---|---|
| [[references/drone-gps-for-boundary-only]] | What PX4 v1.18 needs for a raw-GPS fence with camera position for control, what is untested, the chat excerpt's proposals assessed |
| [[references/drone-camera-position-vio-on-pi4-for-px4]] | Visual-inertial odometry on a Pi 4 feeding PX4: what ran, IMU and camera problems, drift and failure figures |
| [[references/drone-slam-on-the-pi4-how-and-how-reliably]] | What SLAM is, what has run on a Pi 4, how it could be used here, how reliable it is |
| [[concepts/drone-slam-kinds-explained]] | The kinds of SLAM by sensor and by method, and which fit one camera on a Pi 4 |
| [[concepts/drone-slam-camera-only-and-camera-imu-map]] | Map of camera-only and camera-plus-IMU SLAM systems, with licences, activity and fit |
| [[references/drone-vio-with-the-ai-camera-shutter-imu-rate-and-px4-limits]] | The AI Camera's rolling shutter, which VIO systems handle it, failed Pi attempts, and PX4's IMU-rate and vision-input limits from the source |
| [[references/drone-route-repeat-tags-and-place-recognition-without-gps]] | Teach-and-repeat, printed tags, place recognition and dead reckoning as lighter ways to hold a route |
| [[projects/drone/plan/ground-flow-velocity-proposal]] | Proposal and eight tests for a velocity from tracked ground points, the gyro, height and tilt |
| [[references/drone-ground-plane-velocity-prior-work]] | Prior work behind it: cars' scale from camera height, drone flow velocity, obstacles from ground misfits, error sources |
| [[references/drone-open-autonomy-frameworks-planners-simulators]] | Open autonomy frameworks, Pi-based PX4 drones, coverage planners and simulators |
| [[references/drone-open-person-detection-from-drones]] | Open datasets, detectors, trackers and AI Camera models for finding people from drones |
| [[references/drone-open-vision-navigation-and-avoidance]] | Open VIO-to-PX4 bridges, camera optical flow, monocular avoidance and forest datasets |
| [[references/drone-first-three-capabilities-needs-and-techniques]] | Follow, house patrol, patrol-and-find: what each still needs and the techniques each uses |
| [[references/drone-roadmap-feasibility-assessment]] | How feasible each checkpoint looks on the evidence so far (an assessment, not the status) |
| [[projects/drone/plan/gps-fence-only-design]] | The proposed design: camera velocity into PX4, dead reckoning with drift accepted inside a raw-GPS soft boundary, one shared tracker; the two velocity candidates in detail |
| [[projects/drone/plan/slam-proposal]] | The proposal (not agreed): four software steps and a hardware list for camera-and-IMU position |

## Seeing obstacles from one camera

| Page | What it covers |
|---|---|
| [[references/drone-monocular-obstacle-avoidance-for-this-build]] | The options, what each can and cannot do, what to try first, the interface in the node |
| [[references/drone-monocular-depth-networks-on-small-hardware]] | Depth networks on a Pi 4 and the AI Camera's chip, scale, thin-structure failures, training on renders |
| [[references/drone-monocular-obstacle-cues-flow-geometry-learned]] | Optical flow, learned avoidance, woodland work, geometry cues, braking logic, why twigs are missed |
| [[references/drone-monocular-obstacle-staging-list]] | What is written up, what is not staged, and the code, models and tools to stage later (links checked) |

## Open follow-me projects

| Page | What it covers |
|---|---|
| [[references/drone-open-source-follow-me-projects]] | What exists on GitHub (PixEagle, Autonomous-UAV and others) and the flight stacks' own follow modes |
| [[references/drone-pixeagle-and-autonomous-uav-vs-our-node]] | A code-level comparison with the node: identity, distance control, lost target, safety, tests, evidence |

## 3D reconstruction models (LingBot-Map)

| Page | What it covers |
|---|---|
| [[references/drone-lingbot-map-v2-and-phone-scanning-apps]] | What the MI300X speed-up pull request is, and how the model differs from phone scanning apps |
| [[references/drone-lingbot-map-requirements-memory-and-pi-fit]] | Requirements, memory, 1.16B parameters, and why it does not fit a Pi 4 |
| [[references/drone-lingbot-map-models-ports-and-local-testing]] | What each checkpoint is, the GGML (CPU, CUDA, Vulkan), MLX and quantised ports, quality figures, testing on this PC |
| [[concepts/drone-3d-reconstruction-model-training-explained]] | How such a model is trained |
| [[references/drone-lingbot-map-v1-model]] | v1 model page: all links, the three checkpoints, assets and videos, local copies, the local test |
| [[references/drone-lingbot-map-v2-model]] | 2.0 model page: all links, the checkpoint, the six example scenes and demo video, local copies, the local test |
| [[projects/drone/findings/finding-103-lingbot-map-2-0-base-streaming-ran]], [[projects/drone/findings/finding-104-lingbot-map-v1-balanced-ran-the]] | The local runs on the RTX 5060 Ti (2.0: 6.1 FPS steady, 10.3 GB; v1 balanced: 4.3 FPS, 13.7 GB; two runs failed in FlashInfer's kernel build) |

## History

- 2026-12-10: index made so the hub's Map stays short.
