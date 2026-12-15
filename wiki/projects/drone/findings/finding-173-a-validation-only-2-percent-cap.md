---
title: >-
  Finding 173: A validation-only 2 percent cap fails to transfer to the broader test
category: projects
tags: [drone, finding, audit]
node: finding
id: 173
number: 173
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T04:27:58Z
updated: 2026-12-13T04:27:58Z
summary: >-
  A validation-only 2 percent cap fails to transfer to the broader test
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 173: A validation-only 2 percent cap fails to transfer to the broader test

## What was found

For each existing v3.5 pilot checkpoint, picked the lowest threshold that accepted at most 2% of the 1,394 non-target and ambiguous validation crops in val1. The exact cutoff rejects ties at the boundary. It accepted 27 negatives for every seed. Then scored the original pilot test and the wider v3.2 test without using either test to choose the threshold.

| Test set | Saved target recall | Capped target recall | Saved false accepts | Capped false accepts |
|---|---:|---:|---:|---:|
| v3.5 pilot, 46 positives and 363 negatives per seed | 89.6% | 71.7% | 5.56% | 1.87% |
| v3.2 test, 211 positives and 1,104 negatives per seed | 79.0% | 63.7% | 10.22% | 3.93% |

Five-seed averages. Two of five capped thresholds still exceeded 2% on the pilot test and all five exceeded 2% on v3.2. Capped thresholds ranged 0.431–0.782 across seeds. Omitting a single validation scene changed the seed 3 cutoff over 0.623–0.812. The profile fails D3's combination of the test error limit and target recall at least as high as before. Calibration by itself has not solved the broader false-accept problem.

## Record

`tools/audit/validation_operating_point.py` used all five saved `cls_v3.5_pilot1_192` weights, 155 validation positives, and existing labels. Output per-crop scores, checkpoint hashes, scene sensitivity and class counts in `sources/downloads/v35_validation_operating_point/`. The guard returned exit 0. `test_validation_operating_point.py` checks tied probabilities and the zero-accept budget. No deployed threshold changed.

## Leads to

[[projects/drone/problems/D3-wrong-accepts-are-over-the-2-percent|D3]], [[projects/drone/problems/D2-too-few-training-targets-and-thresholds-picked|D2]] and [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]]. Keep the frozen test sets and use validation scenes and realistic negative categories that better represent the deployment failure cases.
