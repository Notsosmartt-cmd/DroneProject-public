---
title: >-
  R021: Version 3.5's pilot classifier in Gazebo
category: projects
tags: [drone, round, logic]
node: round
id: R021
seq: 21
kind: logic
status: done
when: 2026-12-10 13:13-13:28 (r021), 17:34-18:08 (r021b)
call: no difference in Gazebo; the offline scores decide, and they reject the pilot
prev: "[[projects/drone/rounds/R020-the-pi-speed-follow-with-and-without]]"
next: "[[projects/drone/rounds/R022-gps-error-with-one-run-per-px4]]"
sources:
  - "conversation"
created: 2026-12-10T23:09:07Z
updated: 2026-12-10T23:41:01Z
summary: >-
  Version 3.5's pilot classifier in Gazebo
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R021: Version 3.5's pilot classifier in Gazebo

← [[projects/drone/rounds/R020-the-pi-speed-follow-with-and-without|R020]] · [[projects/drone/rounds/rounds|all rounds]] · (latest round) →

**Kind:** logic · **Status:** done · **Call:** no difference in Gazebo; the offline scores decide, and they reject the pilot

## What changes and why

The adopted stack (per-second lock rule with crossing doubt, torso classifier when unsure, cover guard, tilt and turn feed-forward) with the shirt classifier swapped for the best seed of version 3.5's pilot (`shirt_cls_v3.5_pilot1_192_best`, seed 5, 192 px; sets in `ADOPT35`). Offline the pilot scores below the version 3.3 pilot ([[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|finding 106]]); this round asks whether that shows in the loop.

## How it is judged

As R011, R014 and R020: hover passes and crossings kept; the follow lasts to the end with no wrong stretch over 1 s.

## What ran

| round | set | start | end |
|---|---|---|---|
| r021 | gt5_v35 (hover) | 13:13 | 13:28 |
| r021 | gt5_look_v35 | 13:28 | stopped by the PC's stop at 13:36 ([[projects/drone/findings/finding-107-a-second-stop-under-gazebo-and|finding 107]]) |
| r021b | gt5_look_v35 | 17:34 | 17:48 |
| r021b | fol_r25_v35 | 17:49 | 17:58 |
| r021b | fol_r25_v35_pi | 17:59 | 18:08, no render running |

## Results

| set | result | wrong | classes while seen (target / not / can't tell) |
|---|---|---|---|
| hover | 5 of 5, crossings 53 of 55, backs 20 of 20 | none over 1 s | 60 / 4 / 36%; backs 4 / 0 / 96% |
| look-alike world | 5 of 5, crossings 54 of 54 | none | 61 / 4 / 36% |
| 2.5 m follow | 3 of 3 lasting (102-122 s), in band 79-81% | none over 1 s | 50 / 0 / 50% |
| 2.5 m follow at the Pi's speed | 3 of 3 lasting (100-124 s), in band 77-80% | 0.9 s at most | 48 / 1 / 51% |

Against the adopted stack: hover and look-alike the same (R011, R014: 5 of 5); the follow the same (R020: 3 of 3, in band 79-81%). Sides called "not target" 10% in hover against 0% with the adopted classifier.

## Call

Gazebo's figures do not separate the two classifiers: both hold every run. The offline tests do (finding 106), so the adopted classifier stays and version 3.5's pilot goes no further. Gazebo judges the lock and the flight, not the classifier (the gates note of every round).

## Problems touched

[[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]].

## Outputs

`tools/audit/results/2026-12-10/chain_r021/`, `tools/audit/results/2026-12-10/chain_r021b/`
