---
title: >-
  How drones track with vision: consumer products, defense startups and the common pipeline
category: references
tags: [drone, computer-vision, tracking, gps-denied, defense, consumer-drones]
sources:
  - conversation:2026-12-02
  - https://spectrum.ieee.org/skydios-new-drone-is-smaller-even-smarter-and-almost-affordable
  - https://www.ycombinator.com/companies/industry/drones
  - https://www.ycombinator.com/companies/industry/Defense
  - https://www.ycombinator.com/companies/theseus
  - https://www.ycombinator.com/companies/maquoketa-research
  - https://www.ycombinator.com/companies/seeing-systems
  - https://www.ycombinator.com/companies/brumby
  - https://hoverair.com/blogs/tech/hoverair-s-intelligent-tracking
  - https://www.dji.com/gr/media-center/announcements/dji-release-neo-2
created: 2026-12-02T00:00:00Z
updated: 2026-12-02T00:00:00Z
summary: >-
  Which consumer and defense drones use cameras to track or navigate, what is public about how they do it, which YC companies work on it, and which parts of that apply to this build's civilian person-tracking demo.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-02
---

# How drones track with vision

> Researched 2026-12-02. Nearly everything about a company here is its own claim, and none of it was tested. This is background only: the build's demos stay civilian and supervised. Hub: [[projects/drone/drone-project-overview]]. Simulation: [[references/drone-simulation-and-pi-setup]].

## The common pipeline
This is the general method, from background knowledge, not one company's design.

1. **Camera** gives frames.
2. **Detector** (a neural network) draws boxes around objects.
3. **Tracker** keeps one identity across frames. It predicts motion (often a Kalman filter), matches new boxes to the track, and sometimes uses appearance to find the subject again after it is hidden.
4. **Geometry** turns the pixel position into a bearing using the lens calibration. Range comes from box size, a second camera, a depth map or a laser.
5. **Controller** turns the error into yaw-rate and velocity commands.
6. **Autopilot** flies those commands.
7. **Lost-target logic** decides what happens when the track fails.

## Consumer drones
| Product | What is public about the method |
|---|---|
| Skydio 2 (2019) | Six 200-degree fisheye navigation cameras plus a 12 MP main camera, NVIDIA Tegra X2, nine custom deep networks, learned depth, a 3D world model, up to 10 tracked objects. Predicts the subject's motion to get it back after it is hidden. An optional GPS beacon is blended in (IEEE Spectrum, 2019-10-01). |
| DJI Neo, Neo 2, Flip | Tap or select the subject and the drone follows. DJI describes ActiveTrack as combining several vision sensors, and quotes up to 12 m/s tracking in open areas for the Neo 2. The algorithms are not published. |
| HOVERAir X1 Pro | The maker describes its own vision tracking algorithm, with an optional beacon for when the subject is out of sight. One reviewer saw it lock onto a patch of dirt on a mountain descent. |

## Defense and dual-use companies
| Company | What it does with vision | How, as far as public |
|---|---|---|
| Skydio (X10D) | Locks onto a person or vehicle and keeps it in frame; shares target locations | Onboard NVIDIA compute and visual-inertial odometry without GPS (search summary of trade press) |
| Shield AI | Tracker software for moving targets and spotting small drones; Hivemind autonomy | AI and computer vision on board; internals not published |
| Anduril | Lattice fuses many sensors into one picture | Recognition pipeline not published |
| Auterion (Skynode S) | An operator picks a target on the video; the onboard computer tracks it and flies the last stretch | Onboard detection, tracking and visual-inertial odometry; models and failure rates not published (search summary of vendor and press) |
| Allen Control Systems | Ground counter-drone turret | Detection plus multi-object tracking: data association, track start and drop, uncertainty (engineering posting) |
| Neros | FPV attack drones | No public description found. Its perception postings mention detection, multi-object tracking, Kalman filtering and visual-inertial methods |

## Y Combinator companies
Batch codes: W winter, P spring, S summer, F fall.

| Company (batch) | Area | How, as far as public |
|---|---|---|
| Theseus (S24) | Camera navigation without GPS | Matches a downward camera against stored satellite imagery, with an IMU, and feeds the autopilot's GPS input. A press report says the first prototype used SIFT feature matching. The company reported a flight of about 564 km in 2026-03. Weak over water, snow, desert, smoke or fog. |
| Maquoketa Research (P26) | Add-on guidance module for one-way attack drones | Own camera and computer; a custom object tracker that claims to re-lock after 5 s hidden; claims under $200 |
| Streamline Systems (F26) | Low-cost module replacing GPS | Fits ArduPilot, INAV and PX4. Its hardware posting asks for radio-chip design, so it may not be camera-based (inferred) |
| Seeing Systems (W26) | Low-cost autonomous strike drones | No sensors or algorithms named |
| Deepnight (W24) | Low-light vision | A neural network that cleans up a very dim camera signal on an edge chip; claims 90 FPS at about 1 W |
| Brumby (W26) | Cattle herding (civilian) | Drones read herd behaviour and reposition; reinforcement learning mentioned, sensors not named |
| Degla (F26) | Spoken mission instructions | A vision-language model on an onboard NVIDIA Jetson |
| Earendil Robotics (S26) | Counter-drone and soldier vision aids | No method detail |
| Perseus Defense (S25) | Self-guided missile | No sensor detail |
| Surtr (P26), Arlo (P26) | Counter-drone sensor fusion and sensor networks | Radar, RF, camera and acoustic inputs (Surtr) |
| Milliray (W26), Guardian RF (S24) | Drone detection | Radar and passive RF, not vision |
| Conntour (W25) | Search over camera and drone video | Natural-language queries, processed on premises |

## What engineering postings ask for
Rough keyword counts over perception, tracking and navigation titles in a local database of company postings, read 2026-12-02. Boilerplate and radar or space roles are mixed in.

- **Shield AI (24 titles):** simulation and synthetic data 24, C++ 21, sensor fusion 15, thermal or infrared 11, calibration 11, object detection 11, OpenCV 10, Jetson 9, visual-inertial or SLAM 8.
- **Anduril (62 titles):** sensor fusion 62, C++ 37, simulation 32, Kalman 19, multi-object tracking 13, calibration 12.
- **Auterion:** real-time detection, matching over time and state estimation of moving objects from a moving platform; camera calibration and sync; latency budgets; classical vision (features, optical flow, multi-view geometry).

## What applies to this build
The node in `docs/SIM_PLAN.md` already has the core: detector, pixel error, controller, Offboard setpoints and lost-target timers. Possible additions, none tested:

- A light tracker (SORT or ByteTrack) between detections, so a slow detector on the Pi 4 does not make the target jump.
- A Kalman filter on the box to smooth it and coast through short dropouts.
- Camera calibration, then yaw error as an angle instead of raw pixels.
- Time stamps carried from capture to command, so delay is measured.
- Score the tracker against Gazebo ground truth: ID switches, reacquire time, angle error.

## Open-source starting points
Found by search and not read in full:
- Track Anything Rapter, a PX4 Offboard follow controller: https://arxiv.org/pdf/2405.11655
- Follow Anything, PX4 with MAVSDK velocity and yaw commands: https://arxiv.org/pdf/2308.05737

## Gaps
- Skydio's own technical blog post refused the fetch (HTTP 403).
- No consumer maker publishes its tracking algorithm or accuracy.
- Company pages for Seeing Systems, Brumby and Theseus name no compute hardware.
