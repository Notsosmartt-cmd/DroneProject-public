---
title: >-
  Finding 164: One-button take-off works in the simulator when the button is locked out in the air
category: projects
tags: [drone, finding, audit]
node: finding
id: 164
number: 164
status: recorded
sources:
  - "conversation"
created: 2026-12-12T21:00:34Z
updated: 2026-12-12T21:00:34Z
summary: >-
  One-button take-off works in the simulator when the button is locked out in the air
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 164: One-button take-off works in the simulator when the button is locked out in the air

*2026-12-12 12:44-15:59, rounds `t1` to `t4` of `tools/one_button/`. PX4 1.18 in the simulator gets a pilot's radio channels (not mode or arm commands), with the real drone's saved radio-loss, companion-loss and speed settings. The stock simulated quad, no wind. The design it led to: [[projects/drone/plan/one-button-takeoff]].*

## What was measured

Heights are the simulator's true ones unless marked (PX4).

| Case | Flights | What happened |
|---|---|---|
| Normal press | 6 | 1.8 m after 10-11 s, hover at 1.97-2.00 m, under 0.10 m sideways in about 20 s, landed by throttle |
| No GPS | 1 | refuses to arm |
| GPS lost in the hover | 1 | after about 5 s comes straight down, lands |
| Radio lost in the climb, the hover, the follow | 1 each | holds 5 s, lands |
| Pi stopped in the follow | 1 | Hold within about 2 s, at the same height |
| Kill at 1.3 m | 1 | motors off, falls at 4.2 m/s |
| Throttle stick moved quickly, in the hover and in the follow | 1 each | Position mode, the pilot has it |
| A stick moved before lift-off | 1 | Position mode, never leaves the ground, disarms |
| Take-off switch off in the air, mode switch on Stabilized | 2 | stays armed ("Disarming denied: not landed") |

**Three dangers of a switch that stays on:**

| Case | Flights | What happened |
|---|---|---|
| Take-off on when the radio link starts, PX4 reading the arm channel as a button (`COM_ARM_SWISBTN` 1) | 3 of 3 | **arms and takes off by itself** about 2 s later |
| The same with it read as a switch (0, the real drone's value) | 1 | stays off |
| Follow switched off with take-off still on | 1, twice in it | **climbs about 2 m each time**: Takeoff means 2 m above where the drone is |
| Take-off chosen again in the air | 2 | climbs about 2 m more |

**With the radio's logic in place** (the mode channel rests on Hold 20 s after the press; the button works only with the throttle down, the mode switch on Position and Follow off, once until the mode switch is moved): Follow off left the drone at its height in 3 of 3 (round `t2`), and in 3 of 3 long flights (round `t4`) all seven wrong presses were ignored, with a landing and a second take-off.

## What this does not show

- How this drone will fly: it has not yet hovered steadily by hand ([[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]]).
- Wind, a tilted or rough take-off place, a weak motor, a flat battery.
- The logic ran in a program that plays the radio, not in the radio itself.
- Most cases were flown once.
- In rounds `t1` to `t3` and the first flight of `t4` the test called it hovering as soon as PX4 reported Hold, at about 1.4 m ([[projects/drone/problems/S16-one-button-test-reports-hover-before-reaching|S16]]); the figures above come from the true position 5 s later.

## Record

- `tools/one_button/` (`run.sh`, `one_button_test.py`, `ready.py`, `score.py`); scores in `tools/audit/results/2026-12-12/one_button/`; flights in `sim/flights/one_button/`.
- A first batch of 19 did not start: an earlier flight had left GPS fusion off in PX4's saved settings. The test now sets it.

## Leads to

[[projects/drone/plan/one-button-takeoff]].
