---
title: >-
  One-button take-off
category: projects
tags: [drone, plan, px4, radio, takeoff]
id: one-button-takeoff
sources:
  - "conversation (the owner, 2026-12-12: press a button, then it hovers at the height wanted; yes, simulate it)"
  - "local: tools/one_button/"
created: 2026-12-12T21:05:00Z
updated: 2026-12-12T21:05:00Z
summary: >-
  The switch set-up for a take-off at one press, as flown in the simulator, and what must be true before the real drone gets it.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# One-button take-off

**Status:** flown in the simulator ([[projects/drone/findings/finding-164-one-button-take-off-works-in|finding 164]]); **nothing is set on the real drone.** Asked for by the owner, 2026-12-12: one press, the drone arms, climbs to the height wanted and hovers, then the follow can start.

## Who does what

The Pixhawk does it alone: it arms, climbs and holds still with its own sensors and GPS, and balances the drone. The Pi is needed only for the follow. The detector can run from before take-off.

## The switches

| Switch on the Pocket | Channel | Does |
|---|---|---|
| SA (as now) | 5 | Kill |
| SB (as now) | 6 | Stabilized / Altitude / Position |
| **Take-off: the button that springs back** | 6 and 7 | see the rule below |
| **Follow: a two-position switch** | 8 | on: the Pi steers; off: Hold |
| **SC down: Land** (2026-12-17) | 6 and 8 | lands where it is (PX4's Land, no flying home), Follow off; over everything but the kill |

**The rule for the button.** A press counts only when the throttle is at the bottom, SB is on Position and Follow is off, and only once. After it the radio sends Takeoff on channel 6 and "arm" on channel 7 for 20 s, then Hold on channel 6. Moving SB off Position gives the modes back to SB and frees the button for the next flight.

**Why not a plain switch:** left on, it makes the drone climb 2 m more each time the follow ends, and it could start the drone when the radio connects.

## In flight

1. Throttle at the bottom, SB on Position, Follow off. Press. About 10 s later it hovers at 2 m.
2. Follow on. Follow off: it stays where it is.
3. To take over: move a stick quickly, or put **the throttle in the middle first** and then move SB. With the throttle at the bottom Position mode starts to land.
4. Down: **SC down.** It lands where it is and stops the motors (simulator: 6 to 8 s from 2 m, median 0.25 m from where SC went down, 1.2 m at most in wind; 24 of 24 upright, motors stopped). SC up again gives Hold; a press counts only with SC up.
5. Kill only in an emergency: it drops.

If the follow has ended by itself (the wearer lost), switch Follow off and on again.

## Settings

Pixhawk (not applied): `COM_FLTMODE2` 10 (Takeoff), `COM_FLTMODE3` 4 (Hold), `RC_MAP_ARM_SW` 7, `RC_MAP_OFFB_SW` 8, `MIS_TAKEOFF_ALT` 2.0. Leave `COM_ARM_SWISBTN` at 0.

**`RC_MAP_ARM_SW` switches off arming by the sticks,** so these settings come only after the manual flights are done.

Radio: the file is `tools/one_button/radio/takeoff_model.yml`, tested on the radio's own firmware code ([[projects/drone/findings/finding-215-the-drafted-radio-logic-would-have|finding 215]]); not on the radio yet. The first draft of this table had the 20 s as a duration, which would have locked the pilot out of SB during the climb.

| Logical switch | Function | Meaning |
|---|---|---|
| L1 | throttle below -95 | at the bottom |
| L2 | Sticky: set by the button being up | it has been seen released |
| L3 | AND: L1, SB on Position; and Follow off | ready |
| L4 | AND: L3, L2; and SC up | a press would count |
| L5 | Edge: the button going down; and L4 | a good press |
| L6 | Sticky: set by L5, reset by SB not on Position | latched |
| L7 | AND: L6, L6; delay 20 s | the take-off is over |
| L8 | AND: L6, not L7; and not L12 | taking off (Takeoff mode) |
| L9 | AND: L6, not L7; delay 0.2 s | arm, just after the mode, the full 20 s whatever the mode |
| L10 | AND: L6, L6; delay 20.5 s | Follow may start |
| L11 | AND: L6, not L10 | Follow held back |
| L12 | Sticky: set by SC down, reset by L5 | Land asked since the press: no Takeoff mode again until a new press |

Channel 6: SB; replaced by -17% (Hold) while L6; replaced by -50% (Takeoff) while L8. Channel 7: -100%, +100% while L9. Channel 6 replaced by +50% (Land, 1756 us) while SC is down, over the others. Channel 8: the Follow switch, -100% while L11 or SC down. Check each on QGroundControl's radio page, propellers off.

## What the flights of 11 to 14 December add

The owner, 2026-12-15: no more hardware tests or flights by hand first. The next real flight is this take-off, flown before that in the simulator on a copy of the drone made from the flight logs and videos.

| From the logs and videos | For the take-off |
|---|---|
| The hover command goes from 0.50 to 0.61 as the battery falls from 12.4 to 10.2 V ([[projects/drone/findings/finding-190-hover-throttle-follows-the-battery-voltage|finding 190]]) | the simulated drone and the settings have to cover that range |
| The barometer reads 1 to 3 m low near the ground; the autopilot's height was off by 0.35 m or more in eight of nine flights ([[projects/drone/findings/finding-201-against-the-videos-the-autopilots-height|finding 201]], [[projects/drone/findings/finding-202-flight-34-climbed-when-px4s-ten|finding 202]], [[projects/drone/findings/finding-191-measured-from-the-video-the-autopilot|finding 191]], [[projects/drone/findings/finding-192-the-barometer-reads-1-to-3|finding 192]]) | the climb and the hover are tested with that error ([[projects/drone/problems/S27-the-simulated-barometer-has-none-of-the|S27]]) |
| GPS was accepted in 2 of 27 indoor logs ([[projects/drone/findings/finding-193-gps-position-was-accepted-in-2|finding 193]]) | open sky; in simulation, GPS of that quality and GPS that arrives late |
| The simulated drone answers more sharply than the logs suggest ([[projects/drone/findings/finding-194-the-simulated-qav250-turns-more-sharply|finding 194]]) | flown over a range of responses |

The model itself is [[projects/drone/problems/S7-the-qav250-model-is-built-from-estimates|S7]]. The test of the take-off itself is [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]].

## Before the real drone

Changed 2026-12-15 by the owner: no hover by hand first. The take-off is tested here and the next real flight uses what was tested.

1. The take-off and hover flown in the simulator on the drone's own model with the measured faults, and passed ([[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]], after [[projects/drone/problems/S7-the-qav250-model-is-built-from-estimates|S7]] and [[projects/drone/problems/S27-the-simulated-barometer-has-none-of-the|S27]]). This takes the place of a steady hover by hand.
2. The frozen settings and the radio's file on the drone, tried with the propellers off: every switch, every wrong press, the radio switched on with the button held, the radio switched off, the kill ([[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]], with the props-off part of [[projects/drone/problems/H4-failsafe-and-range-checks-are-owed|H4]]).
3. Open sky and GPS accepted before the press. Without a position the Pixhawk refuses Takeoff.
4. One press in an open place, the owner 8 big steps ahead of the nose, anyone else behind them, the radio in hand, a phone filming from a fixed place. Follow only on a later flight.
   - "Nobody within 10 m" stood here until 2026-12-16. It was a cautious figure written before the drift was measured and is in no program. The owner had it taken out: a distance like that cannot be judged in the field, and standing in front lets the picture correct the height. 8 big steps are about 6 m; the most the simulated take-off strayed is 2.63 m in the air and 2.81 m at the landing, 60 take-offs ([[projects/drone/findings/finding-214-the-take-off-only-has-to|finding 214]]).
