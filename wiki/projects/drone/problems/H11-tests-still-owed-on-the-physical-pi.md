---
title: >-
  H11: Tests still owed on the physical Pi
category: projects
tags: [drone, problem, bench]
node: problem
id: H11
area: bench
status: open
track: hardware
sources:
  - "conversation"
created: 2026-12-12T17:20:16Z
updated: 2026-12-12T17:20:16Z
summary: >-
  Tests still owed on the physical Pi
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# H11: Tests still owed on the physical Pi

## Problem and evidence

On 2026-12-12 at 12:19 all tests on the Pi were ended so the owner can unplug it for hardware work. Everything measured is on the PC and in a backup. What is below was not done, or ran only with nobody in view.

**Already measured, not needed again:** the chip's speed with the turned detector (14.0 looks a second, the Pi about 26% busy with the ground speed); the Pi's own detector and ground speed at each thread split; 55 C at most and no throttling on the bench; the camera's noise; the mount's creep over 45 minutes (0.13 degrees); the node reading a sideways clip on the Pi (the wearer locked in 347 of 390 pictures, 37 ms of shirt checks a person, with the Pi's own detector running).

## Fix

First bring the Pi up to date: `bash tools/pi_node_sync.sh`. Its copy has the settings of 2026-12-12 11:56, from before the mounted camera and the chip's detector were put in its config file.

In this order when the Pi is back on its cable (wall adapter, propellers off):

| # | Test | Why | Who | About |
|---|---|---|---|---|
| 1 | **Is the camera alive, and has it moved?** A picture from the live page; then `docs/CAMERA_ANGLE_GUIDE.md` for the tilt | the ribbon cable came loose once (the night of 2026-12-11), and hardware work can tip the camera. Told 4 degrees too much, the simulated follow came to 0.20 m of the wearer; 2 too much, 0.49 m; 2 to 4 too little, it never started | owner with an agent | 10 min |
| 2 | **Half an hour of the final set-up**, after the Pi's settings are switched: command B | the longest run of the chip with the ground speed was minutes, with no shirt checks in it. Looks for slowing, heat and stops | agent; the Pi plugged in | 30 min |
| 3 | **The same in dim light, the drone turned by hand** | at 14 pictures a second the camera may expose for up to about 70 ms (44-56 ms was seen indoors), which blurs a turn; how much it costs is unknown | owner with an agent | 10 min |
| 4 | **The node closed 20 times in a row** | the crash seen in the simulator was its own picture feed and is fixed ([[projects/drone/problems/F16-the-node-sometimes-crashes-as-it-closes|F16]]); this checks that the camera on the drone closes cleanly too | agent | 10 min |
| 5 | **The lens:** how it bends straight lines, and how far the camera points left | boxes near the edge of the picture steer the drone; both are guesses now ([[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]]) | owner with an agent | 20 min |
| 6 | **The Pi to the Pixhawk by cable, with the camera and the chip running** | the timing of the whole chain had only been seen through the PC | **done 2026-12-18**, finding 238 | |
| 7 | **On the drone's battery, motors off, then in a hover** | all runs were on the wall adapter: power dips, shaking and heat on the frame are not measured | owner | with [[projects/drone/problems/H4-failsafe-and-range-checks-are-owed|H4]] |
| 8 | **How long VIO/SLAM takes on the Pi** | it decides whether it can run beside the rest. **Not to be run before the owner says so** | agent | about 1 h |
| 9 | **The shirt model at 192 px: its time per crop on the Pi** | every model trained since version 3.2 is 192 px; the node runs 128. A 192 px model takes about 2.25 times the work a crop; it must stay inside the frame budget before the node can switch ([[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]]) | **done 2026-12-18**, finding 238: stays at 128 px | |

## Commands

Command A, the final set-up for two minutes, on the Pi (numbers only, no picture is saved):

    mkdir -p ~/node_logs/person; ~/node_src/build/node/vision_replay ~/node_src/node/config/bench.conf frame_source=camera detector=camera imx500_network=/home/drone/models/yolo11n_turned_640/network.rpk camera_fps=14 camera_roll_deg=90 image_width=960 image_height=1280 camera_pitch_deg=-22 truth_port=0 ground_flow=true gf_scale=0.5 log_dir=/home/drone/node_logs/person duration_s=120

Close the live camera page first (`pkill -f [c]amera_stream.py`): only one program can have the camera. The first start after power-on takes about 70 s, while the chip loads.

Command B: the same with `duration_s=1800`, and `vcgencmd measure_temp` and `get_throttled` every 10 s beside it.

## Test and pass mark

- 1: a clear picture; the tilt within 1 degree of the profile's 22, or the profile changed to what was measured.
- 2: 14 looks a second to the end, under 75 C, no throttling, no stop.
- 3: found in at least 90% of looks in a lit room in the evening; otherwise the exposure gets a limit.
- 4: 20 of 20 without a crash.

## History

- 2026-12-12 12:25: written when the Pi was unplugged. Results: `tools/audit/results/pi_overnight/` (`2026-12-12_0139`, `_1009`, `_1032`, `roll_clip_1220`, `chip_turned_2026-12-12.json`). Backup: `diff_2026-12-12_1219.tar.zst`.
- 2026-12-12 12:27: the owner took the two tests with people in view off the list (they cannot be in frame yet). So finding a real person with the turned detector on the chip is not checked live. The Pi was shut down.

- 2026-12-16: the Pi's node brought in step (first5 for the tests; first6 at 10:27, 943 checks pass there) and its card backed up (diff, 494 MB). **Test 2 done, passed:** 30 minutes of the final set-up: 14.0 looks a second to the end, the longest wait between two 72 ms, 18 ms for each ground speed, 42 to 46 C, never throttled. Nobody in view, so no shirt check in it. **Test 4 done, passed:** closed cleanly 20 of 20. New: the age of a result, 95 ms ([[projects/drone/findings/finding-216-the-camera-chips-answer-is-95|finding 216]]). Logs: `~/node_logs/owed_1216/` on the Pi. Left: 1, 3, 5 with the owner; 6 and 7 wait for parts; 8 for the owner's word.

- 2026-12-18: **rows 6 and 9 done** ([[projects/drone/findings/finding-238-the-whole-chain-runs-over-the|finding 238]]): the whole chain over the lead at 14.0 pictures a second for 5 minutes; the shirt model at 192 px takes 40 ms a person in the node against 27 at 128, so two people do not fit and the node stays at 128 px. Row 1 half done: the camera gives pictures, but the room was dark, so focus and tilt are not judged. Left: 1 (focus and tilt, in daylight), 3 and 5 with the owner, 7 ([[projects/drone/problems/H13-the-pi-has-not-run-on-flight|H13]]), 8 on the owner's word.

## Links

[[projects/drone/plan/turned-detector]], [[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]], [[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]], [[projects/drone/problems/S6-the-cameras-own-detector-speed-is-not|S6]]
- 2026-12-17, 12:55: row 9 added: the Pi half of [[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]] (the shirt model's time at 192 px), split off so the software side does not wait on it.
