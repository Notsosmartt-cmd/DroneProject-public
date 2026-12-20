---
title: >-
  F9: The follow fails under GPS error
category: projects
tags: [drone, problem, follow]
node: problem
id: F9
area: follow
status: in-progress
track: software
found_in: 2026-12-10
blocked_by: 
sources:
  - "conversation"
created: 2026-12-10T23:41:40Z
updated: 2026-12-11T06:43:28Z
summary: >-
  The follow fails under GPS error
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# F9: The follow fails under GPS error

## Problem and evidence

Round R022 ([[projects/drone/findings/finding-108-under-gps-error-the-follow-fails|finding 108]]): with PX4's GPS error presets switched on after take-off (open ground, under trees) the 2.5 m follow failed 6 of 6 runs (three never locked while the drone wandered waiting, three lost the person after 5-78 s, the gap swinging 1.5-17 m); without them it lasted 2 of 2 in the same build. The node's velocity commands and PX4's position hold rest on the GPS-fused position, which the error moves by metres.

## Fix

The options on [[projects/drone/problems/S8-gps-and-height-errors-are-not-in|S8]]'s page, none tried: control from the camera (the node's range and bearing to the person, plus a camera-based position estimate) with the raw GPS used for the boundary only. First step, small: hold position on the picture alone while waiting for the lock, so the drone does not wander off the person before it locks.

## Test and pass mark

R022's sets (`fol_r25_gps1_one_*`, `fol_r25_gps3_one_*`): 3 of 3 lasting under each preset, in band as without the error.

## History

- 2026-12-10: entered from round R022 (finding 108).
- 2026-12-11: the owner chose ground-flow velocity ([[projects/drone/plan/ground-flow-velocity-proposal]]); its software tests 1-3 start (test 1: the solver on made-up points).
- 2026-12-11: ground-flow test 1 done ([[projects/drone/findings/finding-119-ground-flow-velocity-is-exact-in|finding 119]]); test 2 next (velocity against truth in Gazebo).
- 2026-12-11: ground-flow test 2 done ([[projects/drone/findings/finding-120-ground-flow-velocity-matches-gazebos-truth|its finding]]); test 3 next.
- 2026-12-11: ground-flow test 3 begun: the walker unmasked costs little (mean 0.037 m/s, `tools/audit/results/2026-12-11/ground_flow_test2/test3_unmasked.txt`); the other grounds, light and slopes need recorded flights in the textured scene copies.
- 2026-12-11: ground-flow test 3 done ([[projects/drone/findings/finding-121-ground-flow-velocity-holds-on-four|finding 121]]); tests 1-3 pass, tests 4-6 next.
- 2026-12-11: ground-flow test 5 done ([[projects/drone/findings/finding-122-camera-faults-barely-move-the-ground|finding 122]]); tests 4 and 6 next.
- 2026-12-11: ground-flow test 4 done ([[projects/drone/findings/finding-123-for-ground-flow-scale-the-picture|finding 123]]); test 6 (closed loop) next.
- 2026-12-11 11:50: test 6, first step, flying (round `gf6`): the 2.5 m follow with GPS fusion switched off 10 s after arming and the barometer drift on, (a) with nothing in its place, (b) with PX4 fed a vision velocity carrying ground-flow's measured error (`tools/ground_flow/ev_velocity_bridge.py`, truth plus 0.03 m/s noise, EKF2_EV_CTRL = 4), (c) the same with a worse estimate (0.1 m/s noise, 5% scale, 10% missing, 0.1 s late). Parameters are reset after each set.
- 2026-12-11 11:30: test 6 first step ([[projects/drone/findings/finding-124-px4-flies-the-follow-on-a|finding 124]]): PX4 flies on the vision velocity with GPS off; the follow lasted 1 of 3 runs. Next: 5 runs per case, noise 0 against 0.03, to find whether noise or drift loses the band.
- 2026-12-11 12:30 (finding 124, rounds gf6g-gf6h): with the vision velocity sent 30 a second and fresh, PX4 with GPS off flies the follow nearly as with GPS (perfect velocity 5 of 5, ground-flow's error 4 of 5, over the band 13-25% against 14%). The estimator in the node must report every frame from the newest end of a long tracked span. Next: that estimator in the node (C++, beside the tracker), fed to PX4 in the bridge's place.
- 2026-12-11 13:30: test 6 closed loop passed in Gazebo ([[projects/drone/findings/finding-128-with-gps-off-the-drone-follows|finding 128]]): with GPS fusion off the follow flies on the node's own ground-flow velocity, 6 of 7 runs lasting, in band 69-83% (GPS on: 77-82%), against 0 of 6 under GPS error before. Next: test 7 (cost on the Pi), test 8 (obstacle cue), other grounds in the loop.
- 2026-12-11 13:55: test 7 ([[projects/drone/findings/finding-129-on-the-pi-ground-flow-costs|finding 129]]): 40 ms a frame on the Pi at half resolution; inside the vision pipeline it runs only at the pipeline's 3-7 frames a second, too slow for PX4 (finding 124). Next: the estimator in its own thread at the camera's rate.
- 2026-12-11 14:05 ([[projects/drone/findings/finding-130-at-the-pis-speed-the-ground|finding 130]]): the estimator in its own thread at the camera's rate, half resolution: 30 a second, 0.08 m/s at follow speeds. At the Pi's speed the GPS-off follow lasted 3 of 5 and trailed beyond 3.2 m 39-58% of the time (GPS: 13-16%). Next: why.
- 2026-12-11 14:40 ([[projects/drone/findings/finding-131-the-pi-speed-ground-flow-follow|finding 131]]): at the Pi's speed the estimator's height reads 18% high (the node's drift-corrected height), so its speed reads high and PX4 holds back; with the drift off the trailing falls from 39-58% to 26-37% beyond 3.2 m. Next: a better height for ground-flow (F4).
- 2026-12-11 15:05 ([[projects/drone/findings/finding-132-with-the-height-correction-working-the|finding 132]]): the high height was my thread's fault (fixed); at the Pi's speed with GPS off and the drift on the follow now lasts 4 of 5, 22-31% beyond 3.2 m (GPS: 13-16%). Next: the remaining gap (EKF2_EV_DELAY, the follow law between sightings).
- 2026-12-11 15:25 ([[projects/drone/findings/finding-133-declaring-the-estimates-age-to-px4|finding 133]]): with `EKF2_EV_DELAY` 60 ms every Pi-speed GPS-off run lasted (5 of 5), in band about 65-75% against 80% with GPS. Left: the remaining trailing, test 8, and on hardware the camera's timing and the IMU (H3, H5).
- 2026-12-11 ([[projects/drone/findings/finding-137-the-node-crashed-at-take-off|finding 137]], [[projects/drone/findings/finding-139-with-gps-off-a-heading-swing|finding 139]]): a crash at take-off fixed; the early losses with GPS off come with a heading swing (F12).
- 2026-12-11: the mount's effects and the order of the changes are on [[projects/drone/plan/camera-mount-changes|what the mount changes]].
- 2026-12-12 01:45 ([[projects/drone/findings/finding-149-with-everything-running-the-pi-sees|finding 149]]): on the Pi beside the detector the ground speed gives 16-19 estimates a second, not 30.
- 2026-12-12 10:40: on the Pi's live camera the ground speed now gives 29 estimates a second beside the detector (11 before; [[projects/drone/findings/finding-149-with-everything-running-the-pi-sees|finding 149]]).
- 2026-12-20: today's program without GPS in Gazebo, compass put right: 21 of 24 ([[projects/drone/findings/finding-278-the-simulated-compass-read-a-quarter|finding 278]]). On the real follow's video the ground speed was 0.46 m/s off as it is and 0.17 to 0.19 with the turn corrected ([[projects/drone/findings/finding-277-without-gps-on-the-real-follows|finding 277]]); branch `ground-speed`. Open: crouches and walls with the real error, the same on flight 41, the corrected program in Gazebo.
- 2026-12-20, 13:40 to 14:00: **why crouches and walls fail without GPS: the drone drifts sideways round the wearer.** Fast simulator, low33, the first real follow's speed error: only its part ahead 93% good (as without error), only its part to the right 12%. Seen from 40 degrees to the side and more, the shoulders read 0.5 m too far (F24), and 96 of 96 flights that came too near did so from there. Correcting the lens's turn (F14, 5 degrees) takes the steady drift away: with flight 40's error low33 goes from 15% to **81%** (GPS 98%), the other sets as with GPS. **With flight 41's error it gains nothing (16 to 18%)**: that error is twice as large (0.20 against 0.10 m/s in the middle).
- 2026-12-20, 13:52: `shoulder_facing` from 0.65 to 0.75 and up (shoulders believed only when more square-on): flight 41's error 18% to 44-55%, but GPS 98% to 63-73%. Not adopted. Next: the distance from the side (F24), and what makes flight 41's speed error larger.
- 2026-12-20, 14:08: **the low33 figures of 13:40 to 14:00 above are too dark**: the fast simulator let shoulders seen from the side pass for square-on. Mended (branch `ground-speed`, library `torso3`): 51% with flight 40's error, 86% with the lens's turn corrected, 63% with flight 41's, 99% with GPS. The cause stands (the sideways drift), its size does not; the `shoulder_facing` trial is to be judged anew.
- 2026-12-20, 14:30: the corrected ground speed in Gazebo: 23 of 24 ([[projects/drone/findings/finding-282-with-the-turn-corrected-the-follow|finding 282]]). Next: the lens turned as on the drone (nogps5), then recording the ground speed beside GPS on the real drone.
- 2026-12-20, 15:30: flight 41's larger speed error is in its fast turns (45 degrees a second at the pole: 0.69 m/s), not in the settings; reading the picture line by line explains little ([[projects/drone/findings/finding-277-without-gps-on-the-real-follows|finding 277]]). The fit's misfit already sets how much a reading counts. Next: the drone's own turning rate limits a fast turn, which the follow without GPS may want lower.
