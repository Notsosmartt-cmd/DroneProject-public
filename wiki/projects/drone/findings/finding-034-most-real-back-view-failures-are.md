---
title: >-
  Finding 34: Most real back-view failures are in the video filmed through hazy glass, and they fall when the print is larger in the input
category: projects
tags: [drone, finding, audit]
node: finding
id: 34
number: 34
status: recorded
when: 17:16
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Most real back-view failures are in the video filmed through hazy glass, and they fall when the print is larger in the input
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 34: Most real back-view failures are in the video filmed through hazy glass, and they fall when the print is larger in the input

*Section of the audit: G. Label rule and real back views (added from 16:59 the same day).*

## What was found

**Most real back-view failures are in the video filmed through hazy glass, and they fall when the print is larger in the input** (17:16). Over the saved model and the ten seed models, the answers on real back crops are:

| Real back crops | Target | Can't tell | Not target |
|---|---|---|---|
| IMG_2415, clear glass (26 crops) | 64% | 16% | 19% |
| IMG_2416, hazy glass (43 crops) | 22% | 25% | 52% |

Twelve back crops are called "not target" by at least 80% of the models; eight of them are one 4-second stretch of the hazy video. With the node's centre crop, which shows the torso about twice as large (finding 11), the saved model accepts 79% of the hazy back crops instead of 35% and 85% of the clear ones instead of 73%; hazy side views fall from 81% to 63%. So the lettering is there in the real back crops but too small or too washed out at 128 px with the whole person in the square. What follows: the classifier's input needs more pixels on the print without losing the rest of the person (a larger input with the padded square is the first thing to try; finding 35), and the classifiers are sensitive to washed-out contrast. This changes the reading of finding 20: the 49.3% is two videos, 73% and 35%.
- **The owner's direction the same evening:** these clips were filmed as a reference for modelling the shirt and the person. They are not a test set, no plan waits on new footage, and the renders are not to be tuned to copy them. From here on they are a reference line beside the simulated tests, and findings 22 and 24 (no real crops of other people; one recording day) are facts about that reference, not work to be done.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 34 | Real back crops by video, saved model and ten seed models | "not target" 19% through clear glass (26 crops), 52% through hazy glass (43 crops); 12 crops by at least 80% of models | 17:16:18 | `real_backs_breakdown.txt` | videos described in `sources/downloads/target_shirt_2026-12-03/MANIFEST.md` (git-ignored) |
| 34 | Saved model, padded square against the node's centre crop, by video | hazy backs accepted 35 to 79%; clear backs 73 to 85%; hazy sides 81 to 63% | 17:16:18 | `real_backs_breakdown.txt` | finding 11 |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
