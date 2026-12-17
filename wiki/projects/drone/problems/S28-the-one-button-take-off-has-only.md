---
title: >-
  S28: The one-button take-off has only flown on the stock drone with ideal sensors
category: projects
tags: [drone, problem, simulator]
node: problem
id: S28
area: simulator
status: in-progress
track: software
sources:
  - "conversation"
created: 2026-12-15T17:06:09Z
updated: 2026-12-17T18:07:10Z
summary: >-
  The one-button take-off has only flown on the stock drone with ideal sensors
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# S28: The one-button take-off has only flown on the stock drone with ideal sensors

## Problem and evidence

- The one-button take-off has flown in the simulator on PX4's stock drone (2 kg, 500 mm) in still air, with a barometer that reads the true height and perfect GPS ([[projects/drone/findings/finding-164-one-button-take-off-works-in|finding 164]]). The few take-offs on the model fitted to flight 13 had the same ideal sensors and moved 1.4 m sideways before they settled ([[projects/drone/findings/finding-195-simulated-take-offs-and-mass-sweeps|finding 195]]).
- The real drone's barometer reads 0.7 to 2 m low with the motors running, its height estimate was off by 0.35 m or more in eight of nine flights, and its hover command moves with the battery ([[projects/drone/findings/finding-201-against-the-videos-the-autopilots-height|finding 201]], [[projects/drone/findings/finding-202-flight-34-climbed-when-px4s-ten|finding 202]], [[projects/drone/findings/finding-190-hover-throttle-follows-the-battery-voltage|finding 190]]).
- The owner, 2026-12-15: no hover by hand first. The next real flight is this take-off, with exactly what was tested here. So the simulated test is the only proof before the real press.

## Fix

One change a round, in this order:

1. **The drone:** [[projects/drone/problems/S7-the-qav250-model-is-built-from-estimates|S7]]'s model, and the Pixhawk's own saved settings (`data/flight-review-2026-12-12-1333/pixhawk-after-tilt10-post-reboot-2026-12-13.params` with the two changes of [[projects/drone/findings/finding-186-voltage-filter-and-barometer-reference-applied|finding 186]]).
2. **The faults**, one at a time and then together: the barometer's error ([[projects/drone/problems/S27-the-simulated-barometer-has-none-of-the|S27]]); GPS as the logs show it (speed accuracy 0.4 to 0.7 m/s, accepted late; [[projects/drone/findings/finding-193-gps-position-was-accepted-in-2|finding 193]]); the battery from 12.4 down to 10.2 V; the torque response at 0.3, 0.6 and 1.0 of the model's ([[projects/drone/findings/finding-194-the-simulated-qav250-turns-more-sharply|finding 194]]); wind to 5 m/s with gusts; a take-off place tilted up to 5 degrees.
3. **Settings compared under those faults:** the barometer against GPS as the height reference (`EKF2_HGT_REF`), the take-off's speed and ramp (`MPC_TKO_SPEED`, `MPC_TKO_RAMP_T`), a hover at 1.5 m against 2.5 m.
4. **Ways out, each flown:** Hold; a Land position on a switch, so that the kill is not the only way down for a pilot who has not hovered by hand; radio lost; GPS lost in the climb and in the hover; the kill at height, to know the fall.
5. **The result frozen as one package:** a settings file for the Pixhawk, the radio's logic ([[projects/drone/problems/S29-the-radios-take-off-logic-exists-only|S29]]) and a one-page flight card, each with its hash on the round's page, so the drone gets what flew here and nothing else ([[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]]).
6. The scripts that measured the indoor flights (`data/flight-review-2026-12-15/video_height_all.py`, `baro_error.py`) are kept ready to measure the real one.

The take-off itself is PX4's Takeoff mode, started by the radio's button; the Pi's program takes no part until the follow ([[projects/drone/plan/one-button-takeoff|the one-button take-off plan]]).

## Test and pass mark

Proposed marks; the owner sets the final ones.

1. 60 take-offs to a 30 s hover and a landing, drawn across the fault ranges with fixed seeds. In every one: the true height within 0.3 m of the height asked once settled, no more than 1.0 m sideways from the take-off point, never tilted more than 25 degrees, landed upright and disarmed.
2. Every way out ends as designed: in Hold, or on the ground upright. The kill at height is recorded, not passed or failed.
3. A mark that cannot be met with any of the settings is reported with what was reached.
4. The package's hashes are on the round's page, and one more take-off flown from the package alone passes mark 1.

## Plan

**Needs:** [[projects/drone/problems/S7-the-qav250-model-is-built-from-estimates|S7]] and S27 done. **Unblocks:** H12. S29's file goes into the package.

**Change:** `tools/one_button/one_button_test.py` (which drone, which settings, which faults), `tools/one_button/real_params.py` (new), `tools/one_button/cases.json` (new: the 60 take-offs), `tools/one_button/score.py` (the marks below), `tools/one_button/package/` (new: the frozen files).
**Leave alone:** the PX4 trees in WSL (`PX4-Autopilot`, `PX4-gpsnoise`), the node.

**Steps**

1. **The Pixhawk's settings in the simulator.** `real_params.py` reads the saved file and sets only what shapes the flight: `MC_*`, `MPC_*`, `MIS_*`, `COM_*`, `NAV_*`, `EKF2_*`, `GF_*`, `LNDMC_*`, `RC_MAP_*`, `THR_MDL_FAC`, `CA_ROTOR*`. It leaves out calibrations, ports and board rotation, and prints both lists. Then the two changes of 2026-12-13 (`BAT1_V_FILT` 0.2, `EKF2_HGT_REF` 0). *Check:* read back, all equal.
2. **The plain case:** S7's drone, no faults, 1.5 m, five seeds. *Check:* mark 1. The earlier model slid 1.4 m before it settled. If this one does too, compare a slower and a faster take-off (`MPC_TKO_SPEED`, `MPC_TKO_RAMP_T`) and a nose-up start on a wedge before going on; the faults only make it worse.
3. **One fault at a time,** five seeds each, its own round:

   | Fault | How |
   |---|---|
   | Barometer | S27's table |
   | GPS quality | the second PX4 build `PX4-gpsnoise`: `SIM_GPS_ZONE` 1 (speed accuracy 0.4 m/s, accepted) and 2 (0.6, refused: the limit is 0.5). The stock build always reports 0.4 |
   | GPS late | `SIM_GPS_USED` 0, then 10 after 20 to 60 s |
   | Battery | S7's sag, starting at 12.4, 11.5 and 10.8 V |
   | Turning response | S7's three models |
   | Wind | a copy of the world with Gazebo's wind system, and wind switched on in the model (no world has either yet): 2, 5 m/s, gusts |
   | Ground | a 5 degree wedge under the drone |

4. **Settings against the faults:** `EKF2_HGT_REF` 0 against 1, take-off speed and ramp, 1.5 against 2.5 m. One setting a round; keep one only if it is better on every fault or worse on none.
5. **Ways out:** Hold; Land (a free position on the radio; the number of PX4's Land mode from its settings list); radio lost; GPS lost in the climb and in the hover; the kill at 1.5 m.
6. **The 60:** faults drawn together from `cases.json`, written before the first one flies and not changed afterwards.
7. **Freeze:** the settings file (only what differs from the drone's present settings), S29's radio file, a one-page flight card, `SHA256SUMS`. *Check:* test 4.

**Run:** `bash tools/one_button/run.sh NAME SCENARIO ...`, about 2 minutes a take-off, so about 2 hours for the 60.

**If it fails:** a crash or a flip stops the set; find the cause before the next. A mark missed under every setting is test 3: report what was reached, and the owner decides. Never loosen a mark after seeing the results.

## History

- 2026-12-15: opened at the owner's direction (automatic take-off and hover tested here, then flown). After S7 and S27.
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15, evening: the test tool is built (`tools/one_button/takeoff_case.py`, `takeoff_set.sh`, `cases/`): the Pixhawk's saved settings, the radio's button, and each fault by itself or together. Two plain take-offs: height within 0.21 m, but 2.1 m sideways (mark 1.0). The slide starts before the drone is off the floor, because the rotors lean 10 degrees forward; a 5 degree nose-up start made it worse (3.4 m). Settings are being compared (`cases/settings1.json`, 24 take-offs; `cases/gps1.json`, 10).
- 2026-12-15, 21:10: settings and GPS compared ([[projects/drone/findings/finding-208-with-a-gps-that-wanders-like|finding 208]]). GPS height works only with the simulator's perfect GPS; the corrected rotor positions halve the slide (1.2 m, mark 1.0). Next: `cases/slide1.json`, `cases/height1.json`.
- 2026-12-15, 22:40: the slide is fixed and no take-off sinks or meets the failsafe with three settings together ([[projects/drone/findings/finding-210-three-settings-stop-the-slide-and|finding 210]]); 13 of 13 hovered and landed, in wind and on a low battery too. The proposed marks for height (0.3 m) and place (1.0 m) are missed in all 13, by the barometer's and the GPS's own errors. The ways out are being flown.
- 2026-12-15, 23:26: every way out flown twice with the three settings on (`cases/exits1.json`), all 14 as designed. Land mode and radio lost (PX4 lands by itself): down upright in 6 to 7 s. GPS lost in the climb and in the hover: PX4 comes straight down at up to 0.8 m/s, upright. Hold left alone: goes on hovering. The kill at about 1.4 m: the ground at 5.2 m/s. Two take-offs from ground tilted 5 degrees: landed upright. The first six ended 0.4 to 2.7 m from the start. Left: the owner's word on the height and place marks, then the 60 mixed take-offs and the frozen package.
- 2026-12-16, 00:50: the single faults left (`cases/faults2.json`), 12 take-offs with the three settings on: turning response 0.3 and 1.0 of the model's, GPS 40 s late, a full battery (12.6 V), 2.5 m asked. All 12 hovered and landed upright, none tilted over 18 degrees. Mean height 0.3 to 0.9 m over the one asked, 0.9 to 2.3 m sideways: the marks missed as before, for the same reasons (finding 210). With GPS late the take-off needed four presses. At the full response the mean motor command read 0.45 against 0.55 for the others: not looked into.
- 2026-12-16, the owner: "As long as the drone gets in the sky and can start scanning is fine, the pi can do the detection and re-calibration once it is up." So the take-off no longer has to hit a height or a place to a few decimetres. The marks for the 60 take-offs: true height between 1 and 3 m once settled, within 3 m of the take-off point until the hand-over, never tilted more than 25 degrees, landed upright and disarmed. Then the hand-over: the Pi finds the wearer, works out distance and height from the picture (round R007) and brings the drone to 2.5 m behind at 2 m up. That part has not been flown with the barometer's measured error and the wandering GPS: to be added after the 60, as a set of its own.
- 2026-12-16, 02:20: the hand-over to the Pi built and tried (`node/src/control/first_look.hpp`, off by default): Follow on in the hover, look round until somebody is seen, go to 2 m once the picture has shown the true height, first approach no faster than 0.8 m/s plus the wearer's own speed. Found on the way: (1) the radio's change from Takeoff to Hold 20 s after the press ends a Follow switched on before it, so the radio holds the Follow switch back until then (`RadioLogic`; into [[projects/drone/problems/S29-the-radios-take-off-logic-exists-only|S29]]); (2) the escape climb took a change of measuring method for a running wearer and went up to 4 m (fixed, `escape_climb.hpp`); (3) with GPS height left out, a stored fence that does not hold the place keeps PX4 from arming: the simulator's saved fence now stands aside. Before (2): 5 of 7 hand-overs good (`hand1`). The 12 are flown again with it (`hand2`), then the 60.
- 2026-12-16, 05:10: the 60 mixed take-offs: 58 within every mark, two 6 and 21 cm over the 3 m ceiling, all 60 landed upright; the hand-over good in 11 of 12 ([[projects/drone/findings/finding-214-the-take-off-only-has-to|finding 214]], with the four that were flown again and why). The package is drafted (`tools/one_button/package/`), marked not released. Left: the radio file's recorded channels flown in PX4 (`cases/radio1.json`), the sign of `SENS_BOARD_Y_OFF` (`cases/sign1.json`), one more set flown from the package alone.
- 2026-12-17, 13:05: the Land switch (SC down) is in the package: the radio file re-made ([[projects/drone/problems/S29-the-radios-take-off-logic-exists-only|S29]]), the flight card's propellers-off table has three SC lines, and the way down is now SC down, in flight and in an emergency. Still **not released**.
