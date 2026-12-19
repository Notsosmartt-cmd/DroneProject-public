---
title: >-
  H12: The take-off settings and the radio's logic are not on the drone
category: projects
tags: [drone, problem, bench]
node: problem
id: H12
area: bench
status: open
track: hardware
blocked_by: "S28"
sources:
  - "conversation"
created: 2026-12-15T17:06:10Z
updated: 2026-12-17T18:07:10Z
summary: >-
  The take-off settings and the radio's logic are not on the drone
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# H12: The take-off settings and the radio's logic are not on the drone

## Problem and evidence

Nothing of the one-button take-off is set on the Pixhawk or on the Pocket ([[projects/drone/plan/one-button-takeoff|the one-button take-off plan]]). The owner, 2026-12-15: no hover by hand first; the next real flight is the automatic take-off, with what was tested in the simulator. [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]] ends in a frozen package for this.

## Fix

The owner's hands, with an agent at QGroundControl:

1. Save the Pixhawk's settings, load the package's settings file, read every one back and compare (as on 2026-12-13).
2. Faster logging for this flight (`SDLOG_PROFILE`), so the next fit of the drone's model is not held to 50 samples a second ([[projects/drone/findings/finding-194-the-simulated-qav250-turns-more-sharply|finding 194]]).
3. First a checked backup of the radio's card (`tools/radio_backup/README.md`). Then the radio's file onto the Pocket as a second model, the present one left as it is ([[projects/drone/problems/S29-the-radios-take-off-logic-exists-only|S29]]). Then the Pocket in USB joystick mode: it sends its real channels 1 to 8 to the PC, so every case is tried on the real radio, and one press flies the simulated drone, before the Pixhawk is involved.
4. Propellers off: every switch, every wrong press, the radio switched on with the button held, the radio switched off, the kill. This is the props-off part of [[projects/drone/problems/H4-failsafe-and-range-checks-are-owed|H4]].
5. Outdoors under open sky, GPS accepted before the press ([[projects/drone/findings/finding-193-gps-position-was-accepted-in-2|finding 193]]), the owner 8 big steps ahead of the nose and anyone else behind them (the 10 m that stood here was taken out by the owner, 2026-12-16), the radio in hand, a phone standing still and filming so the height can be read from the video. One press.

## Test and pass mark

The settings read back equal the package's, hash for hash. Propellers off, every case goes as it did in the simulator. In the flight the drone holds its height and place within the marks S28 reached, measured from the video and the log by the same scripts.

## History

- 2026-12-15: opened. Waits for S28 (and S29). Replaces "a steady hover by hand" as the step before the automatic take-off.
- 2026-12-17, 13:05: the radio file now also has **SC down: Land** ([[projects/drone/problems/S29-the-radios-take-off-logic-exists-only|S29]]). Propellers off, check the flight card's three SC lines on QGroundControl's radio page: SC down gives channel 6 about 1756 and channel 8 down, SC up gives Hold, and a press with SC down does nothing. On the Pixhawk `COM_FLTMODE5` must read 11 (Land); it is in `pixhawk-takeoff.params`.
- 2026-12-18, about 03:20: **the radio's half of step 3 done, step 1 begun.** No battery, disarmed.
  - Radio: backed up and checked (`B:/DroneRadio-Backups/2026-12-18_030147/`), then `takeoff_model.yml` copied to the free slot as `MODELS/model04.yml`, hash `93e83821...6a859f` as tested; `--compare` lists that file alone, and POCKET is still the model selected. Not yet tried on the radio itself.
  - Pixhawk: all 1,207 settings saved over the Pi's lead (`data/bench-2026-12-18/pixhawk-before-package.params`, `tools/px4_params.py`). Nothing written. 26 of the package's 27 settings differ, so the take-off is not on it. Since 2026-12-13 only the two settings of finding 186, counters and the sensors' own calibration have moved.
  - **Found: the old model and the new settings must not meet.** POCKET sends SC on channel 7 and SD on channel 8; the package makes those the arm and Follow switches, so SC would arm the drone. On the flight card now.
- 2026-12-18, 13:57: **step 1 done: the take-off settings are on the Pixhawk** (the owner's yes, propellers off, no battery), over the Pi's lead with `tools/px4_params.py load`.
  - Saved first: `data/bench-2026-12-18/pixhawk-before-load-1354.params`, all 1,207, the same as at 03:20. To go back: `load` that file.
  - 26 written, restarted, 27 of 27 of the package read back. PX4 changed one more by itself: `MAN_ARM_GESTURE` 1 to 0, since an arm switch is now set, so the sticks no longer arm it. All of it: `data/bench-2026-12-18/pixhawk-after-load-1354.params`.
  - The level setting has the right sign: pitch +0.2 degrees before, **-10.1** after, the drone not moved.
  - The radio reaches the Pixhawk even while its card is open on the PC: 20 readings a second. POCKET is still selected, so **SC down would now ask for arming**. The next step is choosing TAKEOFF on the radio.
  - The switch test needs no battery: `tools/pi_bench/switch_watch.py` on the Pi records the radio's channels, the flight mode and armed.
- 2026-12-18, 13:57: the radio's beeping: its card sets the inactivity alarm to 250 minutes, and EdgeTX 2.9.0 (`mixer.cpp`) then beeps every 8 seconds until a stick moves, in USB storage too. The low-battery alarm (6.8 V) is another sound, every 10 seconds; the battery could not be read from here.
- 2026-12-18, 14:44: **TAKEOFF is the model the radio loads** (the owner asked for it to be set from here). Backed up and checked first (`B:/DroneRadio-Backups/2026-12-18_144323`), then the two files changed places: `MODELS/model00.yml`, the slot `radio.yml` selects, is now TAKEOFF (`93e83821...`), and POCKET, unchanged, is `model04.yml`. `radio.yml`, with the stick calibration, was not touched; `--compare` lists those two files alone. It loads when the USB cable comes out. Not yet seen on the radio's screen.
- 2026-12-19, 11:05 to 12:20: **the drone and the radio made ready for the first real follow** (the owner's order), everything that needs no hands:
  - **Radio:** `tools/one_button/radio/takeoff_model_one.yml` (name TAKEOFF1) in slot 1, byte for byte; TAKEOFF kept in slot 6, POCKET in slot 5. Backup before it: `B:/DroneRadio-Backups/2026-12-19_111205`. New (`make_model.py --one`): the press counts with SD down too, then Follow comes by itself 20.5 s after it; on the ground channel 8 is held down. 31 of 31 cases on the radio's firmware code.
  - **Pixhawk:** nothing written; 1,207 settings read at 11:15, equal to those after the load of 2026-12-18 (`data/bench-2026-12-19/pixhawk-1115.params`).
  - **Pi:** first51 and the released `pi-follow.txt` as the service `shirt-node`, on at power-on; after a restart ready at 16 s. Two videos of every flight ([[projects/drone/findings/finding-269-the-camera-chip-halves-its-looks|finding 269]]).
  - **Flown before the release:** `first1` (refusals a third always, first50) 12 of 12, `low32` 8 of 8; as released: `first2` **12 of 12**, `low33` **8 of 8**, `first_pi` (the real Pi, its own settings, filming) **3 of 3** ([[projects/drone/findings/finding-268-refusals-counted-a-third-while-nobody|finding 268]]).
  - **Left, with hands:** `tools/one_button/package/BENCH_TESTS.md`: the switches on the radio itself, the Pi on the drone's battery (H13), the shirt before the real camera, arm and kill with the propellers off. Then `FLIGHT_CARD.md`.
