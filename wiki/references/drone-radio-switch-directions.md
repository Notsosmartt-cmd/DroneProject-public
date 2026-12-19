---
title: Drone Radio Switch Directions (RadioMaster Pocket)
category: references
tags: [drone, radio, bench]
sources:
  - "conversation"
  - "Manuals/Pocket_A1.8.pdf"
  - "Manuals/RadioMaster-Pocket-beginners-guide.pdf"
created: 2026-12-19T18:40:00Z
updated: 2026-12-19T18:40:00Z
summary: >-
  What the owner means by up and down on SB and SC, and what each position sends to the Pixhawk: up is the end by the joysticks, the opposite of the printed field card
provenance:
  extracted: 0.9
  inferred: 0.1
  ambiguous: 0.0
base_confidence: 0.9
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Drone radio switch directions (RadioMaster Pocket)

**The owner's words: "up" is the end of the lever nearest the joysticks, "down" is the far end, by the antenna.** Use these words with the owner. The radio's firmware (EdgeTX), the model files and the field card of 2026-12-19 use them the other way round: their "down" (`SB2`, `SC2`) is the end nearest the joysticks.

| Control | The owner's position | Where it is | Firmware and card | Channel | What the drone does |
|---|---|---|---|---|---|
| SC (right lever) | **up** | by the joysticks | `SC2`, "down" | 6 at 1749 | **LAND** |
| SC | middle | | `SC1` | 6 unchanged | normal |
| SC | down | by the antenna | `SC0`, "up" | 6 unchanged | normal |
| SB (left lever) | **up** | by the joysticks | `SB2`, "down" | 6 at 2005 | automatic (Position) |
| SB | middle | | `SB1` | 6 at 1494 | Altitude |
| SB | down | by the antenna | `SB0`, "up" | 6 at 982 | Stabilized |

SA (left) and SD (right) are buttons that lock in and light up. With the light off, SA reads 982 on channel 5: kill off. What each sends with the light on, and the SE press, are in the bench test of the same day ([[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]]).

## How it was measured

- 2026-12-19, about 13:29: the owner moved SC, then SB, through every position with model TAKEOFF1 loaded. The Pi recorded the Pixhawk's radio channels over TELEM2 at 20 a second (`tools/pi_bench/switch_watch.py`; on the Pi `~/switch_test/one_press_131116.log`). Battery out, propellers off.
- It agrees with the QGroundControl check of 2026-12-07 in the [[projects/drone/drone-build-tracker|build tracker]], which also uses the owner's words: SB up Position, middle Altitude, down Stabilized. SC had no job then.
- The manual (`Manuals/Pocket_A1.8.pdf`, page 1) and the photo in `Manuals/RadioMaster-Pocket-beginners-guide.pdf`, page 3, show where the switches are; neither says which end sends what.

## Links

- The radio's logic: [[projects/drone/plan/one-button-takeoff|the one-button take-off]].
