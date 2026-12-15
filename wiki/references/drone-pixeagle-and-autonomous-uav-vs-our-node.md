---
title: >-
  PixEagle and Autonomous-UAV compared with this project's node: stack, identity, follow law, lost-target and safety handling, tests, and evidence
category: references
tags: [drone, follow-me, pixeagle, autonomous-uav, node, comparison, px4, ardupilot, research]
sources:
  - conversation:2026-12-10
  - https://github.com/alireza787b/PixEagle
  - https://github.com/EspiroFares/Autonomous-UAV
  - "local: node/src (state machine, follow, lock, tracker, target geometry, pipeline, controller, main), read 2026-12-10"
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  A code-level comparison. PixEagle (PX4, MAVSDK, Python) selects its target by operator click, has no distance control and relies on a colour histogram for appearance; Autonomous-UAV (ArduPilot, ROS 2) uses MediaPipe's single-person pose with no identity check, and its safety layer is not in the flight path. The node is ahead on identity, range control and lost-target logic, and behind both on operator tooling and flight evidence (none of the three has a verified real flight in its repository).
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# PixEagle and Autonomous-UAV compared with this project's node

> Researched 2026-12-10. Two helper agents read the two repositories' code through the GitHub API (nothing cloned or run); I read the node's state machine, follow law, lock rule, tracker, target geometry, controller and main loop headers, not every file. File paths and line numbers for the two repositories come from the agents' reports. Both agents were told to ignore text in the repositories that is aimed at an AI; each repository has files for its own author's coding assistant, which were not followed. Survey of all the projects: [[references/drone-open-source-follow-me-projects]]. Follow goal: [[projects/drone/plan/follow-goal]].

## Short answer

The node is **ahead on what makes this build different**: telling one person from another, holding a set distance, and handling a lost target. PixEagle is **ahead on operator tooling, release discipline and per-publish safety checks**. Autonomous-UAV is a good architecture sketch with measured Pi 4 numbers, but its safety layer is not in its flight path. None of the three has a verified real flight in its repository.

## Side by side

| | This node | PixEagle | Autonomous-UAV |
|---|---|---|---|
| **Flight stack and link** | C++17 node, MAVSDK to PX4 v1.18; Offboard `VelocityBodyYawspeed` at 20 Hz; vision in its own thread | Python, MAVSDK (`set_velocity_body`) plus MAVLink2REST for telemetry; 20 Hz commander; PX4 SIH and Gazebo pinned to a v1.17 alpha | ROS 2 Jazzy, ArduPilot GUIDED, MAVROS `cmd_vel`; 3-inch ducted quad; bridge resamples to 10 Hz |
| **Size** | about 5,900 lines of source plus about 2,000 of tests | about 111,000 lines of backend in 207 files; one file is 7,315 lines | 7 ROS packages, 13 executables, C++ and Python |
| **Who is followed** | One person by what they wear: person detector, shirt classifier (target, not target, can't tell), a ByteTrack-style tracker with lost-track regain and a cover guard, then a lock that scores evidence over time | **The operator picks** a box or draws a region. No person class, no shirt. Appearance is a whole-box colour histogram (cosine 0.7) used to re-find a lost target | **Whatever MediaPipe's single-person pose returns.** No multi-person handling, no identity check, no re-identification |
| **Distance** | Two estimates (box height, and ground-plane range from the feet row using the camera height, which the node corrects from the picture); a straight-line fit of the target's ground track gives its speed | **None.** No box size or depth in the followers; chase moves forward at the requested speed until the target is lost | Empirical inverse fit on shoulder width (no camera model on `main`); 2 m target, a median filter and a physics gate |
| **Follow law** | Yaw: 40 deg/s per unit of offset, capped at 30 deg/s, with the drone's own turn and the lens tilt removed. Forward: the target's speed along the view plus a distance term, a braking-room rule and a gate against a track sliding onto someone else | Yaw: PIDs on image error (P 12), capped at 10 deg/s. Forward: a speed ramp. Altitude commands off by default | Yaw: kp 0.45, max 0.45 rad/s. Forward: `0.4 (dist - 2) + 0.5 target speed`, clamp 0.6 m/s. Lateral always 0 |
| **Lost target** | Coast 0.5 s fading, hold at zero velocity to 3 s, then stop streaming (and optionally request Hold) so PX4's own failsafe acts | `immediate_handoff`: the first unconfirmed frame stops Offboard and PX4 holds | Zero horizontal motion **indefinitely**; the SEARCH and SAFETY_HOLD states exist but nothing enters them |
| **Handing back** | The pilot's Offboard switch engages; any other mode hands back; the node never selects Offboard itself and waits until PX4 was seen out of Offboard before re-engaging | A circuit breaker blocks all PX4 commands by default; start readiness checks; a continuity supervisor decides who has authority on every publish | Arm and mode changes are the pilot's (LOITER to GUIDED and back) |
| **Safety checks** | PX4-side: Offboard-loss timeout and action, geofence, radio loss; node-side: stale-result rule (0.5 s), heartbeat, state machine | Telemetry freshness (2 s, 0.25 s skew), minimum height (7 m to start by default), per-publish checks of session, target generation and aircraft; **no geofence** | A safety node and a hold node exist but **are not started by the launch file**; the bridge sends zero after 0.5 s stale. Compass disabled; no link-loss failsafe in its parameter file |
| **Simulation** | PX4 SITL with Gazebo, walking figures, a truth bridge, the real detector and classifier, the Pi in the loop | SIH and Gazebo with **static** boats and signs; no walking person found | Not on `main`; a stale branch has Gazebo and SITL steps; worlds not in the repository |
| **Tests** | 79 unit tests with 725 checks (finding 84) plus shell tests for kills, faults, standby and the Pi loop | about 6,230 test functions; CI skips PX4; one skipped-by-default SITL test | 46 tests on pure functions only; none for the tracker, controller, mission or bridge |
| **Pi 4 numbers** | YOLO11n at 9.2 FPS, median 107 ms (detector alone); the on-camera detector is built, not run | one 24 to 23.5 FPS note for a video stream; no detector or latency figure | 5 to 7 Hz detection, about 240 ms to the tracker, 350 to 400 ms camera to command (README; no latency log in the repository) |
| **Real flight evidence** | none yet | none in the repository; the project says it does not qualify an aircraft | one dashboard screenshot: 62% detection rate in a 1 min 32 s armed session, 1 target loss, minimum distance 1.13 m, altitude RMSE 0.55 m against a 1.2 m target (helper's reading) |

## Where the node is ahead

- **Identity.** Neither project can pick out the blue-shirt wearer from a second person; PixEagle's histogram sees the whole box and Autonomous-UAV has no check.
- **Distance.** PixEagle has no range control at all; Autonomous-UAV's is a fitted curve with no stated calibration.
- **Lost target.** Autonomous-UAV's has dead states and never ends; the node's ends in a defined stop that hands to PX4.
- **Closed-loop simulation with moving people and fault and kill tests,** where PixEagle's scenery is static and Autonomous-UAV's is not in the repository.
- Both repositories rediscover pitfalls the node already fixed: PixEagle's docs say MAVSDK keeps resending the last setpoint, which the node found and fixed in its fourth simulation phase.

## Where they are ahead, or worth reading (ideas to check against the node, not tasks)

- **PixEagle:** an operator dashboard; a *command authority* check on every publish (session, target generation, aircraft identity, source, Offboard still active); a telemetry freshness and skew check; a watchdog that flags a stalled tracker after 0.25 s; fault-injection hooks for a frozen camera, a lost link and a failed commander; a circuit breaker that blocks commands until enabled; schema-checked configuration; CI and tagged releases.
- **Autonomous-UAV:** the design rules (one gateway to the flight controller, a safety layer that can veto, only high-level commands) and a ground station for tuning gains live. Its architecture figures are generated from one source so they stay in step with the code.

## What to be careful about

- **Claims against code.** Autonomous-UAV's README says any node crash gives a stable altitude hold within about 1.5 s; the code shows a zero-velocity hold after 0.5 s for a dead controller and a 3 s flight-controller timeout for a dead bridge, and the safety nodes are not launched. A project's description is not its behaviour; the node's 10-of-10 kill tests check the behaviour.
- **A unit slip.** PixEagle's yaw PID output is treated as rad/s though its config labels the gains deg/s; with its gain of 12 and a 10 deg/s cap the command would saturate at about 1.5% of image error (helper's inference). Unit tests on the control path catch this kind of slip.
- **Defaults that do not fit a close follow.** PixEagle refuses to start follow below 7 m by default and triggers return below 5 m; a 2 m follow needs explicit overrides.
- **Licences.** PixEagle is Apache-2.0 and Autonomous-UAV is MIT. Ultralytics models, used by PixEagle and by this node's YOLO11n, are AGPL upstream (background knowledge; check before sharing the repository).
- **Different regimes.** Autonomous-UAV flies indoors on ArduPilot with a lidar and an optical-flow sensor and no GPS or compass; PixEagle's default is a high-altitude follow. Neither is the close, outdoor, GPS-aided follow this node is built for.

## Not found

A verified real flight in either repository; a multi-person test in either; any latency log; PixEagle's behaviour on a Pi 4 beyond one video-stream figure. **Hand-gesture control in Autonomous-UAV:** none (checked 2026-12-10: the README, roadmap, file names and a code search have no gesture feature, and its detector reads only the shoulder and hip landmarks; the drone is started and handed back with the radio's mode switch). The hosted demo videos were not viewed.

## History

- 2026-12-10: page made on the owner's request for a closer comparison.
