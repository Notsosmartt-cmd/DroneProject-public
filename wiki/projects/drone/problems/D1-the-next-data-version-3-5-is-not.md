---
title: >-
  D1: The next data version (3.5) is not agreed
category: projects
tags: [drone, problem, data]
node: problem
id: D1
area: data
status: in-progress
lane: a data version
track: software
blocked_by: ""
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T08:01:13Z
summary: >-
  The next data version is not agreed. Waiting for it: the level head (candidate 1), the back-view label rule (2), a validation batch (3), camera places weighted by what was flown (5), a second video test set (6), crossings in the crop (10), near views for the goal (13), the same c
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# D1: The next data version (3.5) is not agreed

**Status:** in progress (agreed 2026-12-10, every row but row 6) · **Area:** data · **Tested first in:** a data version · **Who:** software (an agent can close it); waits for the owner's yes on version 3.5's table

## Problem and evidence

The next data version is not agreed. Waiting for it: the level head (candidate 1), the back-view label rule (2), a validation batch (3), camera places weighted by what was flown (5), a second video test set (6), crossings in the crop (10), near views for the goal (13), the same cloth without print (15)

## Fix

One bundle, version 3.5, proposed to the owner with its "Proposed improvements" table; pilot before full

## Test and pass mark

The loop's stations 2 to 6 against version 3.2's figures

## History

- Entered 2026-12-09 from the roadmap's register (state then: proposal written 2026-12-09 at the owner's request (`sim/shirt_render/synthetic_data/v3.5_2026-12-09_near_follow_bundle/MANIFEST.md`); nothing rendered; waits on the owner's yes on its table).
- 2026-12-10: agreed: the owner's yes, 2026-12-10: version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21). Generator work, smoke, calibration and pilot follow under the iteration loop.
- 2026-12-10 13:22: version 3.5's pilot trained, scored and flown: worse offline, the same in Gazebo ([[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|finding 106]], [[projects/drone/findings/finding-110-the-lock-needs-no-target-answer|finding 110]]); no full batch. Waiting for the owner's choice of what the next version (3.6) changes.
- 2026-12-11: what a next version would carry, from findings 117 and 118: the near band, the flown places and the other prints kept; row 3's back-view rule dropped or changed; a larger validation batch (C3). Waiting for the owner.
- 2026-12-11: the proposal for the next version is written: [[projects/drone/plan/data-version-3-6|data version 3.6]] (proposed; waits for the owner's yes).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
