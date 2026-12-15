---
title: >-
  Finding 95: Wider hue jitter in training gives 2-4 points more targets at matched wrong accepts on the newer test splits, a small gain partly inside the seed spread
category: projects
tags: [drone, finding, audit]
node: finding
id: 95
number: 95
status: recorded
when: 2026-12-10 03:29-05:15
sources:
  - "local: tools/audit/results/2026-12-10/hue_operating_point.txt"
created: 2026-12-10T09:59:14Z
updated: 2026-12-10T09:59:14Z
summary: >-
  Hue jitter 0.06 instead of 0.008: targets found at 2% wrong accepts 0.740 -> 0.760 (v3.2 test) and 0.708 -> 0.752 (v3.3 pilot test), level on v3.1; the reference clips' backs 45% -> 64%. Small, partly inside the seed spread; trained beside the default for version 3.5.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 95: Wider hue jitter in training gives 2-4 points more targets at matched wrong accepts on the newer test splits, a small gain partly inside the seed spread

*Candidate C14 (problem D4), trained 03:29-03:39 and scored 04:55-05:15 on 2026-12-10, no render.*

## What was found

Version 3.2 batch `a` at 128 px, five seeds each, the hue jitter of training widened from 0.008 of the colour circle to 0.03 and 0.06 (recipes `cls_v3.2_a_hue03`, `cls_v3.2_a_hue06`). Targets found at a fixed share of wrong accepts (`tools/audit/operating_point.py`):

| Test split | Hue 0.008 (as trained) | 0.03 | 0.06 |
|---|---|---|---|
| v3.1 test, at 2% / 5% wrong | 0.837 / 0.890 | 0.832 / 0.877 | 0.839 / 0.879 |
| v3.2 test | 0.740 / 0.814 | 0.752 / 0.826 | 0.760 / 0.827 |
| v3.3 pilot test | 0.708 / 0.798 | 0.732 / 0.807 | 0.752 / 0.822 |

At each model's own threshold hue 0.06 finds more targets and accepts more look-alikes (safety number on v3.2 test 7.1% -> 9.7%), so the threshold, not the model, moves most of that. On the 2026-12-03 reference clips (reference only) back views accepted 45% -> 64%: the real shirt's shade differs from the renders', and a wider jitter covers it better.

## Record

- Output: `tools/audit/results/2026-12-10/hue_operating_point.txt`; scoreboard `sim/shirt_render/runs/audit/scoreboard/cls_v3.2_a_hue03_128`, `_hue06_128`.
- Limits: the seed spread on the v3.3 pilot test is about 10 points; the Gazebo figure test was not flown.

## Leads to

[[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]], [[projects/drone/problems/D4-the-classifier-may-be-reading-the-exact|D4]]: hue 0.06 is trained beside the default for the version 3.5 pilot (`cls_v3.5_pilot1_hue06`).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
