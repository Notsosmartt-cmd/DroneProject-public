---
title: >-
  Finding 180: The validation cap leaves the broad alternate-print false accepts high
category: projects
tags: [drone, finding, audit]
node: finding
id: 180
number: 180
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T04:56:15Z
updated: 2026-12-13T04:56:15Z
summary: >-
  The validation cap leaves the broad alternate-print false accepts high
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 180: The validation cap leaves the broad alternate-print false accepts high

## What was found

Joined the saved five-checkpoint v3.5 threshold audit to the frozen crop indexes. At validation-capped thresholds the broad v3.2 test still accepted 128 of 275 definite alternate-print negatives across seeds, or 46.5%. The pilot test accepted 11 of 110 (10.0%). Both are at or above the next pilot's goal of under 10%. Before capping, the corresponding values were 192/275 and 34/110. Ambiguous alternate-print crops are counted separately.

| Definite-label group at 2–4 m | Pilot test crops | Separate validation crops | Broad v3.2 test crops |
|---|---:|---:|---:|
| Alternate-print negative | 5 | 19 | 0 |
| Blank matching cloth negative | 5 | 32 | 0 |
| Target | 6 | 9 | 0 |

The five near alternate-print test crops represent five stills in four scenes. The validation group has 19 crops across 18 stills in six scenes. The near target validation group has nine crops across nine stills in five scenes, despite 155 total target crops in validation. The capped settings accepted 24 of 30 near pilot targets and 28 of 45 near validation targets over the five checkpoints. These denominators separate the number of source crops from repeated checkpoint scores.

## Record

`tools/audit/operating_point_roles.py` joined scores by scene, still, file and label for every split and seed. It read the saved inference from [[projects/drone/findings/finding-173-a-validation-only-2-percent-cap|173]]. The output is `sources/downloads/v35_validation_operating_point/role_slices.csv`. No renders, training or new probability inference were needed.

## Leads to

[[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]] and [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]]. Keep a broad held-out alternate-print comparison and build enough distinct near samples to judge the planned change. A near slice of five test crops cannot establish the intended false-accept rate.
