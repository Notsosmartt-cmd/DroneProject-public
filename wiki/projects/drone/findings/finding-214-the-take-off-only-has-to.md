---
title: >-
  Finding 214: The take-off only has to get the drone up: the Pi finds the wearer and corrects height and distance
category: projects
tags: [drone, finding, audit]
node: finding
id: 214
number: 214
status: recorded
sources:
  - "tools/one_button/cases/sixty.json"
  - "tools/one_button/cases/hand2.json"
  - "node/src/control/first_look.hpp"
created: 2026-12-16T10:07:48Z
updated: 2026-12-16T10:07:48Z
summary: >-
  The take-off only has to get the drone up: the Pi finds the wearer and corrects height and distance
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 214: The take-off only has to get the drone up: the Pi finds the wearer and corrects height and distance

*Measured 2026-12-16, 00:50-05:07 EST, in the simulator, on the drone fitted to the flight logs. No flight. Problem S28.*

## The question

The owner, 2026-12-16: the take-off does not have to hit a height or a place; "as long as the drone gets in the sky and can start scanning is fine, the pi can do the detection and re-calibration once it is up". Does that hold with the barometer's measured error and a GPS that wanders?

## The take-off alone: 60 flights, all faults mixed

Drawn from one seed and written before the first flew (`tools/one_button/cases/sixty.json`): battery 11.0-12.6 V, three turning responses, barometer error, wandering GPS in three of four, wind to 5 m/s with gusts, ground tilted up to 5 degrees, GPS late in one of five. Asked for 1.5 m.

| Mark (the owner's, set before) | Result |
|---|---|
| 1 to 3 m high once settled | 58 of 60; the two others touched 3.06 and 3.21 m |
| Within 3 m of the start | 60 of 60; middle 1.35 m, worst 2.63 m in the air, 2.81 m at the landing |
| Never over 25 degrees | 60 of 60; worst 20.8 |
| Landed upright, motors off | 60 of 60 |

Mean height in the hover: 1.53 to 2.67 m, middle 2.03 m, so about half a metre over the one asked, as in [[projects/drone/findings/finding-210-three-settings-stop-the-slide-and|finding 210]].

**Four were flown again, for faults of the test, not of the drone.** `mix_01` was flown before the simulator's stored fence was set aside. In `mix_54` Gazebo crashed at the start, in `mix_58` it gave no sensor data; neither left the ground. `mix_50` tilted 57 degrees *after* touching down: it had landed on the edge of the 4 m plate that stands for sloping ground (2.05, 2.01 m from its middle) and dropped off. The plate is 16 m now. The first tries are kept in `sim/flights/takeoff/sixty_set_aside/`.

## With the Pi's hand-over: 12 flights

The wearer stands still 4 to 9 m away in any direction, turned any way, with another person near; 4 m/s wind in some (`cases/hand2.json`). Follow on in the hover; 75 s.

| | Result |
|---|---|
| Good | 11 of 12 (the rule set before: 11 or more, none nearer than 1 m, never the wrong person) |
| Wearer first seen | 0 to 12 s; once 32 s |
| Height once settled (asked 2.0 m) | 1.74 to 2.23 m, middle 2.04 m |
| Distance once settled (asked 2.5 m) | 2.35 to 2.77 m, middle 2.53 m |
| Nearest | 1.58 m |
| Wrong person followed | never |

The twelfth went up and held still: [[projects/drone/problems/F19-in-wind-the-hand-over-once-lost|F19]].

## Decision

**Adopted, 2026-12-16 11:55: the take-off only has to get the drone up; the Pi then finds the wearer and corrects distance and height. This is the standard way to start a follow.** The marks set beforehand are all met on one build (`shirt_node_first6`), at 15 looks a second and 0.15 s of delay (the real camera: 14, and 0.11 to 0.14 s), no camera freeze in any flight:

| Set | Mark | Result |
|---|---|---|
| `hand6`, 12 hand-overs | 11 of 12, none nearer than 1 m, never the wrong person | **12 of 12**, nearest 1.58 m; height 1.85 to 2.19 m, distance 2.43 to 2.86 m |
| `cross_first6`, 6 walk-backs | 1.0 m over the head in each | **6 of 6**, 1.37 to 1.46 m; one lost the wearer afterwards (35 s) and held, as it should |
| `norm_first6`, 6 ordinary follows | all last, 70% in band, 1.0 m | **6 of 6**, 76 to 84% in band, nearest 1.62 m over the ground |

It took four tries (`hand3` 10 of 12, `hand4` 11 but the walk-back failed, `hand5` 9 of 12); each ended in faults found and repaired, and no mark was changed. The settings are in `node/config/bench.conf` (`first_look_deg_s`, `first_look_s`, `first_approach_m_s`, `engage_height`) and on the Pi since 10:27. **Not released for the real drone:** the take-off package (`package3`) is judged by itself, and a wearer who walks during the hand-over has not been flown. The history is in finding 219.

The tries before it, with each fault found and its repair: [[projects/drone/findings/finding-219-the-tries-of-the-hand-over|finding 219]]. The package and what is left: its last entries.

## What this does not show

- A wearer who walks during the hand-over.
- Corrected 2026-12-16, 09:40: this list said the detector's speed on the camera's chip was not measured. It was, on 2026-12-12 ([[projects/drone/findings/finding-153-the-camera-chip-gives-14-results|finding 153]]: 14 results a second), and every flight here ran at that rate. What was missing was the age of a result, now measured ([[projects/drone/findings/finding-216-the-camera-chips-answer-is-95|finding 216]]). The hand-overs up to `hand4` and `package2` flew with no delay; from `hand5` on they have 0.15 s.
- The simulated person and grass are easier to see than real ones.
- The level trim and the camera's angle belong together ([[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]]). Neither is set on the drone.

## Record

`sim/flights/takeoff/sixty`, `sixty_set_aside`, `hand1`, `hand2` (on this PC); `tools/one_button/takeoff_case.py`; `node/src/control/first_look.hpp`.
