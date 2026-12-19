---
title: >-
  D17: The training batch size was never tested
category: projects
tags: [drone, problem, data]
node: problem
id: D17
area: data
status: done
track: software
found_in: version 3.7's training
sources:
  - "conversation"
created: 2026-12-18T19:46:58Z
updated: 2026-12-19T07:11:24Z
summary: >-
  The training batch size was never tested
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# D17: The training batch size was never tested

## Problem and evidence

Every shirt model was trained with 256 pictures a step, and nothing in the training tests ([[projects/drone/findings/finding-230-changing-the-training-recipe-on-version|finding 230]]) changed it. It matters in two ways:

- The library picks the learning rate by itself (AdamW, 0.00143) without looking at the batch size, and multiplies the weight decay by batch / 64, so four times at 256. A smaller batch is therefore a change of recipe, not only of speed.
- With the epochs fixed, a larger training set gets more steps: 18 an epoch for version 3.2's stills, 51 with version 3.6.2's, 81 with version 3.7's (450, 1,275 and 2,025 in 25 epochs). Longer training did not help on version 3.2's stills (50 and 100 epochs, [[projects/drone/findings/finding-223-longer-training-does-not-help-the|finding 223]]), so this is not shown to matter.

## Fix

After version 3.7 is scored, two recipes on the best training set with `train_overrides` `batch` 64 and 128, nothing else changed. Inside version 3.7 the size stays at 256 for every model, so its comparisons are fair.

The torso classifier ([[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]]) belongs in the same test: its 2026-12-10 training had 1,553 pictures a pass, so 256 gave it 6 to 7 steps a pass, about 150 in all, against about 80 a pass for version 3.7's main classifier. Its retraining of 2026-12-18 keeps 256 so that only the pictures change.

## Test and pass mark

Rewritten 2026-12-18 before anything was trained: the mark of 14:47 had the real photos pass a recipe, which the project's rule does not allow (they may only stop one). Five runs each at 128 px, the node's size, batch 64 and 128 against the same five at 256, nothing else changed; weight decay follows the batch size by the library's own rule.

- **Torso classifier** (`cls_torso2_b64`, `_b128` against `cls_torso2`), judged by the pair on rendered test people 200 px and taller with version 3.7's main classifier (`tools/audit/torso_pair.py`): the wearer called "target" at least 3 points more often with the range clear of zero, strangers not 1 point or more more often with the range clear.
- **Main classifier** (`cls_q_all_b64`, `_b128` against `cls_q_all`), judged by `compare_versions.py`: at least 3 points better on the fixed rendered tests with the range clear of zero, no such loss on the module tests.
- **The real photos** stop a size on a clear loss and pass nothing. Time a run reported beside it.

## Results so far

**Torso classifier (2026-12-18, 22:25): no gain, 256 stays.** The pair with version 3.7's main classifier, five runs each, change against 256 (`tools/audit/results/2026-12-18/batch_torso.txt`):

| | 256 | 128 | 64 |
|---|---|---|---|
| Rendered: the wearer (wanted +3) | 92.9% | 93.8%, +0.9 (−0.1 to 2.3) | 93.7%, +0.9 (−0.4 to 2.2) |
| Rendered: the wearer from behind | 91.5% | 93.0%, +1.4 (−0.2 to 3.3) | 92.8%, +1.3 (−0.6 to 3.4) |
| Rendered: strangers | 1.8% | 1.9% | 1.6% |
| Real: the wearer | 67.2% | 67.8%, +0.6 (−3.6 to 4.9) | 66.8%, −0.4 (−2.8 to 1.8) |
| Real: strangers | 4.4% | 3.6%, −0.8 (−2.2 to 0.3) | 4.1%, −0.3 (−1.4 to 0.8) |

Seconds a run, on a PC that was loaded differently each time: 38 to 254 at 256, 83 to 115 at 128, 138 to 315 at 64; they say nothing about speed.

**Main classifier (2026-12-19, 02:10): not proven, 256 stays.** Version 3.7's stills at 128 px, five runs each, against 256 (`tools/audit/results/2026-12-18/batch_main.txt`):

| | 256 | 128 | 64 |
|---|---|---|---|
| Fixed rendered tests (wanted +3) | 88.0% | 88.1%, +0.1 (−3 to 3) | 89.5%, +1.5 (−1 to 5) |
| Version 3.6's job test | 90.4% | 91.2%, +0.8 (−2 to 4) | 92.8%, +2.3 (0 to 6) |
| Version 3.7's test | 89.5% | 91.5%, +1.9 (−1 to 6) | 92.0%, +2.5 (−1 to 6) |
| Real photos | 65.2% | 64.5%, −0.7 (−6 to 5) | 66.7%, +1.6 (−3 to 7) |

64 is ahead on all four, nowhere clearly; its one clear part, the wearer from behind (+8.3, 1 to 19, 65 crops), is one of ten looked at. Time a run: 2.5 to 5 minutes at 256, 4.4 to 7 at 128, about 5 at 64, on a PC loaded differently each time. If a later version wants it settled: ten runs a side at 64.

## History

- 2026-12-18, 14:47: found when the owner asked whether the batch size had been taken into consideration. It had not been tested.
- 2026-12-18, 19:50: the torso classifier added to the test, after the owner asked about its batch size.
- 2026-12-18, 22:25: the torso classifier's half scored: no gain from 64 or 128.
- 2026-12-19, 02:10: the main classifier's half scored: no mark met. The batch size stays 256 for both classifiers.
