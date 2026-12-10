---
title: >-
  S1: Camera, heights and follow distance were set in ten places that disagreed
category: projects
tags: [drone, problem, simulator]
node: problem
id: S1
area: simulator
status: done
lane: a written rule, Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  The camera, the heights and the follow distance were set in about ten places and disagreed: Gazebo flew PX4's level 99.7-degree camera, the renders the AI Camera's 66.3 degrees (a person 1.8 times larger); hover at 2.5 m, follow at 5 m, renders 2-13 m (finding 80)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S1: Camera, heights and follow distance were set in ten places that disagreed

**Status:** done (done; the baseline sets are to be flown again with it) · **Area:** simulator · **Tested first in:** a written rule, Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

The camera, the heights and the follow distance were set in about ten places and disagreed: Gazebo flew PX4's level 99.7-degree camera, the renders the AI Camera's 66.3 degrees (a person 1.8 times larger); hover at 2.5 m, follow at 5 m, renders 2-13 m (finding 80)

## Fix

Done 2026-12-09: one profile (`sim/flight_profile.json`, `tools/flight_profile.py`) read by the Gazebo camera, the node's configs, the truth tools, the follow test and its marks; `--check` compares them and names the gaps in the stills

## Test and pass mark

`--check` all in step; the Gazebo camera reports fx 979.89 px; first synced follow: true boxes and detected boxes 16 px apart on a person about 330 px tall

## History

- [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]]: the profile's working follow distance set to 2.5 m behind at 2 m up (`goal: r25`), the owner's try.
- Entered 2026-12-09 from the roadmap's register (state then: done; the baseline sets are to be flown again with it).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]]
