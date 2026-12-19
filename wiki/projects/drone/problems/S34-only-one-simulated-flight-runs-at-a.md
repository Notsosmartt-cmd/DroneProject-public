---
title: >-
  S34: Only one simulated flight runs at a time on a PC that has room for more
category: projects
tags: [drone, problem, simulator]
node: problem
id: S34
area: simulator
status: in-progress
track: software
found_in: R041
sources:
  - "conversation"
created: 2026-12-19T03:55:59Z
updated: 2026-12-19T05:15:34Z
summary: >-
  Only one simulated flight runs at a time on a PC that has room for more
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# S34: Only one simulated flight runs at a time on a PC that has room for more

## Problem and evidence

Every simulated flight waited for the one before it. On the evening of 2026-12-18 two sessions had some 100 flights of 2 to 4 minutes queued, five to six hours, while one flight and a training run together took up to 48% of the PC's processor (32 threads, six readings of 10 s). The owner, the same evening: run as much at once as this machine takes, and make it the standard, so that nobody goes back to one at a time.

What tied it to one: fixed port numbers (18570, 14540, 15551 and Gazebo's own), PX4's sockets and lock in `/tmp`, its settings and logs in one `rootfs` (24 GB, too large to copy), the world file written for each case, the camera model files, and `stop_sim.sh`, which ends every simulator it can see.

## Fix

- `tools/sim_slot.sh`: a command in a slot of its own: its own network, processes, `/tmp`, world and camera files, and an overlay over the home folder that is thrown away. No flight script changes; all port numbers stay the same.
- `tools/sim_detector/`: the person finder of all flights on the NVIDIA card. On the drone the camera's chip does that work; in the simulator each flight's program did it on the processor, and that, not Gazebo, was the limit.
- `tools/one_button/takeoff_slots.py` (called by `takeoff_set.sh`, the normal way to fly a set): flies it in slots. Each flight asks `tools/heavy_guard.py` for a share of its own, so the sets of several agents mix ([[projects/drone/problems/P9-jobs-of-two-agents-waited-for-each|P9]]); one fewer of the set at once as soon as one was disturbed. Each flight is checked for its picture rate (13.5 a second), its longest wait (0.5 s) and the simulator's speed (0.97 of real time); a disturbed one is set aside and flown again. `slots.csv` beside the flights says how many flew beside each.

## Test and pass mark

`walk38`, twelve walks, flown this way. Good when at least two at once stay steady, so that the set takes clearly less than its hour. Then flights that were flown alone are flown again in slots and must come out the same: `line14` (12 of 12 alone).

## History

- 2026-12-18, 23:00: built. Two slots side by side with the same port, the same file names and the same world file: no interference, nothing left behind.
- 2026-12-18, 23:18 to 23:30: more than the processor carries. With 4 simulators on the PC a flight of mine had 11.9 to 12.2 pictures a second, with 3 (two of them of the other session) 11.5, limit 13.5; the simulators kept real time (0.997 to 1.000). The person finder took 70 ms a picture instead of 52.
- 23:34: the vision alone, no simulator, 4 threads each: 1 or 2 at once 15.0 a second (34 and 38 ms), 3 at once 12.5 (70 ms). Two or eight threads, cores of their own for each, and `OMP_WAIT_POLICY=passive` (6.0 in flight) are no better or worse. Why three programs on 12 of 32 threads slow each other so much is not known.
- 23:38 to 23:58: `walk38`, two at once on the processor: all 12 steady, 14.9 to 15.0. 21 minutes.
- 2026-12-19, 00:02: the person finder on the card: the same people in all of 780 pictures of two clips, boxes within 1 px in 99% (6 px at most). Vision alone: 4 at once 15.0 (9 ms), 6 at once 14.9, 8 at once 12.0.
- 00:14: **`line14s`, `line14`'s cases again in slots with the card, 12 of 12, as when flown one at a time.** Up to 4 at once, all steady at the first try, 14.8 to 15.0 a second, longest wait 0.24 s, simulator at 0.998 to 1.000 of real time, PC load 34% with three up. 11 minutes instead of 46. Five at once has not been reached yet. `takeoff_set.sh` flies this way from now on; the rule is in the working rules.
- Not measured: training on the card beside the flights.
- 00:17: the runner takes one share a flight from the guard instead of the simulator for a whole set. `walk39` flies mixed with the other session's flights.
- 00:18 to 00:52: `walk39` and `walk40` mixed with the other session's flights, four and at the end five simulators on the PC: all 24 of mine steady, 14.9 to 15.0.
- 01:47 to 01:51: five sets started as five calls: each loaded a person finder of its own, the Python programs held 15.5 GB, and memory let only three flights fly (found by the other session). Since then several sets go into one call and share one; 24 GB free again instead of 17.
- 2026-12-19, 04:11 to 05:24: `low_pi1`, the real Pi in control (first42 with both wall rules, the first torso classifier), **25 flights, 25 good, and the runner set every one aside**. With the Pi in the loop the simulator ran at 0.92 to 0.95 of real time, under the 0.97 the check wants, and each case was flown five times for the same reason: 73 minutes. The Pi itself kept up: 13.8 to 14.2 pictures a second, shirt check 33 to 38 ms, longest gap 0.13 s.
  - Cause: the stand-in for the camera found the people on the processor. It now uses the graphics card too (`frame_sender detector_server=`, build `shirt_node_pi2`).
  - A case that is too slow by the same amount twice is no longer flown again: the runner says that it is the setup and stops the Pi's set.
  - The 25 are in `sim/flights/takeoff/disturbed/low_pi1_*`. They are no proof yet: 7% slow gives the drone 7% more time. `low_pi1` flies again at full speed.
- 2026-12-19, 05:59: **the 7% was no slowness: Linux's clock runs slow.** With the person finder on the graphics card the Pi still saw 0.929. The sender counted 15.0 pictures a second, the Pi 13.9 of the same ones. Over 40 s of Windows' clock: the Pi 1.00004, WSL's monotonic clock **0.925**, its raw counter 1.000. Its time keeping has the tick at 9,179 instead of 10,000, and it changes.
  - Flights inside the PC: simulator, node and radio script all go by that clock, so their results stand; their programs only had some 7% more time to compute.
  - Every flight with the real Pi while the tick was off ran slow by as much. When that began is not known.
  - Not reset: that is a system setting. For a Pi flight the clock is measured against the raw counter just before, and Gazebo's real-time factor is set to make up for it (`takeoff_case.py`, `clock_rate()`); the runner checks the result on the Pi's clock.
- 2026-12-19, 09:03: Linux's clock also changes within seconds (0.91 to 1.04 in half a minute): two Pi flights set from one measurement before the start ran at 0.94 and 0.96. During a Pi flight it is now measured every 2 s and Gazebo's real-time factor set to match (`KeepTime` in `takeoff_case.py`, its work in each flight's `clock.csv`); the first flight with it: 0.986.
- 2026-12-19, 10:40: "lost the card" in `slots.csv` of seven Pi flights: the picture sender's last pictures as the flight is ended, nothing else; they count.
