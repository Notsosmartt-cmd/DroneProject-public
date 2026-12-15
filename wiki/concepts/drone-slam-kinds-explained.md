---
title: >-
  The kinds of SLAM: by sensor (camera, camera with IMU, depth camera, lidar, others), by method (features, direct, filters, graphs, dense, learned), and which fit this build
category: concepts
tags: [drone, slam, vio, lidar, explainer]
sources:
  - conversation:2026-12-10
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  A map of SLAM families: visual (feature-based, direct, semi-direct), visual-inertial (filter or optimisation), stereo and depth-camera, lidar, dense and neural-map, learned feed-forward, event-camera and radio or radar; how each works in a sentence, what it needs, and that only the light visual-inertial kind fits one camera on a Pi 4.
provenance:
  extracted: 0.2
  inferred: 0.75
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# The kinds of SLAM

> Written 2026-12-10 from **background knowledge**; the named systems are well known, and the Pi 4 and drone figures come from the linked research pages, not from here. What SLAM is, and what has run on a Pi 4: [[references/drone-slam-on-the-pi4-how-and-how-reliably]]. The proposal for this build: [[projects/drone/plan/slam-proposal]].

SLAM always does two things at once: track where the sensor is and build a map of what it sees. The families differ in **what sensor** they use and **how** they turn measurements into position.

## By sensor

| Family | Sensor | How it works, in a sentence | Examples | Fit for this build |
|---|---|---|---|---|
| Monocular visual | one camera | tracks image points (or pixel brightness) between frames and solves for the motion; scale is unknown | ORB-SLAM (mono), DSO, SVO, LSD-SLAM | possible, but scale drifts without an IMU |
| **Visual-inertial (VIO, VI-SLAM)** | one or more cameras plus an IMU | the IMU predicts fast motion and gives metric scale; the camera corrects the IMU's drift | VINS-Mono and VINS-Fusion, OpenVINS, ROVIO, OKVIS, Basalt, ORB-SLAM3 (mono-inertial), Kimera, HybVIO | **the one that fits**: one camera plus the Pixhawk's IMU; ran on a Pi 4 at about 10 Hz ([[references/drone-camera-position-vio-on-pi4-for-px4]]) |
| Stereo visual | two cameras a known distance apart | depth comes from the two views directly, so scale is known at once | ORB-SLAM (stereo), Basalt, Stereo DSO | needs a second camera (outside the sensor rule) |
| Depth camera (RGB-D) | colour plus a depth sensor | each frame already has depth; the frames are aligned and fused into a dense map | RTAB-Map, KinectFusion, ElasticFusion | needs a depth camera (outside the rule) |
| Lidar | a laser scanner | scans are matched to each other or to a map; with an IMU, very robust in the dark and in clutter | LOAM, LIO-SAM, FAST-LIO2, FAST-LIVO2 (with a camera too); 2D lidar for ground robots: GMapping, Cartographer | what the Purdue forest video's overlays name; needs a lidar (outside the rule) |
| Event camera | a camera that reports brightness changes per pixel | very fast, no motion blur, works in high contrast | event-based VIO research systems | a special sensor |
| Radio, radar, sonar | ultra-wideband beacons, radar, sound | ranges to beacons or echoes; sonar SLAM underwater | UWB-aided navigation, radar odometry | needs added hardware ([[references/drone-wifi-sensing-for-floor-distance]] for why Wi-Fi does not do this) |

The camera-only and camera-plus-IMU systems, one by one: [[concepts/drone-slam-camera-only-and-camera-imu-map]].

## VIO versus full SLAM (background, 2026-12-10)

Camera-plus-IMU names the **sensors**; VIO versus full SLAM names **how much the system remembers**. Both can use the same camera and IMU.

- **VIO (visual-inertial odometry):** keeps only the last few frames, or a short sliding window, plus the IMU. It works out how far the camera moved since a moment ago and adds that up. Errors add up too, so it drifts, and it never corrects old mistakes. It is light and steady in speed, and it gives the smooth, fast position a flight controller wants. Examples: OpenVINS, ROVIO, VINS-Mono with its loop closure off.
- **Full SLAM:** VIO, the front end, plus a lasting map and three more parts:
  1. **Place recognition:** each keyframe is summarised, for example as a bag of image features. When a new frame looks like an old one, the system has found a loop.
  2. **Loop closure:** the loop adds a constraint saying "I am back where I was", and a pose-graph or bundle-adjustment solve spreads the accumulated error back along the whole path. The drift is removed, not just slowed.
  3. **Relocalisation and map reuse:** after tracking is lost it can find itself again in the map, and a saved map can be loaded on the next flight.

  Costs: more memory as the map grows, bursts of computing when a loop closes, and a sudden jump in the position when it does, which a flight controller has to absorb. A wrong loop match can bend the whole map.

- **So is camera-plus-IMU a type of SLAM?** Camera-plus-IMU is a sensor set. VIO is usually counted as a SLAM-family method without the "map and loop" part, and visual-inertial SLAM (VI-SLAM) is the full version. ORB-SLAM3 mono-inertial, VINS-Mono with loop closure, OKVIS2 and Basalt's mapping are VI-SLAM.
- **For this build:** a VIO feeds PX4. Full SLAM pays off only when the drone revisits places (patrol loops), and it costs Pi time. The SLAM proposal starts with VIO and keeps a VI-SLAM candidate in its timing table.

## By method

- **Feature-based (indirect):** detect corner-like points, match them, solve geometry, refine with bundle adjustment; recognise revisited places with a vocabulary of image features (ORB-SLAM). Robust and well understood; struggles with blur and blank surfaces.
- **Direct:** compare pixel brightness directly instead of matched points (DSO, LSD-SLAM). Uses more of the image, including edges in low-texture scenes; sensitive to exposure changes and rolling shutter.
- **Semi-direct:** direct alignment for speed, features for the map (SVO). Fast on small processors.
- **Filter-based estimation:** an extended Kalman filter keeps the current state and a few recent poses (MSCKF in OpenVINS, ROVIO). Light on computing; usually no long-term map.
- **Graph optimisation:** keep a graph of poses and measurements and re-solve it, often over a sliding window, with loop closure when a place is revisited (VINS, OKVIS, ORB-SLAM3; libraries such as GTSAM). More accurate, heavier.
- **Sparse or dense:** sparse systems map a few hundred points per frame; dense ones map every pixel (needs a GPU).
- **Neural-map (dense, GPU):** the map is a neural field or Gaussian splats (NeRF-style and Gaussian-splatting SLAM). Photorealistic maps; far too heavy for a Pi.
- **Learned, feed-forward (GPU):** a network predicts motion or poses and depth directly; examples DROID-SLAM (learned flow plus bundle adjustment), MASt3R-SLAM, and the LingBot-Map models with Map2SLAM ([[references/drone-lingbot-map-v1-model]], [[references/drone-lingbot-map-v2-model]]; on this PC's 16 GB card 2.0 ran at 6 FPS, finding 103).
- **Offline (structure from motion):** solve the whole photo set at once afterwards (COLMAP). Not online, so not for flight.

## What follows for this build (inference)

One camera, the Pixhawk's IMU and a Pi 4 leave the light visual-inertial family: a filter-based system (OpenVINS-style) or a sliding-window optimiser at reduced settings. Everything that needs a second camera, a depth camera, a lidar or a GPU is outside the build's rules. Which one, and whether any is good enough, is the measurement the proposal lays out.

## History

- 2026-12-10: page made on the owner's question "what other kind of SLAM is there".
