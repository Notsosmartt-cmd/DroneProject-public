---
title: >-
  Finding 232: Brighter shirt in training lifts the brightest real third without a loss; darker pictures and the camera look do not help the real photos
category: projects
tags: [drone, finding, audit]
node: finding
id: 232
number: 232
status: recorded
sources:
  - "conversation"
created: 2026-12-17T16:21:00Z
updated: 2026-12-17T16:21:00Z
summary: >-
  Training tests T7 and T8 on version 3.2's stills: the cloth step raises the brightest real cloth third from 62 to 67% with no loss on the fixed tests, the whole real score unchanged; darker pictures make the darkest real third worse (57 to 53%); the camera look wins 2 to 8 points on renders seen through it and loses 5.3 on the phone photos as they are
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 232: Brighter shirt in training lifts the brightest real third without a loss; darker pictures and the camera look do not help the real photos

## What was found

T7 and T8 of the [[projects/drone/plan/training-tests|training tests]]: steps done on the training pictures of version 3.2's stills only (`sim/shirt_render/view_steps.py`; the pools untouched), today's training settings, five runs each, against `cls_t_ref5` (today's recipe, seeds 1 to 5). Marks written before the run: T7 the fixed tests no loss and, on the real photos, the brightest cloth third and the darkest crop third not below the others; T8 through the camera look no loss on the fixed tests.

**T7, the cloth brighter (`cls_t_bright`, every crop with blue cloth, gain 1.2 to 1.9).** Fixed tests −1.9 single (−6 to 1), +0.4 averaged; real photos +3.8 single (−2 to 9), +0.7 averaged. On the real photos (averaged models) the brightest cloth third goes from 62% to **67%**, no longer below the others (71, 65); the whole stays at 67%: the gain in the bright third is paid for a little in the other two. Meets its half of the mark (cloth); it does not touch the dark crops (56%), which it was not meant to.

**T7, the crops darker (`cls_t_dark`, a third darkened by 0.6 to 0.9) and both (`cls_t_both`).** The darkest real crop third gets worse, not better: 57% to 53% (dark) and 49% (both); the real photos −1.9 and −3.1 averaged; the module test −2.5 and −1.9. Fails. The real misses in dark crops are not about the brightness itself (inferred: those crops are the shaded and backlit scenes, where the phone's noise, contrast and white balance differ as well).

**T8, the camera look (`cls_t_cam`, half the training pictures through `tools/camera_look.py`, gain 1 to 8).**

| averaged models | v3.1 test as is / through the look | v3.2 test | v3.3 pilot test | real photos (phone) |
|---|---|---|---|---|
| today's recipe | 90.8 / 87.5 | 83.6 / 68.5 | 77.8 / 67.5 | 65.6 / 65.8 |
| with the camera look | 92.7 / 89.7 | 84.2 / 76.7 | 73.4 / 71.6 | 61.1 / 64.6 |

Through the look it gains on every rendered test (+2.2, +8.2, +4.1): it meets its mark, and most of what the look costs a model trained without it (finding 228: 5 to 12 points) comes back. On the phone photos as they are it loses 5.3 (−9 to −1, averaged; compared on the scoreboard's measure, 70.4 to 65.2) and lets more real strangers over its cut-off (1.5% against 0.7%); through the look −1.2. The phone photos are three times as sharp as the drone camera's pictures, so "as they are" is not what the drone sees; but no real picture from the drone's own camera with the wearer is labelled, so the gain on real pictures cannot be shown.

## Record

- 09:52 to 11:18: `bash tools/chain_training_tests_t7t8.sh`, NVIDIA lane, exit 0. Output: `tools/audit/results/2026-12-17/training_tests_t7t8.log` and `training_tests_t7t8.txt`.
- The cloth step's fixed gain was set on version 3.2's crops. On version 3.6.2's, whose cloth is brighter already (median 38.6% against 30.5%), it overshoots (53.7%, 39% of crops over 60%; real median 43.5%). For step 6 the step got an aimed form: the gain brings each crop's cloth to a brightness drawn from 33 to 58% (medians after: 40.4% on 3.2, 41.8% on 3.6.2, none over 60%). Its test added to `view_steps.py`.

## Leads to

- [[projects/drone/plan/data-version-3-7|Data version 3.7]] row 7: the cloth's brightness is worth rendering (the step lifts the bright third); the dim stills in that row are not supported and drop out of it. [[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]], [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]].
- [[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]]: the look in training passes on renders; whether it is taken up needs a judgement on which real pictures stand for the drone's.
- Step 6 of the training tests: the cloth step (aimed) and the camera look on `base36`.
