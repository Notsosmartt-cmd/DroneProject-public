---
title: >-
  SLAM on the Pi 4 for this drone: what SLAM is, what has been run on a Pi 4, how it could be used here, and how reliable it is
category: references
tags: [drone, slam, vio, orb-slam3, raspberry-pi-4, px4, gps-denied, position-estimate, research]
sources:
  - conversation:2026-12-10
  - https://arxiv.org/abs/2504.15305
  - https://ar5iv.labs.arxiv.org/html/2106.11857
  - https://discuss.ardupilot.org/t/a-small-vio-system-using-raspberry-pi-and-arducam-ov9281/103299
  - https://discuss.ardupilot.org/t/a-small-vio-system-using-openmv-ae3-and-raspberry-pi/145737
  - https://arxiv.org/html/2609.35482
  - https://ar5iv.labs.arxiv.org/html/2007.11898
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  SLAM builds a map while tracking where you are in it; on a Pi 4 it has run at about 10 Hz at 640 by 480 with ORB-SLAM3 (a 2025 drone paper whose navigation numbers are from simulation) and as VINS-Mono on an ArduPilot quad, but nothing shows it feeding PX4 at the 30 to 50 Hz it wants, with this camera, or in woods. Reliability for this setup is unmeasured; the nearest figures are 0.4 to 3% drift on good data and 0 to 12% failed runs under canopy with stereo cameras.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# SLAM on the Pi 4 for this drone

> Researched 2026-12-10. The evidence is mostly in [[references/drone-camera-position-vio-on-pi4-for-px4]] (a helper agent's reading of the VIO papers and forum reports); this page adds the explanation, one extra Pi 4 paper read from the PDF (text pulled out with a crude script, tables and figures not fully read), and the "how" and "how reliably" for this build. The plan's version is checkpoint 4 item 5 in `docs/STAGED_PLAN.md`; the position role is tied to [[references/drone-gps-for-boundary-only]]. Options and evidence, not a plan.

## What SLAM is

**Simultaneous localization and mapping:** working out where you are while building a map of where you are, from the same sensor stream. It is like exploring a dark house with a flashlight and a notepad. The usual steps: pick distinctive spots in each frame, match them between frames, solve for how the camera moved (with the IMU's help), turn the spots into 3D points (the map), and when you recognise a place you have seen before, pull the path and map together to remove accumulated drift (loop closure).

| Term | Meaning |
|---|---|
| Odometry | only the motion estimate; it drifts |
| Visual-inertial odometry (VIO) | camera plus IMU, usually keeping only a recent window of the map; lighter, no memory of far places |
| Full SLAM (for example ORB-SLAM3) | keeps the map and closes loops, so it can also relocalise after losing track; heavier |
| Lidar versions | FAST-LIO and others; the Purdue forest video's overlays name one ([[references/drone-purdue-forest-tracking-demo]]) |
| All the families | [[concepts/drone-slam-kinds-explained]] |
| LingBot-Map | does a similar job (poses and depth) with a neural network, on a datacenter GPU ([[references/drone-lingbot-map-v2-and-phone-scanning-apps]]) |

## What has been run on a Pi 4

| Report | Setup | Result |
|---|---|---|
| "Veg" quadcopter, arXiv 2504.15305 (Tyagi and Gaur, April 2025; read from the PDF) | Pi 4 (4 GB), an Arduino Nano as the flight controller (own LQR code, **not PX4**), an MPU-9250 IMU, a 5 MP Pi Camera v2 with a zoom lens, 640 by 480 at 10 FPS to **ORB-SLAM3 in monocular-inertial mode**, calibrated with Kalibr, ROS nodes, commands sent to the Arduino over a serial link | SLAM at about 10 Hz; its CPU table (marked estimated) gives ORB-SLAM3 25 to 30% and the object detector 20 to 25% at about 2 FPS, over 60% in all; the authors report a 0.1 to 0.2 s lag from camera-IMU fusion. **Its navigation numbers are from a simulated maze:** 13.2 m path, under 0.35 m average deviation, 5 of 5 trials, 1 to 2 relocalisations a run. I found no real-flight SLAM accuracy in the text read; the abstract says "real-world testing". It uses the sparse map for a 2D occupancy grid and path planning, and says it does no real-time obstacle avoidance |
| VINS-Mono, ArduPilot forum | Pi 4 8 GB, OV9281 global-shutter camera 640 by 400 at 20 fps, Kakute H7 controller | flown; about half the CPU, latency about 50 ms, **pose output limited to 10 Hz**; a user saw circular motions in loiter at 10 Hz; no drift figures |
| HybVIO | Pi 4, one core | 33 ms a frame (mono, reduced features), mean error 0.23 m on a standard dataset; recorded data only |
| Kimera-VIO on a Compute Module 5 | OpenMV AE3 global-shutter camera | flown in AltHold, "looks ok" |
| ORB-SLAM3 on a Pi 4 | an install guide exists; **no frame rate found** | |

Everything flown was ArduPilot or a custom controller. **No report shows a Pi 4 feeding PX4**, and PX4's docs want 30 to 50 Hz with a velocity estimate (corrected 2026-12-10: the v1.18.0 source accepts vision input down to 5 Hz, so 10 Hz is fused, though below the recommendation; [[references/drone-vio-with-the-ai-camera-shutter-imu-rate-and-px4-limits]]) ([[references/drone-gps-for-boundary-only]]).

## How it could be used here (inference)

1. **Position for control, in place of GPS:** a VIO or SLAM estimate sent to PX4 as `ODOMETRY` at 30 to 50 Hz with covariance and a reset counter. This is the only role that removes GPS from the control loop, and it is the hard one.
2. **Obstacle points:** the sparse map points as obstacles (option E in [[references/drone-monocular-obstacle-avoidance-for-this-build]]); weak at slow speed, and thin objects are unmappable.
3. **Return path and coverage:** a recorded path to retrace, and a record of what has been searched ([[references/drone-search-drones-with-and-without-gps]]). PX4's Return never retraces a flown path, so this would be node code.

For the person-following itself, none of this is needed; it matters for flight among trees and the boundary-only GPS idea.

## Fit on the Pi 4

- **CPU:** the person detector uses about 2.9 of the Pi's 4 cores unless it runs on the AI Camera's chip ([[references/drone-pi4-bench-metrics]], problem S6). The reports give: VINS-Mono "about half" the CPU at 640 by 400 and 20 fps (the post does not say half of what), HybVIO one core at about 30 fps in its reduced setting, and Veg's ORB-SLAM3 an estimated 25 to 30%. So a VIO fits only if the detector moves to the camera or runs slower; the Veg paper's own total passes 60% with detection at 2 FPS.
- **Rate gap:** the reports reach about 10 Hz; PX4 wants 30 to 50. Estimators can propagate with the IMU between camera frames (background knowledge), but no Pi 4 report shows it.
- **IMU feed:** the only IMU is the Pixhawk's, and MAVLink gave about 50 Hz where 200 was asked ([[references/drone-camera-position-vio-on-pi4-for-px4]]). The Veg drone read its IMU directly on the Pi.
- **Camera:** the AI Camera's shutter type and readout time are not documented in the sources read; every flown report used a global-shutter camera, except Veg's Camera v2.

## How reliable

- **Real-time on a Pi 4:** yes at low rates and resolution (10 Hz at 640 by 480 with ORB-SLAM3, 10 Hz output with VINS-Mono).
- **Accuracy:** unmeasured for this setup. Good systems on good data drift about 0.4 to 3% of distance and bad runs reach 6 to 11%; the plan's gate (under 1 m over 60 m, about 1.7%) is inside the good range. Under a canopy with **stereo** cameras the median error was 1.75 to 2.32 m.
- **Failure:** in the same under-canopy benchmark 0 to 12% of runs failed by method (Basalt and OKVIS2-X 0%, ORB-SLAM3 6%, OpenVINS 8%, Kimera-VIO 11%, SVO Pro 12%). Reported causes: lost tracking, scale divergence, featureless walls, a camera-IMU time offset of 0.17 s, moving foliage and a yaw turn.
- **Scale:** monocular scale comes from the IMU being excited and is poorly observable at constant velocity, which is how a slow follower flies.
- **Weakest links for this build:** woodland texture and moving leaves, the rolling-shutter camera, the IMU feed and rate, and the 10 Hz output.
- **Bottom line (inference):** possible in principle as a monitored, replaceable position source, not shown to work on PX4 with this hardware. It should not replace GPS in the loop until measured. Reliability is an open measurement, not a known figure.

## Order of tests, as options (inference)

1. **Software, on the Pi 4 itself, no camera needed:** run candidate VIO systems on public recorded datasets with the person detector running at the same time; record frame time, CPU, latency and error.
2. **Software, in simulation:** score drift on rendered fly-through clips with the exact camera path (the planned under-canopy renders) plus an IMU simulated from that path; Gazebo's plain-shape worlds have too little texture to test a camera tracker.
3. **Hardware, needs the camera and the owner:** the AI Camera's shutter and timing, the Pixhawk's IMU rate over the serial link, the carried walk against the GPS track (the plan's item), then flights.

## History

- 2026-12-10: page made on the owner's question "can SLAM be used here on the Pi, how, and how reliably".
