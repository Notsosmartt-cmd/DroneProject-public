---
title: >-
  Finding 35: A larger classifier input helps a little on crops and not at all on the video test; 192 px is the best of the sizes tried
category: projects
tags: [drone, finding, audit]
node: finding
id: 35
number: 35
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  A larger classifier input helps a little on crops and not at all on the video test; 192 px is the best of the sizes tried
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 35: A larger classifier input helps a little on crops and not at all on the video test; 192 px is the best of the sizes tried

*Section of the audit: G. Label rule and real back views (added from 16:59 the same day).*

## What was found

**A larger classifier input helps a little on crops and not at all on the video test; 192 px is the best of the sizes tried** (trainings 17:29-17:59, scored 17:59:45). The version 3.1 recipe was trained at 160, 192 and 224 px with the settings and seeds of the 128 px baseline, the stored padded-square crops resized to the input, and the threshold picked on val at each size. On the test split, means over five seeds with lowest and highest in brackets:

| | 128 px | 160 px | 192 px | 224 px |
|---|---|---|---|---|
| Targets found (107) | 89.1% (85.0-94.4) | 90.1% (87.9-92.5) | 91.8% (88.8-96.3) | 92.0% (89.7-94.4) |
| Target backs called "not target" (of 90) | 22 (16-31) | 21 (10-28) | 13 (9-17) | 14 (11-17) |
| Not-target and can't-tell crops called target (limit 2%) | 4.4% (2.9-7.1) | 6.0% (3.9-8.2) | 4.1% (3.1-5.1) | 3.8% (1.4-5.1) |
| Navy long sleeves accepted (44) | 5.2% | 5.2% | 2.2% | 3.5% |
| Targets found, stored crop under 150 px (34) | 78.2% | 80.0% | 82.4% | 85.3% |
| Top-label accuracy (827) | 85.8% | 86.6% | 86.9% | 86.9% |
| Reference clips, back views accepted (69) | 52.2% (39.1-58.0) | 59.4% (50.7-68.1) | 62.0% (55.1-75.4) | 60.3% (37.7-78.3) |

At 192 and 224 px the rendered target backs called "not target" fall in every seed, targets found rise by about 3 points (in 3 seeds of 5), and the smallest crops gain most. Wrong accepts stay where they were, above the 2% limit at every size. 160 px is no better than 128. 224 px matches 192 on the test split, costs more (3.1 times the pixels of 128 px against 2.25 times) and is less steady on the reference clips. The gain is smaller than the centre-crop comparison of finding 34 suggested (the reference clips' hazy backs go from 41% to 53% accepted, against 79% with the torso twice as large), so input size is part of it, not all. Time on the Pi was not measured.
- **On the video test** (the five 192 px models, detector at 1280 px, 18:01-18:16): no gain. Under the video test's own lock rule they pass 5 of 5 in every seed, as the 128 px models do. Under the node's rule they pass 4 of 5 in every seed and fail the back-view mark each time, like the baseline: locked on the target 87.8% of its visible time against 88.3%, worst clip holding 15.6% of its back-view time against 21.8%, no wrong locks in either. Fewer "not target" answers on back crops do not carry through to the lock, because under the cap a handful of such frames in a row is enough to drop it (finding 4). The lock rule, not the input size, is what the back-view mark waits on.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 35 | Classifier input 160, 192 and 224 px against 128 px, five seeds each, test split | target backs called "not target" 22, 21, 13, 14 of 90; targets found 89.1, 90.1, 91.8, 92.0%; safety number 4.4, 6.0, 4.1, 3.8% | trainings 17:29-17:59; scored 17:59:45 | `input_size.txt` | `docs/DATA_QUALITY_SPEC.md` point 8 (2% limit) |
| 35 | The five 192 px models on video test set 1 (detector at 1280 px), replayed with the node's lock rule, against the five 128 px models | 4 of 5 marks in every seed for both; locked on target 87.8% against 88.3%; worst back hold 15.6% against 21.8%; no wrong locks | runs 18:01-18:16; table 18:16:54 | `size_video.txt` | pass marks in `docs/VIDEO_TEST_PLAN.md`; `node/src/vision/lock.cpp` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
