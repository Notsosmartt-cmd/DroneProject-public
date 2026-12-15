---
title: >-
  Map of SLAM and odometry systems that use only a camera, or a camera plus an IMU: what each needs, how it works, its licence and activity, and which could fit one camera plus the Pixhawk's IMU on a Pi 4
category: concepts
tags: [drone, slam, vio, monocular, explainer, research]
sources:
  - conversation:2026-12-10
  - https://github.com/UZ-SLAMLab/ORB_SLAM3
  - https://github.com/JakobEngel/dso
  - https://github.com/uzh-rpg/rpg_svo_pro_open
  - https://github.com/tum-vision/lsd_slam
  - https://github.com/stella-cv/stella_vslam
  - https://github.com/princeton-vl/DROID-SLAM
  - https://github.com/princeton-vl/DPVO
  - https://github.com/rmurai0610/MASt3R-SLAM
  - https://github.com/HKUST-Aerial-Robotics/VINS-Mono
  - https://github.com/HKUST-Aerial-Robotics/VINS-Fusion
  - https://github.com/rpng/open_vins
  - https://github.com/ethz-asl/rovio
  - https://github.com/ethz-mrl/okvis2
  - https://github.com/VladyslavUsenko/basalt
  - https://github.com/MIT-SPARK/Kimera-VIO
  - https://github.com/SpectacularAI/HybVIO
  - https://github.com/KumarRobotics/msckf_vio
  - https://github.com/ucla-vision/xivo
  - https://github.com/ethz-asl/maplab
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Two tables. Camera only: ORB-SLAM3 (mono), DSO, LSD-SLAM, SVO, stella_vslam on a CPU; DROID-SLAM, DPVO, MASt3R-SLAM and LingBot-Map on a GPU. Camera plus IMU: VINS-Mono, VINS-Fusion, OpenVINS, ROVIO, OKVIS2, ORB-SLAM3 mono-inertial, SVO Pro, HybVIO, XIVO (one camera works) and Basalt, Kimera-VIO, MSCKF-VIO (need two cameras). Camera-only systems cannot know real scale; the one-camera-plus-IMU group is the one that fits this build.
provenance:
  extracted: 0.45
  inferred: 0.5
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Map: camera-only and camera-plus-IMU SLAM

> Written 2026-12-10. Stars, last push and licence were read from the GitHub API that day. How each system works, and which sensors it accepts, are from **background knowledge** of the papers and repositories, not re-read here; check a repository's README before relying on a detail. Pi 4 figures are only those already sourced in [[references/drone-camera-position-vio-on-pi4-for-px4]] and [[references/drone-slam-on-the-pi4-how-and-how-reliably]]. Nothing was downloaded or run. All the SLAM families: [[concepts/drone-slam-kinds-explained]].

**What the drone has for this:**
- The Pixhawk 6C Mini's IMUs, which can be streamed to the Pi over the serial link.
- The Pi 4.
- The AI Camera, once it arrives.

So the systems that matter are those that work with **one camera**, with or without an IMU. "Odometry" (VO, VIO) means tracking only, with no loop closure. "SLAM" adds a map and can correct drift when it sees a place again.

## Camera only

A single camera cannot measure real scale: the result is right in shape but in unknown units, and the scale drifts. It also loses tracking in fast turns and blur.

### Runs on a CPU

| System | Kind | How it works | Licence, stars, last push | Notes for this build |
|---|---|---|---|---|
| **ORB-SLAM3** (mono mode) | SLAM | matches ORB corner features, bundle adjustment, loop closure with a feature vocabulary | GPL-3.0; 9.3k; 2024-07 | the best-known baseline; also has mono-inertial mode (below); reported near 10 Hz on a Pi 4 |
| **DSO** (Direct Sparse Odometry) | VO | aligns pixel brightness directly on a sparse set of points, with photometric calibration | GPL-3.0; 2.5k; 2024-02 | accurate on global-shutter cameras; sensitive to rolling shutter and exposure changes |
| LSD-SLAM | SLAM | direct, semi-dense (edges and texture) | GPL-3.0; 2.7k; 2023-03 | older; superseded by DSO |
| **SVO / SVO Pro** | VO, optional SLAM | semi-direct: direct alignment for speed, features for the map | GPL-3.0; 2.2k (SVO, 2019) and 1.6k (SVO Pro, 2024-01) | built for small drone computers; SVO Pro adds IMU and loop closure |
| stella_vslam (OpenVSLAM fork) | SLAM | feature-based like ORB-SLAM; mono, stereo, depth, fisheye and 360° cameras; no IMU | licence not stated on GitHub; 1.3k; 2026-08 | actively maintained; saves and reloads maps |

### Needs a GPU (does not fit the Pi)

| System | Kind | How it works | Licence, stars, last push |
|---|---|---|---|
| DROID-SLAM | SLAM | learned optical flow plus differentiable bundle adjustment | BSD-3-Clause; 2.7k; 2025-05 |
| DPVO | VO or SLAM | learned tracking of image patches; lighter than DROID-SLAM | MIT; 1.2k; 2026-09 |
| MASt3R-SLAM | dense SLAM | a 3D-reconstruction network as a prior, plus SLAM back end | licence not stated on GitHub; 3.3k; 2025-11 |
| LingBot-Map v1 and 2.0 | streaming reconstruction | one network outputs pose and depth per frame from a memory of past frames | v1 Apache-2.0, 2.0 non-commercial; ran here at 4 to 6 FPS on the RTX 5060 Ti (findings 103 and 104) |

## Camera plus IMU (visual-inertial)

The IMU gives real scale, predicts motion between frames and bridges fast turns. It needs:
- **Calibration:** the camera's lens, the camera-to-IMU offset and rotation, and the time offset between them.
- **IMU rate:** usually about 200 Hz.

### Works with one camera

| System | Kind | How it works | Licence, stars, last push | Notes for this build |
|---|---|---|---|---|
| **VINS-Mono** | VIO plus loop closure | sliding-window optimisation of feature tracks and pre-integrated IMU | GPL-3.0; 6.1k; 2024-08 | the classic drone VIO; flown with PX4 in several write-ups; near 10 Hz on a Pi 4 at reduced settings |
| **VINS-Fusion** | VIO plus loop closure, optional GPS | VINS-Mono extended to stereo and GPS fusion | GPL-3.0; 4.8k; 2024-05 | mono plus IMU works; the more maintained of the two |
| **OpenVINS** | VIO (filter) | MSCKF Kalman filter, with online calibration of the camera-IMU offset and time | GPL-3.0; 3.2k; 2025-11 | light on computing and well documented; online calibration suits a camera mount that is not precisely measured |
| **ROVIO** | VIO (filter) | Kalman filter on image patches (direct) | licence not stated on GitHub; 1.3k; 2026-09 | very light; made for drones; used in PX4 write-ups |
| OKVIS2 | VI-SLAM | keyframe optimisation with loop closure | licence not stated on GitHub; 251; 2026-12 (OKVIS 1: 1.4k, 2021) | mono or stereo |
| **ORB-SLAM3** (mono-inertial) | VI-SLAM | ORB-SLAM3 with IMU pre-integration | GPL-3.0; 9.3k; 2024-07 | accurate, loop closure and multi-map; heavier than the filters |
| SVO Pro (mono-inertial) | VIO, optional SLAM | semi-direct with IMU | GPL-3.0; 1.6k; 2024-01 | fast |
| HybVIO | VIO plus SLAM | filter front end plus a light map; made for phones | GPL-3.0; 557; 2022-05 | reported efficient on low-power hardware |
| XIVO | VIO (filter) | filter-based, research code | licence not stated on GitHub; 891; 2023-02 | mono plus IMU |

### Needs two cameras (outside the one-camera build)

| System | Licence, stars, last push |
|---|---|
| Basalt | BSD-3-Clause; 1.1k; 2026-03 |
| Kimera-VIO (adds a 3D mesh) | BSD-2-Clause; 1.9k; 2026-08 |
| MSCKF-VIO (KumarRobotics, for fast flight) | licence not stated on GitHub; 2.0k; 2023-11 |

maplab (Apache-2.0; 2.9k; 2024-05) is a mapping framework built round ROVIO's odometry, for merging maps across sessions.

## What follows for this build (inference)

- **Camera only (ORB-SLAM3 mono, DSO, SVO):** runs on the Pi, but the position has no real scale and drifts. That is useless for PX4's position hold unless something else, such as the barometer or GPS, fixes the scale.
- **One camera plus IMU: the group that fits.** The order to try them in, **revised later on 2026-12-10** once the AI Camera's rolling shutter was confirmed ([[references/drone-vio-with-the-ai-camera-shutter-imu-rate-and-px4-limits]]):
  - **VINS-Mono first:** the only one of ten checked that both models a rolling shutter and estimates the camera-IMU time offset while running.
  - **OpenVINS:** light filter that estimates the time offset, but has no rolling-shutter model.
  - **ORB-SLAM3 mono-inertial** and **ROVIO:** neither handles a rolling shutter or a time offset, by their documents.
  - Every report found of VIO on a Pi rolling-shutter camera failed, so the design in [[projects/drone/plan/gps-fence-only-design]] does not depend on a full VIO position.
- **Not measured on this build yet:**
  - whether the Pixhawk streams its IMU fast enough (reports show about 50 Hz where 200 Hz is wanted);
  - the AI Camera's rolling shutter;
  - whether the Pi keeps up while the person detector runs.

  The steps are in [[projects/drone/plan/slam-proposal]].
- Most of these are GPL-3.0, which matters only if the code is ever distributed with the node. It does not matter for local use.

## History

- 2026-12-10: page made on the owner's request to map camera-only and camera-plus-IMU SLAM.
