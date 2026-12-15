---
title: >-
  Open-source drone follow-me projects on GitHub (checked 2026-12-10): what exists, the stack each uses, and what applies here
category: references
tags: [drone, follow-me, github, open-source, px4, ardupilot, tello, person-following, research]
sources:
  - conversation:2026-12-10
  - https://github.com/alireza787b/PixEagle
  - https://github.com/EspiroFares/Autonomous-UAV
  - https://github.com/ZJU-FAST-Lab/Elastic-Tracker
  - https://github.com/YanShuoWang/Person-Following-Drone
  - https://github.com/JacopoPan/aerial-autonomy-stack
  - https://github.com/dronefreak/dji-tello-target-tracking
  - https://github.com/AmirPliev/Drone-Follow-Me
  - https://github.com/dronekit/dronekit-python
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Several open projects follow a person: PixEagle (PX4, MAVSDK, YOLO, Apache-2.0) and Autonomous-UAV (ROS 2, ArduPilot, a Pi 4 at 5 to 7 Hz detection, MIT) are the closest to this build; the rest are Tello toys, depth-camera planners or platforms for NVIDIA boards. None found identifies one specific person by what they wear, and the flight stacks' own follow modes are GPS-driven.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Open-source drone follow-me projects on GitHub

> Checked 2026-12-10 with the GitHub search and API (stars, dates and licences are from the API that day); the README of each leading project was read, in part (the first 2,000 to 6,000 characters), and **no code was run**. The search was not exhaustive: many multi-word queries returned nothing, and GitLab, forums and non-English sites were not searched. Every claim of "flies" or "flight-proven" is the author's. Related: [[references/drone-vision-tracking-landscape]] (consumer and company products), [[references/drone-glitterbomb-crazyflie-autonomy]], follow goal [[projects/drone/plan/follow-goal]]. Hub: [[projects/drone/drone-project-overview]].

**A wider search the same day** covers autonomy frameworks, coverage planners and simulators ([[references/drone-open-autonomy-frameworks-planners-simulators]]), person detection from drones ([[references/drone-open-person-detection-from-drones]]) and camera-based navigation and avoidance ([[references/drone-open-vision-navigation-and-avoidance]]).

## Short answer

Yes, several, but none matches what this build does: pick out **one specific person by what they wear**, lock on and remember them, from a C++ node over MAVSDK to PX4, proved in simulation first. Most pick a generic person or let the user click a target.

## Closest to this build

| Project | What it is | Stack and hardware | Stars, dates, licence |
|---|---|---|---|
| [PixEagle](https://github.com/alireza787b/PixEagle) (alireza787b) | Camera input to a target state to a follower command to guarded PX4 Offboard commands. Trackers: OpenCV CSRT, KCF, VitTrack, DaSiamRPN, sparse flow and an AI-assisted tracker; YOLO detection; follower profiles for multicopter, fixed-wing and gimbal; safety and readiness gates; a web dashboard | **PX4 with MAVSDK and MAVLink**, Python and React; Linux on x86_64 and ARM64 with a Raspberry Pi profile; a replay lab that cannot publish PX4 commands | 82 stars; created 2024-02, pushed 2026-12-09; 11 open issues; Apache-2.0. Its README says CI does not prove tracker quality, Pi performance or vehicle behaviour, and that it is not certified avionics |
| [Autonomous-UAV](https://github.com/EspiroFares/Autonomous-UAV) (EspiroFares) | Indoor person-following: camera, MediaPipe Pose, tracker, distance from a pinhole model, mission state machine, velocity commands. A Gazebo and ArduPilot simulator runs the same stack as the real aircraft | **ROS 2 Jazzy, ArduPilot with MAVROS, a Raspberry Pi 4** as companion. Reported on the Pi 4: detection 5 to 7 Hz, about 240 ms at the tracker output, about 350 to 400 ms camera to command; follows at about 2 m. Indoor hover uses a **TF-Luna lidar and an optical-flow sensor** on the flight controller | 37 stars; created 2025-12, pushed 2026-08-31; MIT; 0 open issues |
| [Elastic-Tracker](https://github.com/ZJU-FAST-Lab/Elastic-Tracker) (ZJU FAST Lab) and its deployments | A trajectory planner for aerial tracking with a visibility guarantee (ICRA 2022). Deployment forks: `npu-ius-lab/Elastic-Tracker-Drone` (26 stars) and `YanShuoWang/Person-Following-Drone` (2 stars), which swaps in YOLOv8n pedestrian detection that outputs boxes and depth | ROS 1 Noetic, **PX4 1.11.3**, VINS-Fusion visual-inertial odometry, a depth sensor | original 341 stars, last push 2023-06, **GPL-3.0**; the YanShuoWang fork has no licence (pushed 2026-07) |
| [aerial-autonomy-stack](https://github.com/JacopoPan/aerial-autonomy-stack) (JacopoPan) | A platform, not a follow app: PX4, ArduPilot and Betaflight simulation and deployment with ROS 2, YOLO, lidar and visual-inertial odometry (FAST-LIO, OpenVINS, others) | NVIDIA Jetson Orin deployment; Docker | 677 stars; pushed 2026-12-05; MIT |

## Other follow projects

| Project | What it is | Notes |
|---|---|---|
| dronefreak/dji-tello-target-tracking | YOLOv8 detection, centroid tracking and PID flight for a DJI Tello, manual override, 165 plus unit tests | Tello only; 56 stars, Apache-2.0, pushed 2025-11 |
| rkassana/tello-rl-yolo | Tello tracking with YOLO and a DDPG reinforcement-learning controller | 84 stars, no licence, 2024 |
| damiafuentes/DJITelloPy | The usual Python interface for the Tello, used by many of these | library, 1,495 stars, MIT |
| AmirPliev/Drone-Follow-Me | A 2021 thesis aiming at a Pi 4B with YOLO-Fastest, depth perception and reinforcement learning trained in AirSim | 37 stars, MIT, last push 2021 |
| Small or early (0 to 2 stars) | `joria15/Person_following_drone` (ArduPilot, MAVLink, Pi camera, OpenCV; the description says "I am going to create"), `Moyer0/person-following-drone` (YOLO, OpenCV, PX4, Gazebo), `ht-harish/PFD` (simulation) | unproven |

## The flight stacks' own follow modes (not vision)

- **PX4:** the installed v1.18.0 source has `FlightTaskAutoFollowTarget`, described in its header as an autonomous, GPS-driven follow-me mode; the target's position arrives over MAVLink, and the mode needs a valid local position (mode requirements, source).
- **ArduPilot:** a Follow mode (`mode_follow.cpp`, `AP_Follow`) in the Copter code; it follows a vehicle or ground-station position reported over MAVLink (background knowledge).
- **DroneKit:** a `follow_me` example (the repository: 1,959 stars, Apache-2.0, last push 2024-05); GPS-based (background knowledge).

## Left out on purpose

Repositories about chasing or intercepting another drone (a radar-cued interception project and an image-based visual-servo intercept drone turned up). The build's only target is the person in the blue shirt and nothing here is to be designed around another aircraft. A 0-star Wi-Fi signal-strength follow-me project is also skipped; signal strength is a poor distance signal ([[references/drone-gps-for-boundary-only]]).

## What applies here (inference)

- **Nothing found picks out one specific person by clothing and holds the lock.** The shirt classifier, the lock rule and the identity tests are this project's own.
- **PixEagle is the closest in stack** (PX4, MAVSDK, YOLO): worth reading for how it separates follower commands from the PX4 publisher with readiness and safety gates, and its Pi documentation. It is Python, uses generic trackers on a chosen target, and its own README declines to vouch for tracker quality or Pi speed.
- **Autonomous-UAV's published Pi 4 numbers** (5 to 7 Hz detection, about 240 ms to the tracker, 350 to 400 ms camera to command, about 2 m follow) are a comparison point for the build's own Pi 4 measures ([[references/drone-pi4-bench-metrics]]). Its design principles match this node's: one gateway to the flight controller, a safety layer that can veto, only high-level commands sent. Its hover uses a rangefinder and an optical-flow sensor, which this build does not add.
- **Reusing code needs a licence check:** Elastic-Tracker is GPL-3.0, and its deployment fork has none.
- **The depth-camera planners (Elastic-Tracker line) need a depth sensor,** which the build does not have; they are about flight among obstacles, a different problem.

## Not found

An open project that classifies one person by clothing; an open PX4 vision follower for a Pi 4 with published flight results; any independent replication of the "flies and follows" claims.

## History

- 2026-12-10: page made on the owner's question about open follow-me projects.
