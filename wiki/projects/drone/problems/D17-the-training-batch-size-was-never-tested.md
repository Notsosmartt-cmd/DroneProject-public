---
title: >-
  D17: The training batch size was never tested
category: projects
tags: [drone, problem, data]
node: problem
id: D17
area: data
status: found
track: software
found_in: version 3.7's training
sources:
  - "conversation"
created: 2026-12-18T19:46:58Z
updated: 2026-12-18T19:46:58Z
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

## History

- 2026-12-18, 14:47: found when the owner asked whether the batch size had been taken into consideration. It had not been tested.
- 2026-12-18, 19:50: the torso classifier added to the test, after the owner asked about its batch size.
