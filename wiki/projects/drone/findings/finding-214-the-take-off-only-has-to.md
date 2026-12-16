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

It took four tries (`hand3` 10 of 12, `hand4` 11 but the walk-back failed, `hand5` 9 of 12); each ended in faults found and repaired, and no mark was changed. The settings are in `node/config/bench.conf` (`first_look_deg_s`, `first_look_s`, `first_approach_m_s`, `engage_height`) and on the Pi since 10:27. **Not released for the real drone:** the take-off package (`package3`) is judged by itself, and a wearer who walks during the hand-over has not been flown. The history below is kept as it was written.

Pending (2026-12-16 05:15). The rule is met, and the hand-over is in `node/config/bench.conf` on the PC. It becomes the standard when the node with it also passes the two older courses: the wearer walking back at the drone (6 flights, 1.0 m or more over the head in each) and the ordinary follow (6 flights, all lasting, 70% or more in band, never nearer than 1.0 m). Until then the Pi keeps its present copy.

**05:35: not passed.** In the third flight with the wearer walking back, the drone went over their head with only 0.39 m (the other two: 1.38 and 1.60 m). The cause is a change made for the hand-over: the escape climb forgot how fast the wearer was coming whenever the distance went from their feet to their head, and that happens just as somebody walks up. The climb came 0.4 s late. Now the speed is kept and only the jump is taken out (`node/src/control/escape_climb.hpp`, unit test with the recorded distances). Both courses and the 12 hand-overs are flown again from the start with it (`cross_first3`, `norm_first3`, `hand3`); the numbers above are from the build with the fault.

**06:40, the PC stopped at 05:43-06:07 (bugcheck 0x119) and the sets were resumed.** Walk-back course with the repaired climb: four flights that lasted, 1.28, 1.39, 1.45 and 1.52 m over the head. The other two lost the wearer within 10 s. In those two, and in no other flight of the course, old or new, the simulated camera stood still for up to 1.7 and 3.1 s: the PC, not the node. `tools/audit/picture_gaps.py` now checks every flight for it, good ones too; the two are flown again and the first tries kept (`sim/flights/places/cross_first3_stalled/`).

The same check on the hand-overs above: **all 12 of `hand2` had such gaps** (5 to 27 over half a second each), so the 11 of 12 came under worse pictures than meant, and the one that failed (F19) may owe its losses to them.

**07:00, the 12 hand-overs again (`hand3`): 10 of 12, so the rule (11) is not met.** All 12 kept following, none nearer than 1.61 m, never the wrong person; two settled at 2.33 and 1.68 m, outside 2.0 +- 0.3. The walk-back course on the same build: 5 good flights of 5, 1.28 m or more over the head.

The height error was a fault in the node, and the real drone would have had it. The picture gives the true height within a few centimetres. It was compared with one of the autopilot's heights (its local position) and the difference was then taken off another one (the height over home). Home is set at arming while the barometer drifts, so the two differ by a fixed amount each flight, up to 0.23 m here. Over the 12 flights that difference explains the error (correlation 0.97). Both now use the same height (`read_alt_m` in `node/src/main.cpp`). The earlier follow flights did not show it: their simulated barometer had no such drift.

The repaired build takes every test from the start with the same marks: `hand4`, `cross_first4`, `norm_first4`, then `package1`. It is the third try of the hand-over; each earlier one ended in a fault found and repaired, not in a changed mark.

**08:24, everything on `shirt_node_first4`: not standard yet.** The marks were not changed.

| Set | Mark | Result |
|---|---|---|
| `hand4`, 12 hand-overs | 11 of 12 | 11 of 12, met; nearest 1.40 m, never the wrong person |
| `norm_first4`, 6 ordinary follows | all last, 70% in band, 1.0 m | met: 74.7 to 82.5% in band, nearest 1.62 m over the ground |
| `cross_first4`, 6 walk-backs | 1.0 m over the head in all | **not met: 0.33 m in one flight**, 1.37 m or more in the other five; one lost the wearer at 13.6 s |
| `package1`, 3 take-offs | as the 60 | 3 of 3 safe |
| `package1`, 3 hand-overs | as the hand-overs | **2 of 3: one flew on at 1.07 m** and came to 1.11 m from the wearer |

The miss in `hand4` (hand_01) never armed: PX4 stopped answering 16 s in, before any take-off. A simulator fault; it counts as a miss all the same.

Both failures are faults in the node, neither flight had a camera freeze, and the real drone could have had either:

1. **The picture's height was given up for good** (`pkg_hand_07`). The autopilot's height drifted 1.9 m low and the picture held the true height at 2.2 m all the while. Then the autopilot's height came back 1.5 m in about 12 s. Once the two were more than 0.6 m apart every picture was left out, for the rest of the flight. Now pictures that agree with each other for 1 s are taken over, but only when they say the drone is lower than believed, so that it goes up. The other way stays blocked: a wearer who crouches looks like a drone that is too high, and it would go down on them. So a swing of the barometer the other way can still leave the drone too high.
2. **The climb over a wearer walking up came too late** (`place_gps_200_250_1`). Two pictures were skipped, then the distance changed its way of measuring twice in a row. Too few distances were left to take a speed from, and the climb came with the wearer 1.43 m away instead of about 2.1. Now the last three distances are always kept, and after skipped pictures the drone looks that much further ahead. Replayed over the recorded flights this adds no climb; looking further ahead always (0.7 s instead of 0.6) would have doubled the needless climbs of the ordinary follow, 4 to 8.

Each fault has a test made from its recording, which the old code fails (933 checks pass now). Build `shirt_node_first5` takes every test from the start: `cross_first5`, `package2`, `hand5`, `norm_first5`.

**09:21, build `shirt_node_first5`:** `cross_first5`, the walk-backs: 6 of 6, 1.38 to 1.52 m over the head (mark 1.0), all ran to the end. The one in the air at the PC's stop of 08:39 was flown again (`cross_first5_cut_off/`). One of the six (`place_nogps_200_250_3`) had a camera freeze of 0.55 s and is to be flown again by the rule for stalled flights, pass or not. `package2`, `hand5` and `norm_first5` follow.

**10:20, `package2` and `hand5`: not standard.** `package2`: 3 of 3 take-offs safe, 3 of 3 hand-overs good (still without the camera's delay). `hand5`, the first with 0.15 s of delay: **9 of 12, not met** (11 wanted). No camera freeze in any.

| Flight | What happened |
|---|---|
| hand_06 | came to 0.73 m: climbed from a wearer who stood still, after the feet left the picture |
| hand_07 | the same after 31 s of good following; lost the wearer and gave up |
| hand_09 | rushed at the wearer at 2.1 m/s, climbed, lost them |

Two faults in the node and one in the test:

1. **The height's jumps were read as speed.** When the picture's height first comes into use, and when it is taken anew (this morning's repair), every distance worked out from the height jumps too, by up to 1.5 m. The follow took that for a wearer walking away at 1.5 m/s and ran after them (hand_09), the climb for a wearer running up (hand_07). Now the speeds are forgotten at each jump.
2. **The drone's tipping was read as coming nearer** (hand_06, and part of 09). With the feet out of the picture the box grows when the drone tips. Now the climb also wants the box to get wider, at least a quarter as fast as the closing speed means. Replayed over the recorded flights: all 60 real approaches of the walk-back course still start the climb at the same picture, 3 of the 4 false ones are gone, the same for any share from 0.2 to 0.4.
3. **The test ran at half the camera's rate.** The simulated delay was slept through in the thread that does the looking, so 0.15 s of it left 7.5 looks a second, not the chip's 14. This holds for every follow flight with `vision_extra_delay_s`, also those called "at the chip's speed" (round `chip14`, finding 163): they were stricter than the real camera. Now the result is held back while the next picture is worked on; 15 looks a second (the simulated camera draws 30, so 10 or 15 are to be had).

Build `shirt_node_first6` (943 checks) takes every test from the start, the same marks: `hand6`, `cross_first6`, `norm_first6`, `package3`. The follows of `norm_first5` were stopped after one flight.

## What this does not show

- A wearer who walks during the hand-over.
- Corrected 2026-12-16, 09:40: this list said the detector's speed on the camera's chip was not measured. It was, on 2026-12-12 ([[projects/drone/findings/finding-153-the-camera-chip-gives-14-results|finding 153]]: 14 results a second), and every flight here ran at that rate. What was missing was the age of a result, now measured ([[projects/drone/findings/finding-216-the-camera-chips-answer-is-95|finding 216]]). The hand-overs up to `hand4` and `package2` flew with no delay; from `hand5` on they have 0.15 s.
- The simulated person and grass are easier to see than real ones.
- The level trim and the camera's angle belong together ([[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]]). Neither is set on the drone.

## Record

`sim/flights/takeoff/sixty`, `sixty_set_aside`, `hand1`, `hand2` (on this PC); `tools/one_button/takeoff_case.py`; `node/src/control/first_look.hpp`.
