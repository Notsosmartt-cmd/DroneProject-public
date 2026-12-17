---
title: >-
  S29: The radio's take-off logic exists only as a table
category: projects
tags: [drone, problem, simulator]
node: problem
id: S29
area: simulator
status: done
track: software
blocked_by: ""
sources:
  - "conversation"
created: 2026-12-15T17:06:09Z
updated: 2026-12-17T18:45:00Z
summary: >-
  The radio's take-off logic exists only as a table
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# S29: The radio's take-off logic exists only as a table

## Problem and evidence

The radio's part of the take-off is five logical switches and three channel rules in EdgeTX, written as a table in [[projects/drone/plan/one-button-takeoff|the one-button take-off plan]] and never run on a radio. The simulated flights used a program that plays the radio ([[projects/drone/findings/finding-164-one-button-take-off-works-in|finding 164]]). The same finding shows what a wrong latch does: the drone arms and takes off by itself when the radio connects, or climbs 2 m more each time.

## Fix

Write the logic as an EdgeTX model file for the Pocket and run it in EdgeTX Companion's own radio simulator, which runs the radio's firmware on the PC: the seven wrong presses of finding 164 (the button held at switch-on, a press with the throttle up, a press in the air, the mode switch off Position, Follow on, a second press, a press after landing). Record the channels it sends and play them into PX4 in Gazebo.

Companion is on this PC since 2026-12-15 (History). Putting the file on the Pocket is H12.

## Test and pass mark

All seven wrong presses ignored in Companion's simulator; a good press gives Takeoff and arm for 20 s and then Hold; the recorded channels fly the take-off in Gazebo as the program's did. The file tested is the file in the package (same hash).

## Plan

**Needs:** nothing for steps 1 to 3. **Unblocks:** the package of S28 and H12.

**Change:** `tools/one_button/radio/` (new: the model file, `cases.md`, the recordings), `tools/one_button/one_button_test.py` (a scenario that plays a recording).
**Leave alone:** the radio itself. Nothing is written to it here; that is H12.

**Steps**

1. **The version.** The owner reads it on the Pocket (SYS key, then the version page). If it is not 2.12, unpack that version of Companion beside the present one and use it.
2. **The model in Companion:** a new Pocket model with channels 1 to 4 as the sticks, 5 kill, 6 to 8 and the five logical switches as written in the one-button take-off plan. The spring-back button goes on the Pocket's spring-back switch. Save it under `tools/one_button/radio/`.
3. **The cases in Companion's simulator,** channel outputs in view: one good press, then the seven wrong ones (held at switch-on, throttle up, in the air, mode switch off Position, Follow on, a second press, a press after landing). Write the channel values of each into `cases.md`. *Check:* the good press gives channel 6 at -50% (Takeoff) and channel 7 at +100% for 20 s, then channel 6 at -17% (Hold; the two were the wrong way round here until 2026-12-16); every wrong press changes nothing.
4. **Into PX4:** the good press's channel values over time, in place of the program that plays the radio. *Check:* same modes at the same times as scenario `c_full` (finding 164).

**On the real radio, later (H12).** In USB joystick mode the Pocket sends its real channel outputs to the PC: 8 axes for channels 1 to 8, read on 2026-12-15 (channel 5 at 2000, 6 at 1500, 7 and 8 at 1000 microseconds). So the file on the radio can be tried against the same cases, and can fly the simulated drone, before it ever talks to the real one.

**If it fails:** a wrong press that gets through: change the logic in the plan page first, then the file, then run all eight cases again.

## History

- 2026-12-15: opened while the work order was checked against the take-off plan. Waits for the owner's yes (an install).
- 2026-12-15, later: the owner: "Install edgeTX as needed". EdgeTX Companion 2.12.6 for Windows from the project's GitHub releases, SHA-256 equal to the published one (b01a2227...0366; the installer is not code-signed), unpacked with 7-Zip to `C:/Users/you/EdgeTX-Companion-2.12.6/bin/` (no administrator rights, no Start menu entry). `companion.exe` and `simulator.exe` start, and the Pocket's simulator library is there; the logic itself has not been run. Still needed: the EdgeTX version on the owner's Pocket. Companion and the radio should be the same version before a file is copied over; another version can be unpacked beside this one.
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15, 20:00: the radio's version, from the owner's photo: factory EdgeTX build `1fdb58ba` of 2023-07-27, between 2.9.0-rc1 and 2.9.0-rc2; CC2500 multiprotocol module V1.3.3.7. Companion 2.12 is therefore the wrong one for the file: use an older Companion beside it. The files on the radio carry format 2.10.0, so try 2.10.0 first, and compare what it writes with the saved model file (backup `B:/DroneRadio-Backups/2026-12-15_201141/`). The firmware stays. The logic goes into a copy of the model in use, so the present model and the calibration are not touched (`tools/radio_backup/README.md`).
- 2026-12-16: a rule more for the logic: channel 8 (Follow) goes up only when the 20 s of the take-off are over. Switched on earlier it was ended by the mode channel's own change from Takeoff to Hold, in 2 of 2 simulated flights. In EdgeTX: channel 8 replaced by -100% while L5. The file format of the radio's own firmware build has been read (`yaml_datastructs_funcs.cpp` at 1fdb58ba): sticky and AND take two switches, so "ready" is L1 = AND(throttle low, SB on Position) with the throttle test a switch of its own.
- 2026-12-16, 05:07: **the file is written and tested on the radio's own firmware code**, not in Companion: the source of build 1fdb58ba, built here ([[projects/drone/findings/finding-215-the-drafted-radio-logic-would-have|finding 215]]). The logic as drafted failed 7 of 15 cases, one of them serious (the pilot locked out of the mode switch during the climb). The new one passes all 16. `tools/one_button/radio/takeoff_model.yml`, SHA-256 `cdd15ba6...f238`. Left: its recorded channels flown in PX4 (`cases/radio1.json`). Nothing was written to the radio.
- 2026-12-16, 05:28: the channels recorded from the file flew the take-off in PX4, 3 of 3 (`cases/radio1.json`: one near-perfect GPS, two wandering, one of them in 4 m/s wind): armed on the press, Takeoff, Hold, then down with SB, upright. 2.0 to 2.2 m high for 1.5 m asked, 0.4 to 1.7 m sideways, inside the marks. Closed for the PC side; trying it on the radio itself is [[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]].
- 2026-12-17, 13:05: **SC down: Land**, at the owner's request (one switch that lands it where it is, no flying home). Channel 6 to 1756 us (`COM_FLTMODE5` 11, Land) over every other rule but the kill, Follow off; a Land-seen latch (L12) keeps the Takeoff mode from coming back until a new press, and no press counts while SC is down. Eight new cases on the radio's firmware code (from the hover, in the climb, while following, flying by hand, with the kill, a new press after a landing, on the ground, and a recording `land.csv`): **28 of 28 pass for both files.** New hashes: `takeoff_model.yml` `93e83821...6a859f`, `takeoff_model_early.yml` `a1b90608...83445b`; the package re-made with them (`make_package.py --check`: the package is what was tested). In PX4 the Land switch flew 24 of 24 from the follow (`line2`, `line3`): motors stopped, upright, median 0.25 m from where SC went down, 1.2 m at most in wind. `land.csv` played into PX4: next line.
- 2026-12-17, 13:45: `land.csv`, the channels recorded from the new file on the radio's firmware code, flown in PX4 3 of 3 (`cases/radio_land.json`, the three GPS and wind cases of radio1): armed on the press, Takeoff, Hold, then Land on SC down 24 s later; 6.9 to 7.1 s to the ground, 0.03 to 0.25 m from where Land began, motors stopped, upright; SC up on the ground gave Hold and started nothing. Closed again for the PC side.
