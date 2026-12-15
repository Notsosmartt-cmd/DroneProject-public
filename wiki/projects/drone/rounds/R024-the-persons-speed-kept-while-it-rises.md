---
title: >-
  R024: The person's speed kept while it rises
category: projects
tags: [drone, round, logic]
node: round
id: R024
seq: 24
kind: logic
status: done
when: 2026-12-10 19:28-19:45
call: a small gain at most; the option stays off
prev: "[[projects/drone/rounds/R023-no-backing-away-from-a-departing-person]]"
next: "[[projects/drone/rounds/R025-the-node-on-its-config-files-alone]]"
sources:
  - "conversation"
created: 2026-12-11T00:28:48Z
updated: 2026-12-11T06:58:04Z
summary: >-
  The person's speed kept while it rises
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# R024: The person's speed kept while it rises

## What changes and why

R023 showed the overshoot after each corner comes from the fade: inside the set distance the person's speed is left out of the command, so the drone waits at rest while the person sets off. New option `follow_ff_rise_m_s` (`node/src/control/follow.cpp`, test `follow_keeps_the_speed_of_a_person_setting_off`): when the person's speed away from the drone has risen by more than 0.2 m/s over the last 0.4 s, it is added in full; it still fades while it falls (a person stopping). Off by default; 87 tests, 760 checks pass.

## How it is judged

Sets `fol_r25_rise` and `fol_r25_rise_pi`, 3 runs each, against R020b, R021b and R023: in band above 81%, the farthest point under 4.5 m, the nearest not under 1.0 m, every run lasting, no wrong follow over 1 s.

## What ran

Round `r024`, 19:28-19:45, beside the planning of video test set 2.

## Results

| set | run | on target s | wrong s | in band | nearest / farthest m |
|---|---|---|---|---|---|
| rise (PC speed) | 1 | 122.6 | 0.0 | 82% | 1.2 / 4.7 |
| rise | 2 | 100.2 | 1.1 (one switch) | 78% | 1.2 / 5.0 |
| rise | 3 | 150.1 | 0.0 | 80% | 1.2 / 4.6 |
| rise (Pi speed) | 1 | 122.3 | 0.0 | 80% | 1.1 / 4.9 |
| rise (Pi speed) | 2 | 15.8 | 1.0 | stopped after 16 s (target lost) | |
| rise (Pi speed) | 3 | 116.2 | 0.0 | 80% | 1.1 / 4.8 |

Against R020b, R021b and R023 (77-81%, farthest 4.5-5.1 m): in band 78-82%, within the spread of those rounds. The second Pi-speed run stopped early for the second round running (R023: 7 s, here 16 s), both in its first 20 s with a tracker switch; R020b and R021b's second Pi-speed runs lasted.

## Call

A small gain at most, inside the run-to-run spread; `follow_ff_rise_m_s` stays off. Neither R023 nor R024 moved the overshoot (farthest 4.6-5.1 m): the drone accelerates at 2 m/s2 at most, and the turn at each corner (up to 55 deg/s here) points the camera away first. The early stops of the second Pi-speed run go to the evaluation of found problems.

## Problems touched

F1, F2.

## Evaluation of the problems found in the chain (2026-12-11)

The chain: version 3.5's pilot (render, train, score; finding 106), rounds R020-R024, video test set 2 (finding 116). Each problem found on the way, with the call:

- **P6** (the adopted stack only in the test scripts): open, first in Ready. The drone's config would identify by colour; it also carries the first run of the node with both classifiers on the Pi.
- **D10** (the video test's older lock rule, no torso classifier): open, second. Finding 116 (no lock at 2.5 m) must be read again with the node's own pipeline before it changes the data plan.
- **L11** (the second Pi-speed run stopping early, twice): open, third; a log read.
- **P5** (the chain failing on its own scripts): open; a dry run before the long steps, before the next data chain.
- **D9** (version 3.5's 14 changes never tested one at a time): open; recipe ablations, no render; before the next version is proposed.
- **S14** (no print look-alike, ideal camera in Gazebo): open; no wrong lock was seen on video either, so after the above.
- **S13** (the torso crop on the Gazebo figure): open; last, the lock held regardless.
- **F9** (the follow fails under GPS error): waiting for the owner's yes on the ground-flow or fence-only design.
- **D8** (video clips without a camera place): fixed during the chain, done.

## Outputs
