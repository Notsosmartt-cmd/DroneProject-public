---
title: >-
  Camera-and-IMU position (VIO or SLAM) on the Pi 4: proposed, not agreed
category: projects
tags: [drone, plan, slam, vio, position, gps-denied]
node: plan
id: slam-proposal
status: current
sources:
  - "local: docs/STAGED_PLAN.md, checkpoint 4 item 5 (position from the camera)"
  - "local: wiki/references/drone-slam-on-the-pi4-how-and-how-reliably.md"
  - "local: wiki/references/drone-camera-position-vio-on-pi4-for-px4.md"
  - "local: wiki/references/drone-gps-for-boundary-only.md"
created: 2026-12-10T06:30:00Z
updated: 2026-12-10T06:30:00Z
summary: >-
  A proposal to measure whether a camera-and-IMU position estimate can run on the Pi 4 and feed PX4, as the detail of checkpoint 4 item 5: four software steps an agent can close alone (time candidates on the Pi, feed PX4 in simulation, inject faults, score drift on test clips) and a separate hardware list for the owner, with proposed pass marks. It adds no checkpoint and nothing starts until the owner agrees.
provenance:
  extracted: 0.4
  inferred: 0.55
  ambiguous: 0.05
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Camera-and-IMU position (VIO or SLAM) on the Pi 4: proposed, not agreed

**Status:** proposed; waits for the owner's yes. Back to the [[projects/drone/drone-project-overview|project hub]]. This page details one item of the existing roadmap (checkpoint 4 item 5, "Position from the camera", in `docs/STAGED_PLAN.md`). It adds no checkpoint, no part and no sensor, and is not a second roadmap. The evidence behind it: [[references/drone-slam-on-the-pi4-how-and-how-reliably]], [[references/drone-camera-position-vio-on-pi4-for-px4]], [[references/drone-gps-for-boundary-only]].

## What it is for

- **Gives:** a position and velocity for PX4's control loop that does not come from GPS, so GPS could be kept for the boundary check only. The basic follow does not need it, though it could help there too ([[projects/drone/plan/position-and-speed-sources|ground speed, VIO/SLAM and GPS together]]); flight among trees (checkpoints 5 to 7) and the boundary-only idea do.
- **Does not give:** an obstacle sensor (option E in [[references/drone-monocular-obstacle-avoidance-for-this-build]] is a by-product, not a goal), or a replacement for GPS until it has passed.
- **Fixed:** one camera, the Pi 4, the Pixhawk's own IMU, PX4 v1.18, the MAVSDK node. Lidar, a rangefinder, UWB and Wi-Fi sensing are out ([[references/drone-wifi-sensing-for-floor-distance]]).

## What the research left open

No source shows a Pi 4 feeding PX4 from a camera and IMU. The flown Pi reports were ArduPilot or a custom controller, at about 10 Hz and with global-shutter cameras; PX4 wants 30 to 50 Hz. Nothing measures drift or failure for a monocular, rolling-shutter, slow-flying drone in woods. So the proposal is to measure, in the order that costs least, and to stop where a step fails.

## Software steps (an agent can close each alone)

| # | Step | Exit test (proposed) |
|---|---|---|
| 1 | **Time candidates on the Pi 4 itself, no camera needed.** Run two to four mono-inertial systems (ORB-SLAM3 mono-inertial, VINS-Mono or VINS-Fusion, OpenVINS, and HybVIO as a reference that already has a Pi 4 number) on public recorded datasets (EuRoC, TUM-VI) cut to 640 by 480 and 10 to 20 fps, **with the person detector running at its real load**. Record frame time, CPU per core, memory, output rate, latency and error against the dataset's truth. Check each licence and keep the winner as its own process. | A table per candidate. Pass: one candidate runs at 20 fps or more with the detector and leaves at least 25% of the Pi's CPU free. A result of "none does" is a finding, and the proposal then stops at step 1 |
| 2 | **Feed PX4 in simulation** (this is problem S8's first option, shared, not repeated). The node sends `ODOMETRY` at 30 to 50 Hz built from Gazebo's true pose plus an error model (drift of a chosen percent of distance, noise, delay, scale error) with covariance and a reset counter. In the patched PX4 copy: `EKF2_GPS_CTRL` 0, `EKF2_EV_CTRL` on, the global origin set by command, `GF_SOURCE` 1 with the under-trees GPS preset as the boundary GPS. | Hold and Return stay available; Offboard velocity is accepted; the raw-GPS fence trips on a breach and not before the first global position; the origin command works through MAVSDK; 10 follow runs with a 1.7% drift model stay in the height and distance bands |
| 3 | **Inject faults and add a monitor in the node.** The estimate stops, freezes, jumps, scales wrongly or lags. The node watches tracking quality, covariance and age, publishes PX4's companion-status message, and hands back or holds when quality drops. Record what PX4's own fallbacks do (Position to Altitude to Stabilized). | Every injected fault ends in a hover or a hand-back in 10 runs per fault |
| 4 | **Score drift and failure on test clips** from the existing four tree scenes: rendered fly-through clips with the exact camera path and an IMU simulated from that path, run through the step 1 winner. | Drift as a percent of path and a failure count over at least 10 clips; pass mark below. **Needs the owner's call (below)** |

Step 1 first; steps 2 and 3 do not depend on step 1's winner (they use the error model) and can run in either order. Gazebo's plain-shape worlds have too little texture to test a camera tracker, which is why step 4 uses renders.

## Hardware list (the owner's hands; none of it blocks steps 1 to 3)

On adoption these become H pages on the hardware work order; nothing in the software steps waits on them.

1. **The AI Camera's shutter and timing:** shutter type, readout time and exposure behaviour, which no source read states (problems H5, S6).
2. **The Pixhawk's IMU rate over the serial link to the Pi:** measure what rate it really delivers, since reports show 50 Hz where 200 was asked.
3. **Camera-IMU calibration and time offset:** a printed target and a rig held in the hand (reports show a 0.17 s offset diverging a system).
4. **The carried walk, props off,** along the planned forest route, logging the camera position against the GPS track (the plan's own check).
5. **First flights on camera position,** in the open, then at the forest edge, only after steps 1 to 3 pass and with the pilot ready on the mode switch.

## Pass marks (proposed, tuned once step 1 gives numbers)

| Mark | Value | Where it comes from |
|---|---|---|
| Drift | under about 1 m over a 60 m path | the roadmap's own proposed gate (about 1.7%) |
| Output | 30 Hz or more to PX4, capture-to-PX4 latency at most 150 ms | PX4's documented 30 to 50 Hz; `EKF2_EV_DELAY` allows 0 to 300 ms; the 150 ms is this page's proposal |
| CPU | at least 25% free with the detector running | this page's proposal |
| Failure | no divergence in the step 4 clips; every injected fault safe | this page's proposal |

## What the result decides

- **Pass:** use the camera position where GPS is poor, and let GPS serve the boundary only ([[references/drone-gps-for-boundary-only]]). Flights stay supervised, with GPS and the barometer as fallbacks.
- **Fail:** the roadmap's existing fallback holds: fly where GPS holds (the edge and clearings), and keep the camera estimate, if it runs at all, as a monitor.

## Why VIO first, not full SLAM

The reports that ran on a Pi 4 were light VIO systems or ORB-SLAM3 at about 10 Hz. A map with loop closure helps after tracking is lost, but a few minutes in a small forest area gives few loops, and stored-map relocalisation matched poorly under trees in the one study read. If step 1 shows headroom, the full-SLAM candidate is already in the table. Every one-camera and camera-plus-IMU system considered: [[concepts/drone-slam-camera-only-and-camera-imu-map]].

## Needs the owner's decision

- **Step 4's clips:** they are test material, not training data, so they may not count as a data version. If you would rather they wait for the planned under-canopy data version (the render rules: [[projects/drone/plan/data-version-3-5]]), step 4 moves to a waiting list and steps 1 to 3 go on.
- **Adopting the proposal at all:** it would add one software problem for the Pi timing, one for the simulation steps (sharing S8), and the hardware items above.

## History

- 2026-12-10: written on the owner's request as a proposal; not adopted.
- 2026-12-10, later: three points changed by the PX4 source and further reading ([[references/drone-vio-with-the-ai-camera-shutter-imu-rate-and-px4-limits]]). (1) The IMU rate (hardware item 2) is a link-mode setting to measure, not a known limit. (2) PX4 fuses vision input down to 5 Hz, so the 30 Hz output mark is the recommendation, not the floor. (3) The camera has a rolling shutter, so step 1 should lead with VINS-Mono (the only candidate with a rolling-shutter model) and use a rolling-shutter dataset. The wider design this proposal now sits inside, which fuses velocity first and does not depend on a full position: [[projects/drone/plan/gps-fence-only-design]].
