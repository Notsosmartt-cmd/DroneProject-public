---
title: >-
  C21: The classifier throws away the close view: a look at the torso at full size
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C21
area: data-candidate
status: done
lane: a training recipe
track: software
blocked_by: ""
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
created: 2026-12-10T05:48:01Z
updated: 2026-12-10T10:57:13Z
summary: >-
  The whole-person crop leaves a back view about 25 px of readable print. An upper-body crop gives 5.3 times the pixels when the person is large in the picture: of 68 back views over 200 px, 44 would carry 80 px or more against 1 now. Needs a new pool cut from stills on disk, no render.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C21: The classifier throws away the close view: a look at the torso at full size

**Status:** done (adopted, R014) · **Who:** software (an agent can close it); waits for the owner's yes (a new pool cut from version 3.2's stills; no render) · **Area:** data candidate · **Proposed for:** a pool cut from existing stills (no render), then the next version

## Candidate

A second crop for the classifier when the person is large in the picture: the upper body (shoulders to hips, both sleeves) at the picture's own scale. Training crops for it can be cut from the stills already rendered (their frames and label passes are kept), so it needs a new pool but no render. Labels come from the same readable-print rule at the larger scale, under which most back views show enough lettering to be labelled.

## Evidence

The whole-person crop spends most of its 128 px on legs and background. An upper-body crop (0.75 m of a 1.72 m person) gives the print (1.72 / 0.75)² = 5.3 times the pixels, but only when the picture holds them: a person under 128 px across in the picture has no more to give.

Counted 2026-12-10 from the crop indexes of version 3.2 batch `a` and the version 3.3 pilot, the wearer seen from behind (120° or more from facing the camera), readable print in pixels at the classifier's scale:

| Person's box in the picture | Back-view crops | Readable print now (median) | With an upper-body crop (median) | With 80 px or more now | With an upper-body crop |
|---|---|---|---|---|---|
| under 80 px | 62 | 25 | 25 | 3 | 3 |
| 80-128 px | 126 | 28 | 28 | 5 | 5 |
| 128-200 px | 93 | 25 | 41 | 0 | 17 |
| 200 px and more | 68 | 22 | 101 | 1 | 44 |

Over all 349 back views: 146 carry 30 px or more now (the firm-label mark) and 9 carry 80 px (the mark proposed for backs, C2); with an upper-body crop 215 and 69. Side views: 128 of 397 at 80 px now, 219 with it. At the follow goal the person is about 570 px tall, larger than any of these.

Earlier evidence that scale matters: on the reference clips a torso twice as large raised accepted back views from 35% to 79% (audit finding 34).

Limits: the count takes the print's pixels from the label pass and scales them; no upper-body crop has been cut or scored. 69 back views with 80 px are enough for a first read, not for a final model; the supply for that is the near band of version 3.5 (C13).

## Tested so far

Not yet. First step, no render: cut upper-body crops from version 3.2 batch `a`'s stills into a pool of their own, count how many back views pass the label rule, train five seeds, and score back views by distance.

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers and the simulation rounds (finding 85).
- 2026-12-10: the owner said yes to the pool, cut from stills already rendered, no render.
- 2026-12-10: pool `torso1` cut (no render), five seeds trained, scored offline (finding 92: the wearer's back called target 13% -> 55%, wrong accepts 1%); the node can run it (`classifier_torso_model`); Gazebo round R012 queued.
- 2026-12-10: round R012: as the more certain answer it drained the lock in Gazebo ([[projects/drone/findings/finding-094-in-gazebo-the-torso-crops-more|finding 94]]); the node now uses it only where the whole crop can't tell (R012b).
- 2026-12-10: round R014 ([[projects/drone/findings/finding-097-used-only-where-the-whole-crop|finding 97]]): adopted with `classifier_torso_mode=when_unsure`; the close follow confirms the wearer from behind 48% of the time.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]]
