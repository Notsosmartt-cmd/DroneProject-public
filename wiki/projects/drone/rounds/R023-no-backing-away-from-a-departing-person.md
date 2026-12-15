---
title: >-
  R023: No backing away from a departing person
category: projects
tags: [drone, round, logic]
node: round
id: R023
seq: 23
kind: logic
status: done
when: 2026-12-10 19:08-19:26 (r023b; the first start, r023, was stopped by the app restart)
call: no gain; the option stays off
prev: "[[projects/drone/rounds/R022-gps-error-with-one-run-per-px4]]"
next: "[[projects/drone/rounds/R024-the-persons-speed-kept-while-it-rises]]"
sources:
  - "conversation"
created: 2026-12-11T00:03:55Z
updated: 2026-12-11T00:28:48Z
summary: >-
  No backing away from a departing person
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# R023: No backing away from a departing person

← [[projects/drone/rounds/R022-gps-error-with-one-run-per-px4|R022]] · [[projects/drone/rounds/rounds|all rounds]] · (latest round) →

**Kind:** logic · **Status:** done · **Call:** no gain; the option stays off

## What changes and why

Where the 2.5 m follow leaves its band ([[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]], [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]), traced on round R021b's first run: at each corner of the course the person slows, the drone closes to 1.1-1.2 m, and as the person sets off again the braking floor and the distance error still back the drone away at up to 1.25 m/s; the gap then overshoots to 4.1-4.7 m for 2-3 s before the drone catches up. Each corner costs about 1.5 s under the band and 2-3 s over it (run 1: under 6%, over 14%).

New follow option `follow_depart_hold_m_s` (`node/src/control/follow.cpp`, test `follow_holds_instead_of_backing_from_a_departing_person`): when the person's speed away from the drone is at least this (0.2 m/s) and the gap is at least `follow_depart_hold_min_m` (1.0 m), the drone holds instead of backing. Off by default; 86 tests, 759 checks pass.

## How it is judged

Sets `fol_r25_depart` (the PC's speed) and `fol_r25_depart_pi` (the Pi's speed), 3 runs each, against R020b and R021b: every run lasts, no wrong follow over 1 s, the time over 3.2 m and the worst overshoot lower, the time under 1.8 m and the nearest approach not worse. Adopted into the profile's near limits if so.

## What ran

Round `r023b`, 19:08-19:26, beside the planning of video test set 2 (Blender, light load).

## Results

| set | run | on target s | wrong s | in band | nearest / farthest m | worst |
|---|---|---|---|---|---|---|
| depart (PC speed) | 1 | 127.8 | 0.0 | 80% | 1.1 / 4.7 | 0.52 |
| depart | 2 | 100.7 | 1.0 (one switch) | 77% | 1.2 / 4.9 | 0.93 |
| depart | 3 | 151.0 | 0.3 | 79% | 1.1 / 4.8 | 0.53 |
| depart (Pi speed) | 1 | 130.0 | 0.0 | 79% | 1.0 / 5.1 | 0.73 |
| depart (Pi speed) | 2 | 7.2 | 0.0 | stopped 5 s after the start (target lost 3 s) | | |
| depart (Pi speed) | 3 | 117.8 | 0.0 | 79% | 1.1 / 5.1 | 0.73 |

Against R020b and R021b (in band 77-81%, farthest 4.5-4.7 m): no change in band, the farthest point no lower (4.7-5.1 m). The Pi-speed run 2 lost the person 5 s after the start, before any corner, so not from this option.

## Call

No gain; `follow_depart_hold_m_s` stays off (default 0). Holding still instead of backing does not shorten the overshoot: inside the set distance the person's own speed is faded out of the command (`follow_ff_fade_m`, there for a person who stops), so the drone stays still until the gap has grown back to about 2.2 m and then has to accelerate from rest. Next to try (F1): keep the person's speed in the command when it is rising (the person setting off) and fade it only when it is falling (the person stopping).

## Problems touched

[[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]], [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]].

## Outputs

`tools/audit/results/2026-12-10/chain_r023/`
