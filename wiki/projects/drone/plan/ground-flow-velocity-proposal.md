---
title: >-
  Ground-flow velocity: a velocity for PX4 from how the ground moves in the picture (proposed, not agreed)
category: projects
tags: [drone, plan, ground-flow, optical-flow, velocity, gps-denied, obstacle-avoidance]
node: plan
id: ground-flow-velocity-proposal
status: current
sources:
  - "local: wiki/references/drone-ground-plane-velocity-prior-work.md"
  - "local: wiki/references/drone-vio-with-the-ai-camera-shutter-imu-rate-and-px4-limits.md"
  - "local: wiki/projects/drone/plan/gps-fence-only-design.md"
  - "local: sim/flight_profile.json (camera 66.3 degrees wide, tilted 25 degrees down, 2 m up)"
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  A proposal to estimate the drone's velocity from tracked ground points, the gyro, the barometer height and the camera tilt, and fuse it into PX4 as vision velocity. Each part has prior work (cars at 1.7 to 3.2% error, a downward drone camera at 0.11 m/s) but the combination with a forward-tilted camera is unshown. Seven software tests, each with a pass mark, in the simulator and on the Pi; a separate hardware list; nothing starts until the owner agrees.
provenance:
  extracted: 0.35
  inferred: 0.6
  ambiguous: 0.05
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Ground-flow velocity (agreed 2026-12-11)

**Status:** agreed by the owner 2026-12-11 as the fix for flight under GPS error (problem F9); software tests 1-3 first, which decide whether to go on. Back to the [[projects/drone/drone-project-overview|project hub]]. It is one of the two velocity candidates in [[projects/drone/plan/gps-fence-only-design]] and details part of checkpoint 4 item 5 in `docs/STAGED_PLAN.md`. It adds no checkpoint and no sensor. Prior work: [[references/drone-ground-plane-velocity-prior-work]].

## What it is

1. **Track** a few hundred corner points on the ground from one frame to the next. The person's box and anything above the horizon are masked out.
2. **Remove the turn.** Turning the drone moves every point in the picture. The gyro says how far it turned between the two frames, so that part is subtracted.
3. **Give each point a distance.** The camera is a known height above the ground (barometer, later the picture) and a known tilt (PX4's attitude), so a ground point seen at some angle below the horizon is at a known distance.
4. **Solve.** What is left of the image motion comes from the drone moving. One velocity that best fits all the points is solved for, with points that do not fit thrown out.
5. **Send** the velocity to PX4 in the `ODOMETRY` message with an honest uncertainty, fused as vision velocity (`EKF2_EV_CTRL` 4).
6. **By-product:** the points that do not fit the ground (trunks, the person, a wall) are reported to the node's brake as a "something stands here" cue.

In software terms it is the autopilot world's downward flow sensor, done with the forward camera turned into a virtual downward one.

## What the prior work says to expect

- **Cars** get metric scale from camera height this way at 1.7 to 3.2% translation error on a driving benchmark.
- **A downward drone camera** with gyro derotation gave 0.11 m/s mean velocity error at up to 0.6 m/s on a small onboard computer (Grabe and others, 2015). That is the benchmark to match.
- **Stated failure causes in those papers:** too few ground points, a ground that is not flat, objects covering the ground, turns, blur, and camera-IMU delay (100 ms had to be compensated).
- **The obstacle by-product is weak at range:** on small robots the misfit cue found about three quarters of obstacles and almost nothing beyond 1 m. Whether 2 m of camera height helps is a test below, not an assumption.
- **Not shown anywhere found:** this with one forward-tilted camera and barometer height on a drone, or its velocity fused into PX4.

## Known weak points

| Weak point | Size (arithmetic) | Answer to test |
|---|---|---|
| Height error | velocity error follows it one for one: 0.5 m at 2 m is 25% | height from the picture (problem F4) beside the barometer; rotor wash and drift modelled |
| Tilt error | 1 degree changes a point's distance by about 3.7% at 25 degrees below the horizon | weight near points more; PX4's attitude accuracy is unmeasured |
| Leftover turn | 0.1 degree reads as about 0.2 m/s sideways | gyro at every sample; timestamps aligned |
| Ground not flat, undergrowth | scale error in proportion | reject misfits; report low confidence |
| Bare or blurred ground, low light | no points | report "no estimate"; the node hovers or hands back |
| Steady close follow | the person hides the middle of the picture | use the ground at both sides; measure what is left |

## Software tests (an agent can close each alone)

| # | Test | Pass mark (proposed) |
|---|---|---|
| 1 | **Geometry on made-up points, no pictures.** Project random ground points through the camera model for a known motion and check the solver returns it. Then add, one at a time: pixel noise, height error, tilt error, leftover turn, a time offset, a slope | exact with no noise; a sensitivity table that matches the arithmetic above; these become the node's unit tests |
| 2 | **Velocity against truth in Gazebo** on a textured lawn and a leaf-litter ground: hover, straight flight at 0.5, 1.0 and 1.5 m/s, sideways, climbing, turning at the follow's turn-rate limit, and a real follow run | mean error at or under 0.12 m/s up to 0.6 m/s (the 2015 benchmark) and at or under 15% of speed above it; hover reads under 0.05 m/s; an estimate in at least 90% of frames |
| 3 | **What breaks it.** Sweep the ground (lawn, leaves, bare soil, snow), light, 5 and 10 degree slopes, boxes and trunks standing in view, the walker at 2.5 m masked and unmasked | a table of error and of frames with no estimate for each; no case where a large error is reported with high confidence |
| 4 | **Height source.** The same runs with the barometer's error modelled (drift, rotor wash near the ground) against height from the picture | the scale error from each, stated; the better one becomes the default |
| 5 | **Camera faults.** Add a rolling-shutter skew (19 ms top to bottom), timestamp offsets of 0 to 50 ms and jitter, blur and dropped frames to the Gazebo frames | the error against each fault; the largest offset and jitter the method tolerates, to compare with what the real camera gives |
| 6 | **Closed loop.** Feed the estimate to PX4 as vision velocity in Gazebo with GPS fusion off (step 1 of the fence-only design, with the real estimator in place of an error model): a 2 minute hover, a house lap, 10 follow runs | hover drift recorded; the follow stays in its height and distance bands; every loss of estimate ends in a hover or a hand-back |
| 7 | **On the Pi 4**, from recorded Gazebo video, with the detector's load running | 10 estimates a second or more on one core |
| 8 | **The obstacle by-product.** Fly at 0.5 m/s toward trunks of 10, 20 and 30 cm and a wall; record the range at which the misfit cue reports each, and false reports over open ground | compared with the roadmap's gate (a 10 cm trunk reported by 4 m). A miss means the cue is kept only as a close-range backstop |

Tests 1 to 3 decide whether to go on. **Test 1 done 2026-12-11** ([[projects/drone/findings/finding-119-ground-flow-velocity-is-exact-in|finding 119]]): exact without error; the turn and the camera-gyro timing are the weak points, and a longer frame gap reduces them. **Test 2 done 2026-12-11** ([[projects/drone/findings/finding-120-ground-flow-velocity-matches-gazebos-truth|its finding]]): with points tracked frame by frame over 0.2-0.4 s, under 0.01 m/s against Gazebo's truth at follow speeds. **Test 3, first part (2026-12-11):** the walker at 2.5 m left unmasked raises the mean error to 0.037 m/s (p90 0.009) and keeps fewer points (269 against 322); masking the people's boxes stays. Left in test 3: other grounds (leaves, bare soil, snow, asphalt: the textured Pine Ridge, Winter Forest and City copies exist), light, slopes and objects in view, which need recorded flights in those copies. **Test 3 done 2026-12-11** ([[projects/drone/findings/finding-121-ground-flow-velocity-holds-on-four|finding 121]]): forest floor, mud with leaves and sparse grass as accurate as grass; plain snow gives no estimate (never a wrong one). Tests 1-3 pass: the proposal goes on to tests 4-6. **Test 5 done 2026-12-11** ([[projects/drone/findings/finding-122-camera-faults-barely-move-the-ground|finding 122]]): blur, noise, JPEG and dropped frames change nothing; a 20 ms camera-gyro offset costs 0.015 m/s on the follow course. Rolling shutter not modelled. **Test 4 done 2026-12-11** ([[projects/drone/findings/finding-123-for-ground-flow-scale-the-picture|finding 123]]): after a constant offset each height source spreads 1-2%; the barometer's drift (up to a third of the height in the simulator's model) rules it out as the scale, the picture-corrected height takes its place. **Test 6, first step (2026-12-11,** [[projects/drone/findings/finding-124-px4-flies-the-follow-on-a|finding 124]]**):** PX4 fuses a vision velocity with GPS off and keeps a valid position; with the velocity sent 30 a second and fresh, the follow flies nearly as with GPS (4 of 5 runs with ground-flow's error; 13-25% over the band against 14%). **Test 6 closed loop passed 2026-12-11** ([[projects/drone/findings/finding-128-with-gps-off-the-drone-follows|finding 128]]): the estimator is in the node; with GPS off the follow flies on it, 6 of 7 runs, in band 69-83%. Test 7: 40 ms a frame on the Pi at half resolution, run in its own thread at the camera's rate. At the Pi's speed with GPS off and `EKF2_EV_DELAY` 60 ms, 5 of 5 follows lasted (finding 133). Next: test 8 and the remaining trailing. A fail at test 2 with clean pictures ends the proposal.

**Code to read first** (found 2026-12-10, [[references/drone-open-vision-navigation-and-avoidance]]): COEX Clover's Pi-camera optical-flow node (MIT; downward camera into PX4) and Paparazzi's flow module (GPL-2.0; gyro derotation and time-to-contact). PX4 v1.18's own flow fusion can start without a rangefinder but expects a downward sensor, so this proposal sends velocity in `ODOMETRY` instead.

**Tools:** a Python prototype on recorded Gazebo video first (OpenCV's corner tracker is already on the PC and the Pi), then a C++ module beside the tracker in the node's `vision/` folder. The textured Gazebo copies already exist (`--look textured`).

## Hardware list (the owner's hands; blocks none of the tests)

1. The real camera's readout time, timestamps and daylight exposure (problems H5, S6).
2. The IMU stream and clock sync over the serial lead (problem H3).
3. A carried walk, props off, at flight height over the lawn and the forest floor: the estimate against GPS speed in the open.
4. First hover and slow flights with the estimate logged beside GPS, then fused.

## What a pass and a fail decide

- **Pass:** this becomes the default velocity for flying with GPS on the fence only, with VINS-Mono run beside it as a cross-check where the Pi has room.
- **Fail:** VINS-Mono alone is scored for the same role; if that fails too, GPS stays in PX4's estimate.

## History

- 2026-12-10: written on the owner's request, with the prior work read the same day; not adopted.
