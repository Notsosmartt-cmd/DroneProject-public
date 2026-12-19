---
title: >-
  S34: Only one simulated flight runs at a time on a PC that has room for more
category: projects
tags: [drone, problem, simulator]
node: problem
id: S34
area: simulator
status: found
track: software
found_in: R041
sources:
  - "conversation"
created: 2026-12-19T03:55:59Z
updated: 2026-12-19T03:55:59Z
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
- `tools/one_button/takeoff_slots.py`: flies a set in slots. Two at first, one more after a round in which all were steady and the PC had room, one fewer as soon as one was disturbed. Each flight is checked for its picture rate (13.5 a second), its longest wait (0.5 s) and the simulator's speed (0.97 of real time); a disturbed one is set aside and flown again. `slots.csv` beside the flights says how many flew beside each.

## Test and pass mark

`walk38`, twelve walks, flown this way. Good when at least two at once stay steady, so that the set takes clearly less than its hour. Then flights that were flown alone are flown again in slots and must come out the same: `line14` (12 of 12 alone).

## History

- 2026-12-18, 23:00: built. Two slots side by side with the same port, the same file names and the same world file: no interference, nothing left behind.
