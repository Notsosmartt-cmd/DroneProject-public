---
title: >-
  Finding 92: An upper-body crop beside the whole-person crop raises the wearer's back called target from 13% to 55% on large people, with wrong accepts unchanged at 1%
category: projects
tags: [drone, finding, audit]
node: finding
id: 92
number: 92
status: recorded
when: 2026-12-10 03:00-03:15
sources:
  - "local: tools/audit/results/2026-12-10/torso_scores.txt"
created: 2026-12-10T08:26:51Z
updated: 2026-12-10T08:26:51Z
summary: >-
  Torso crop (C21): on test people at least 200 px tall the wearer's back called target rises from 13% to 55% with the whole-person and torso answers combined; wrong accepts stay at 1%; the wearer's back is also called not target 24% of the time, to be judged in Gazebo.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 92: An upper-body crop beside the whole-person crop raises the wearer's back called target from 13% to 55% on large people, with wrong accepts unchanged at 1%

*Candidate C21, scored 2026-12-10 03:00-03:15 on the test split, no render.*

## What was found

The torso pool (`torso1`, cut by `sim/shirt_render/torso_cut.py` from version 3.2 batch `a` and the version 3.3 pilot): people the detector boxed at least 200 px tall, the box's width and rows 10-58% of its height, padded to a square. Training 176 target, 629 not-target and 132 can't-tell crops; five seeds at 128 px (`cls_torso1_128`). Scored on the 215 test people of that size who also have a whole-person crop, against version 3.2's whole-person classifier (`cls_v3.2_a_128`), five seeds each, top answer.

| Who | View | People | Whole-person crop: target / not / can't tell | Torso crop | Both, the more certain answer (the node's rule) |
|---|---|---|---|---|---|
| the wearer | front | 17 | 94% / 6% / 0% | 95% / 4% / 1% | 95% / 5% / 0% |
| the wearer | side | 14 | 97% / 3% / 0% | 97% / 3% / 0% | 97% / 3% / 0% |
| the wearer | back | 17 | 13% / 6% / 81% | 54% / 24% / 22% | 55% / 24% / 21% |
| anyone else | all | 167 | 1% / 66% / 33% | 3% / 84% / 13% | 1% / 88% / 10% |
| the same cloth without the print | all | 46 | 1% / 63% / 36% | 2% / 83% / 14% | 1% / 89% / 10% |
| another print | all | 15 | 0% / 53% / 47% | 16% / 72% / 12% | 5% / 83% / 12% |

- **The gain is the back view at close range:** more than half of the wearer's backs read "target" where the whole-person crop says "can't tell" four times in five.
- **The cost to watch:** the wearer's back also reads "not target" 24% of the time with the torso crop (6% before). Under the per-second lock rule a run of those could drain the lock; the Gazebo round (R012) decides.
- Wrong accepts stay at 1% combined; the torso crop alone accepts another print from the side more often (37% of 6 side views), which the combination brings to 10%.

## Record

- `tools/audit/torso_scores.py cls_torso1_128 cls_v3.2_a_128`; output `tools/audit/results/2026-12-10/torso_scores.txt`.
- The node: `classifier_torso_model`, `classifier_torso_min_h` (200 px), `identity_rules.cpp` `torso_box` and `more_certain` (unit-tested); NCNN model `sources/downloads/yolo/ncnn/shirt_cls_torso1_128_s1_ncnn_model` (exported on the Pi), also in `~/models` on the Pi.
- Limits: 17 wearer backs, 48 wearer views in all; the test people come from the same generator as the training ones (test-only scenes and skies).

## Leads to

[[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]] (the Gazebo round R012, then more supply from version 3.5's near views), [[projects/drone/problems/L6-from-straight-behind-the-classifier-cannot-confirm|L6]].

## Links

- Index: [[projects/drone/findings/findings|all findings]]
