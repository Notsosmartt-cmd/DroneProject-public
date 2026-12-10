---
title: >-
  C14: More variation in the shade of blue in training
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C14
area: data-candidate
status: open
lane: a training recipe
relationships:
  - target: "[[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not]]"
    type: derived_from
track: software
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  More variation in the shade of blue in training (hue jitter is 0.008 of the colour circle; tools/audit/scoreboard.py TRAIN)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C14: More variation in the shade of blue in training

**Status:** open (idea) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** a training recipe, no new version · **Who:** software (an agent can close it)

## Candidate

More variation in the shade of blue in training (hue jitter is 0.008 of the colour circle; `tools/audit/scoreboard.py` TRAIN)

## Evidence

Found 2026-12-09 21:55. finding 80: the Gazebo figure's back is called "not target" 62-85% at a size where rendered backs are 20-27%, and its blue is rendered without the renders' tone curve; the cause is not measured

## Tested so far

not yet: needs no render. Retrain version 3.2 batch `a` at two or three hue ranges over five seeds and score the test split, the video test and the Gazebo figure test (roadmap step 13, problem S2)

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: idea).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]]
