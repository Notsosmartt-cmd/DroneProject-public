---
title: >-
  R018: The lens tilt and the turn feed-forward at the goal's turn limit, and the engage distance
category: projects
tags: [drone, round, logic]
node: round
id: R018
seq: 18
kind: logic
status: done
prev: "[[projects/drone/rounds/R017-the-evidence-floor-and-the-held-state]]"
when: 2026-12-10 07:25-07:54
call: adopted into the goal's limits
next: "[[projects/drone/rounds/R019-figures-that-turn-at-most-90-degrees]]"
sources:
  - "conversation"
created: 2026-12-10T12:55:33Z
updated: 2026-12-10T13:09:12Z
summary: >-
  The lens tilt and the turn feed-forward at the goal's turn limit, and the engage distance
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R018: The lens tilt and the turn feed-forward at the goal's turn limit, and the engage distance

← [[projects/drone/rounds/R017-the-evidence-floor-and-the-held-state|R017]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R019-figures-that-turn-at-most-90-degrees|R019]] →

**Kind:** logic · **Status:** done · **Call:** adopted into the goal's limits

## What changes and why

Round R016 changed the turn limit, the tilt and the feed-forward together. Here the tilt and the feed-forward at the goal's 60 deg/s, with the engage distance of [[projects/drone/problems/F8-the-follow-engages-on-a-person-35|F8]]; queue round `r014`.

## How it is judged

Against the same follow without them (`fol_r25_base`, flown in this round) and R011.

## Results

[[projects/drone/findings/finding-101-the-lens-tilt-and-the-turn|finding 101]].

## Call

**Adopted** into `sim/flight_profile.json`'s near limits and both config files: [[projects/drone/problems/L8-the-yaw-loop-and-the-trackers-shift|L8]] done; [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]] and [[projects/drone/problems/F8-the-follow-engages-on-a-person-35|F8]] improved, their own tests (a crossing-path course, a far start) not flown.

## Problems touched

[[projects/drone/problems/L8-the-yaw-loop-and-the-trackers-shift|L8]], [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]], [[projects/drone/problems/F8-the-follow-engages-on-a-person-35|F8]]

## Outputs

- `tools/audit/results/2026-12-10/chain_r014/`
