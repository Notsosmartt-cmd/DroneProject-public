---
title: >-
  Finding 215: The drafted radio logic would have locked the pilot out for up to 20 seconds
category: projects
tags: [drone, finding, audit]
node: finding
id: 215
number: 215
status: recorded
sources:
  - "tools/one_button/radio/make_model.py"
  - "tools/one_button/radio/takeoff_test.cpp"
  - "tools/one_button/radio/test_model.sh"
created: 2026-12-16T10:07:48Z
updated: 2026-12-16T10:07:48Z
summary: >-
  The drafted radio logic would have locked the pilot out for up to 20 seconds
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 215: The drafted radio logic would have locked the pilot out for up to 20 seconds

*Found 2026-12-16, 05:00 EST, by running the radio's own firmware code on the PC. Nothing was written to the radio. Problem S29.*

## What was done

The Pocket's firmware is EdgeTX commit `1fdb58ba`. Its source was built in Ubuntu and the take-off model read and run by that code: its file reader, its logical switches, its mixer, its clock (`tools/one_button/radio/test_model.sh`). Sixteen cases: the good press, the seven wrong presses of [[projects/drone/findings/finding-164-one-button-take-off-works-in|finding 164]], the pilot taking over, a second try, Follow asked for early, the kill, flying by hand, and one whole flight recorded.

## What was found

The logic as drafted in [[projects/drone/plan/one-button-takeoff|the plan]] fails 7 of the first 15 cases. The new one passes all 16.

| Draft | What would have happened |
|---|---|
| The 20 s as a *duration* | **The pilot moves SB in the climb and nothing happens** until the 20 s are over: in this firmware a duration runs on after its switch has gone |
| The same | A second try within the 20 s gets only what is left of the first one's, and goes to Hold in the middle of the climb |
| The button as a plain switch | Held down while the throttle comes to the bottom, or while SB comes to Position, or while the radio is switched on: it takes off |
| Follow not held back | Follow switched on in the climb is ended by the change from Takeoff to Hold |
| Arm at the same moment as the mode | The arm channel could reach the Pixhawk before the Takeoff mode |

The program that plays the radio in the simulated flights had none of these faults, because it was written as the logic was *meant*. That is why the flights did not show them.

## What changed

Times are delays now, which end the moment their switch goes; the button counts only as it goes down, and only after it has been seen released once. Eleven logical switches instead of five (`tools/one_button/radio/make_model.py` explains each). The model is a copy of the one in use: sticks, kill, protocol and receiver number are unchanged.

## What this does not show

- The physical button: that SE is the one that springs back, and which way is "down", are from the radio's settings and to be seen on the radio ([[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]]).
- The radio link and the receiver.
