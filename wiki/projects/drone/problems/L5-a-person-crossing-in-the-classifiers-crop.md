---
title: >-
  L5: A person crossing in the classifier's crop drops the lock
category: projects
tags: [drone, problem, lock]
node: problem
id: L5
area: lock
status: done
lane: replay, then Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T10:19:38Z
summary: >-
  A person crossing in front of the target inside the classifier's crop: 30 of 111 crossings dropped the lock, 11 handed it over for under 1 s (finding 79)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L5: A person crossing in the classifier's crop drops the lock

**Status:** done (identity_skip_covered, R013) · **Area:** lock · **Tested first in:** replay, then Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

A person crossing in front of the target inside the classifier's crop: 30 of 111 crossings dropped the lock, 11 handed it over for under 1 s (finding 79)

**2026-12-10 ([[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]], [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]]):** with the crop matched, under the per-frame rule 6 of 18 crossings dropped the lock for "not target" (the target 84-100% covered for under a second, the crop reading the other person at 0.8-1.0) and these ended all 5 runs; under the per-second rule 0 of 28 did.

## Fix

Skip the classifier's answer while another track's box overlaps the locked box by more than a set share (the overlap is already worked out for `crossing_doubt`). In the stills: candidate 10

## Test and pass mark

Crossings with a drop: under 5 in 100; no takeover over 1 s

## History

- Entered 2026-12-09 from the roadmap's register (state then: not built).
- 2026-12-10: measured again in rounds R008 and R009. Under the per-frame rule this is now what ends the hover runs; the per-second rule rides it out. The broken track that follows a crossing is its own page, L10.
- 2026-12-10: round R010: under the per-second rule 0 of 42 crossings dropped the lock. The tracker now marks a track as covered while a nearer one lies over it (`Track::covered`); skipping the classifier's answer for a covered track, the fix written here, can use that mark. Still to fly under the per-frame rule.
- 2026-12-10: round R011: under the default rule no crossing dropped the lock in the hover set (53 of 53). The skip-covered option (`identity_skip_covered`) is flown in round R018 for the per-frame comparison only.
- 2026-12-10: round R013 (finding 96): `identity_skip_covered` lets the per-frame rule keep 53 of 53 crossings (5 of 5 runs). Done; off by default, since the default per-second rule does not drop at crossings (R011).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
