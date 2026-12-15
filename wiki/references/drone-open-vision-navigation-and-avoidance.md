---
title: >-
  Open code for camera-based navigation on small drones: VIO-to-PX4 bridges, camera optical flow, monocular obstacle avoidance and forest datasets (checked 2026-12-10)
category: references
tags: [drone, vio, optical-flow, obstacle-avoidance, forest, px4, github, research]
sources:
  - conversation:2026-12-10
  - "local: PX4 v1.18.0 source, src/modules/ekf2/EKF/aid_sources/optical_flow/optical_flow_control.cpp"
  - https://github.com/CopterExpress/clover
  - https://github.com/paparazzi/paparazzi
  - https://github.com/chobitsfan/VINS-Mono
  - https://github.com/thien94/vision_to_mavros
  - https://github.com/ZJU-FAST-Lab/Fast-Drone-250
  - https://github.com/bandofpv/VSLAM-UAV
  - https://github.com/johnhoanggggg/autonomous_drone_px4_vio
  - https://github.com/mzahana/roboeye
  - https://github.com/NVIDIA-AI-IOT/redtail
  - https://github.com/gengshan-y/expansion
  - https://github.com/prgumd/GapFlyt
  - https://github.com/castacks/tartanair_tools
  - https://github.com/ethz-asl/forest_gen
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  No 2024 to 2026 project flies PX4 on monocular VIO from a Pi; every Pi VIO build with a stated camera uses a global-shutter OV9281. The nearest code to the ground-flow idea is COEX Clover's Pi-camera optical-flow node (MIT, downward camera into PX4) and Paparazzi's flow module (gyro derotation and time-to-contact, GPL-2.0). PX4 v1.18 can start flow fusion without a rangefinder, but its flow model expects a downward sensor.
provenance:
  extracted: 0.75
  inferred: 0.2
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Open code for camera-based navigation on small drones

> Checked 2026-12-10 by a helper agent from READMEs and the GitHub API; I spot-checked the main ones and read PX4's optical-flow fusion in the installed v1.18.0 source. Nothing was run. Systems already logged elsewhere (VINS, OpenVINS, ORB-SLAM3, MonoNav, DroNet and others) are not repeated: [[concepts/drone-slam-camera-only-and-camera-imu-map]], [[references/drone-monocular-obstacle-staging-list]], [[references/drone-ground-plane-velocity-prior-work]]. Related: [[references/drone-open-autonomy-frameworks-planners-simulators]], [[references/drone-open-person-detection-from-drones]].

**The main finding:** no 2024 to 2026 project was found flying PX4 on monocular VIO from a Pi 4 or 5 with a flight result. Every Pi VIO build that names its camera uses a global-shutter OV9281; none uses a rolling-shutter camera like the AI Camera.

## Bridges from VIO or SLAM to the autopilot

| Repo | What it is | Stack, computer | Stars, last push, licence | For this build |
|---|---|---|---|---|
| **chobitsfan/VINS-Mono** (`fcu_imu` branch) with `mavlink-udp-proxy` | VINS-Mono changed to use the **flight controller's IMU** over MAVLink | Pi 4 8 GB, OV9281 global shutter, ArduPilot | 6, 2023-09, GPL-3.0 | the one flown monocular VIO on a Pi 4 found: loiter and waypoints, about 50 ms latency, about half the Pi's CPU. Needs porting to PX4's `ODOMETRY` |
| thien94/vision_to_mavros | turns tracking-camera, tag or SLAM poses into MAVLink | ROS 1, Python, ArduPilot | 296, 2022-10, GPL-3.0 | a pattern for the frame changes |
| Zhefan-Xu/VINS-PX4 | "modified VINS-Mono/Fusion compatible with PX4" | no README | 18, 2023-09, none | code reference |
| ZJU-FAST-Lab/Fast-Drone-250 | a 250 mm build: PX4, MAVROS, VINS, a planner | RealSense depth camera, PX4 1.11 | 2,609, 2022-11, none | a full PX4 VIO course at this frame size, but stereo depth |
| bandofpv/VSLAM-UAV | NVIDIA visual SLAM to PX4 1.15.4 | Jetson Orin Nano, RealSense | 120, 2025-07, MIT | setup steps for PX4 external vision |
| johnhoanggggg/autonomous_drone_px4_vio | Pi 5, PX4 1.17, stereo VIO from an OAK-D Lite | over PX4's DDS link | 0, 2026-10, none | flown indoors: 2 to 3 cm against motion capture, height drift about 15 cm a minute; stereo, not mono. A worked example of the frame change into PX4 |
| mzahana/roboeye | OpenVINS on a Pi 4 4 GB with an OV9281 and its own IMU | ROS 1 and 2 | 19, 2025-10, MIT | its README says the ROS 2 version diverges; no flight |
| gamolin8v/drone-vio-bridge | a Pi 5 VIO bridge in Python | ArduPilot, iNav, Betaflight | 0, 2026-11, MIT | not PX4 |

## Velocity from an ordinary camera

| Repo | What it is | Stars, last push, licence | For this build |
|---|---|---|---|
| **CopterExpress/clover**, `optical_flow.cpp` | phase correlation on a crop of the **downward** Pi camera image, sent to PX4 as optical flow | 697, 2026-11, MIT | the nearest code to the ground-flow idea. It sends no distance and no gyro, so PX4 removes the turning and must get height elsewhere |
| **paparazzi**, `modules/computer_vision/opticflow` | corner tracking or edge flow, gyro derotation on by default, divergence and time-to-contact, height from sonar | 1,729, 2026-12, GPL-2.0 | a reference for both the ground-flow velocity and braking from the picture's expansion, in embedded C |
| intel-aero/aero-optical-flow | companion-computer flow into PX4 | 8, 2023-01, BSD-3, archived | needs a lidar; its README warns a wide lens fails on low-texture floors |

**PX4 v1.18 source, read for this page:** flow fusion can start without a range sensor. It resets its ground-height estimate to `EKF2_MIN_RNG` and then estimates terrain as it goes (`optical_flow_control.cpp`, `resetFlowFusion`). But the flow model assumes a sensor looking down along the body's vertical axis. A forward camera tilted 25 degrees would first have to be turned, in software, into the flow a downward camera would see. Sending velocity in `ODOMETRY`, as the ground-flow proposal does, avoids that and lets the node use its own height (inference).

## Monocular obstacle avoidance and collision prediction

| Repo | What it is | Stars, last push, licence | For this build |
|---|---|---|---|
| NVIDIA-AI-IOT/redtail | TrailNet, a network that follows forest trails; PX4 through MAVROS | 1,053, 2020-11, BSD-3 | flown in forests; Jetson only |
| gengshan-y/expansion | optical expansion to time-to-collision (2020) | 181, 2023-07, MIT | a braking cue; not real-time on a Pi (inference) |
| prgumd/GapFlyt | finds gaps from monocular flow for quadrotor flight | 39, 2020-05, BSD-3 | a flow-based way to pick a gap |
| prgumd/TTCDist | distance from time-to-contact | 13, 2022-09, MIT | algorithm reference |
| uzh-rpg/agile_autonomy | learning high-speed flight in the wild (forests) | 818, 2023-01, GPL-3.0 | uses depth input, not monocular |
| ntnu-arl/ORACLE | learned collision prediction | 86, 2024-07, BSD-3 | depth camera |
| xie9187/Monocular-Obstacle-Avoidance; mw9385/Collision-avoidance | monocular depth to reinforcement learning | 159 / 45 | ground robot or simulation only |

No public code was found for "Learning to fly by crashing", a 2024 monocular flow policy flown at up to 6 m/s (arXiv 2411.04413), or a 2025 relative-depth method rescaled by VIO at 15 Hz onboard (arXiv 2509.08159).

## Forest simulation and datasets

| Item | What | Licence | For this build |
|---|---|---|---|
| TartanAir (tools and the newer package) | simulated scenes with depth truth, including season forests | code BSD-3 and MIT; data CC BY 4.0 | forest scenes with depth to score braking cues offline |
| Mid-Air | simulated low-altitude drone flights with depth | **CC BY-NC-SA 4.0** (search result) | non-commercial only |
| IDSIA forest trails | about 14 GB of trail images | CC BY 4.0 | trail labels, no depth (inference) |
| Forest3D | forest worlds for Gazebo Harmonic from Blender assets | **AGPL-3.0** | fits the project's Gazebo |
| ethz-asl/forest_gen | random trunk layouts as Gazebo worlds | BSD-2, archived | simple trunk courses |

## What applies here (inference)

1. **Clover's flow node and Paparazzi's flow module** are the code to read before writing the ground-flow velocity ([[projects/drone/plan/ground-flow-velocity-proposal]]): one shows the Pi-camera-to-PX4 path, the other derotation and time-to-contact.
2. **chobitsfan's Pi 4 VINS-Mono** is the VIO candidate's starting point. It already reads the flight controller's IMU over MAVLink; it would need porting to PX4 and was flown only with a global-shutter camera.
3. **The Pi 5 PX4 project** shows the frame change into PX4's vision input.
4. **TartanAir's forests (CC BY 4.0)** give depth truth for scoring braking cues offline; Mid-Air is non-commercial.
5. **Rolling shutter stays the open risk:** no public build was found that worked with one.

## History

- 2026-12-10: page made on the owner's request for a wider search.
