---
title: >-
  Finding 11: The node crops for the classifier differently from training
category: projects
tags: [drone, finding, audit]
node: finding
id: 11
number: 11
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The node crops for the classifier differently from training
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 11: The node crops for the classifier differently from training

*Section of the audit: C. Flight code (`node/`).*

## What was found

**The node crops for the classifier differently from training.** Training and every Python score pad the person box to a square (`effects.square`), so the whole person is in the 128 px input. `node/src/vision/detector.cpp:96-133` adds a 10% margin, resizes the short side to 128 and cuts the centre square, so a standing person loses head and legs and is seen about twice as large. Same model, same crops, both ways (without the node's 10% margin):

| | Padded square, as trained | Centre crop, as in the node |
|---|---|---|
| Version 3.1 test: top-label accuracy | 87.8% | 77.9% |
| Version 3.1 test: can't-tell crops called target | 6.9% | 18.2% |
| Version 3.1 test: targets found / not target accepted | 89.7% / 2.0% | 84.1% / 2.5% |
| Real crops accepted, all 253 | 80.2% | 84.6% |
| Real fronts / sides / backs | 94.7 / 84.6 / 49.3% | 91.5 / 72.3 / 81.2% |

20.6% of the answers on the test split change. Real back views are accepted far more often when the torso is enlarged, which suggests the sleeve lettering is too small at 128 px in the padded crop; a crop or input size chosen for that is worth a proper experiment with matching training data.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 11 | Node crop against training crop | 20.6% of test answers change; top-label accuracy 87.8 to 77.9%; can't tell called target 6.9 to 18.2% | 16:38:44 | `classifier_crop_check.txt` | `node/src/vision/detector.cpp:96-133` against `effects.square` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
