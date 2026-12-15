---
title: >-
  C19: People cut by the frame or half hidden are rare in the stills
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C19
area: data-candidate
status: open
lane: a data version
track: software
blocked_by: ""
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
created: 2026-12-10T05:48:01Z
updated: 2026-12-10T08:01:13Z
summary: >-
  Only 11 of 302 test targets are under half visible and none is cut by the frame, while the close follow cuts the feet on 6-26% of frames and the head on 4-16%.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C19: People cut by the frame or half hidden are rare in the stills

**Status:** open (in version 3.5, agreed 2026-12-10) · **Who:** software (an agent can close it); waits for D1 · **Area:** data candidate · **Proposed for:** the next version (proposed as an addition to 3.5)

## Candidate

Stills where the frame cuts the person at the feet, the head or one side, and where a trunk or another object hides part of them, with a label rule for what still shows. The close follow and the forest both produce these.

## Evidence

The same scores by the share of the person visible: under 0.5 visible 60% target on 11 crops; 0.7-0.85 on 17 crops; 0.95 and more on 231. In the follow at 2.5 m behind (rounds R004 to R007) the frame cut the feet on 6-26% of frames and the head on 4-16% (`ladder_report.txt`). The renders aim the camera at the group, so a person at the frame's edge is an accident there. Goes with [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]] (near views).

## Tested so far

Not yet.

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers and the simulation rounds (finding 85).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]]
