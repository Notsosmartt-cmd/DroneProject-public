---
title: >-
  Finding 233: On the full training set the brighter shirt gains 6 points on the real photos in single runs; the camera look adds nothing
category: projects
tags: [drone, finding, audit]
node: finding
id: 233
number: 233
status: recorded
sources:
  - "conversation"
created: 2026-12-17T17:45:00Z
updated: 2026-12-17T17:45:00Z
summary: >-
  Training tests step 6 on base36 (versions 3.2 and 3.6.2): the cloth step aimed at the real brightness gives +6.0 on the real photos in single runs (1 to 12) and +1.7 averaged (−2 to 6), no loss on the rendered tests; with the camera look as well +3.1 and +1.6, and through the look it is not better on renders either
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 233: On the full training set the brighter shirt gains 6 points on the real photos in single runs; the camera look adds nothing

## What was found

Step 6 of the [[projects/drone/plan/training-tests|training tests]]: what held after T1 to T8, on `base36` (`cls_p_all`: version 3.2's stills and version 3.6.2's batch, today's training settings, version 3.6's back stills in), five runs each, averaged, against `cls_p_all`.

| against `cls_p_all` | fixed rendered tests | real photos | module test | back views |
|---|---|---|---|---|
| cloth step, single runs (`cls_t_all_bright`) | −0.6 (−4 to 3) | **+6.0 (1 to 12)** | +1.1 | +4.3 |
| cloth step, averaged | +0.8 (−2 to 3) | +1.7 (−2 to 6) | +0.2 | +3.1 |
| cloth step and camera look, single runs (`cls_t_all_bright_cam`) | −2.3 (−6 to 2) | +3.1 (−2 to 8) | −1.0 | −4.9 |
| the same, averaged | +0.5 | +1.6 | −0.9 | −2.2 |

1. **The cloth step (aimed at the real brightness, `sim/shirt_render/view_steps.py`)** raises the real photos in single runs with the range clear of zero and costs nothing on the renders; averaged the gain shrinks to +1.7, within chance. On the real photos (averaged) the brightest cloth third goes from 57% to 60%, the darkest crop third from 57% to 59%. The verdict by `compare_rules.json` is "not proven" (a pilot needs 7 points). It is a training setting with no render; whether it becomes standard is in "For the owner" of [[projects/drone/plan/data-version-3-7|data version 3.7]], next to row 7, which would render the cloth that bright in the first place.
2. **The camera look adds nothing here.** Averaged and scored through the look, against `cls_p_all`: version 3.1's test 92.5 against 95.7, version 3.2's 81.2 against 77.1, version 3.3's pilot 78.9 against 79.3 (−3.2, +4.1, −0.4). On the phone photos +1.6 averaged with the cloth step, the same as the cloth step without it. On `base32` it had gained 2 to 8 through the look ([[projects/drone/findings/finding-232-brighter-shirt-in-training-lifts-the|finding 232]]); with version 3.6.2's stills in, whose look is nearer the camera's already, the gain is gone. Not taken up.
3. **The cut-off stays lax with version 3.6.2's stills:** each model's own cut-off (0.12 to 0.30) lets 4 to 6% of real strangers through (version 3.2's stills alone: 0.5 to 1%). The cloth step does not change that; it is the subject of the cut-off test (version 3.7 row A3).

## Record

- 11:20 to 12:44: `bash tools/chain_training_tests_step6.sh`, NVIDIA lane, exit 0. Output: `tools/audit/results/2026-12-17/training_tests_step6.log` and `training_tests_step6.txt`.
- The node's whole chain on the real clips follows with the averaged models brought to today's answer scale (`tools/audit/one_scale.py`, `tools/audit/real_chain_models.sh`).

## Leads to

- [[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]]: the look in training is not taken up; scoring through it stays (`tools/audit/score_through_look.py`).
- [[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]]: the cloth's brightness matters on the full set as well.
