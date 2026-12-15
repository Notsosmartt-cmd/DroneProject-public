---
title: >-
  R019: Figures that turn at most 90 degrees a second
category: projects
tags: [drone, round, simulator]
node: round
id: R019
seq: 19
kind: simulator
status: done
prev: "[[projects/drone/rounds/R018-the-lens-tilt-and-the-turn-feed]]"
when: 2026-12-10 07:54-08:08
call: no difference; S4 done
next: "[[projects/drone/rounds/R020-the-pi-speed-follow-with-and-without]]"
sources:
  - "conversation"
created: 2026-12-10T13:09:12Z
updated: 2026-12-10T16:24:35Z
summary: >-
  Figures that turn at most 90 degrees a second
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R019: Figures that turn at most 90 degrees a second

← [[projects/drone/rounds/R018-the-lens-tilt-and-the-turn-feed|R018]] · [[projects/drone/rounds/rounds|all rounds]] · (latest round) →

**Kind:** simulator · **Status:** done · **Call:** no difference; S4 done

## What changes and why

[[projects/drone/problems/S4-the-figures-turn-on-the-spot|S4]]: the figures turned 180 degrees on the spot in a second. `make_world.py --turn-rate 90` and `TURN=90` in `tools/scene_phase6.sh` give a world with turns at most 90 deg/s; queue round `r015`.

## How it is judged

The hover set against R011.

## Results

[[projects/drone/findings/finding-102-figures-that-turn-at-most-90|finding 102]].

## Call

No difference for the lock; [[projects/drone/problems/S4-the-figures-turn-on-the-spot|S4]] done (the turning part; the crossing-path course belongs to F3). The slower world stays an option, not the default, so earlier rounds stay comparable.

## Problems touched

[[projects/drone/problems/S4-the-figures-turn-on-the-spot|S4]]

## Outputs

- `tools/audit/results/2026-12-10/chain_r015/`
