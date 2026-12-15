---
title: >-
  Finding 170: Wider hue jitter changed v3.5 reference ranking and acceptance differently
category: projects
tags: [drone, finding, audit]
node: finding
id: 170
number: 170
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T03:34:50Z
updated: 2026-12-13T03:34:50Z
summary: >-
  Wider hue jitter reduced false accepts at saved thresholds and improved mean ranking at a matched error rate on the reviewed reference crops.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 170: Wider hue jitter changed v3.5 reference ranking and acceptance differently

## What was found

Compared the five existing v3.5 default hue 0.008 checkpoints and the five hue 0.06 checkpoints at 192 px. Both runs use the same val1 crop batch. The new 202-crop reference subset in [[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|166]] has 69 target, 80 not-target and 53 ambiguous crops. All files passed the saved SHA-256 check and were used only for inference.

| Measure | Default hue | Wider hue |
|---|---:|---:|
| Target accepted at saved validation threshold | 75.7% | 73.3% |
| Not-target accepted at saved validation threshold | 22.3% | 18.0% |
| Ambiguous accepted at saved validation threshold | 8.7% | 6.8% |
| Three-class top-label agreement | 59.9% | 62.4% |
| Reference target acceptance at 2% wrong acceptance | 47.0% (36.2–60.9%) | 53.6% (47.8–59.4%) |
| Reference target acceptance at 5% wrong acceptance | 55.7% (52.2–62.3%) | 58.3% (53.6–63.8%) |

Means over five paired seeds. The final two rows sweep scores on this reference set and combine not-target and ambiguous as negatives, matching the operating-point diagnostic. They do not set a validation threshold. At the saved thresholds the wider recipe traded some target acceptance for fewer false accepts. The ranking means improved with overlapping seed ranges. This selected set includes correlated frames and provisional labels. The evaluation is descriptive and does not establish a replacement operational model.

The saved Gazebo figure sequence provided a second reference. On 25 frames, YOLO11n proposed 42 boxes. A visual pass retained 35: 5 fronts with visible print, 10 sides with visible sleeve lettering, 6 backs with uncertain print and 14 red-shirt negatives. Seven crops with overlap or unreliable evidence were left out. Across five checkpoints, both recipes accepted 25/25 fronts and rejected 30/30 uncertain backs and 70/70 reds at the saved thresholds. They accepted 42/50 sides with default hue and 40/50 with wider hue. The common world, repeated actor and easy red negatives limit this comparison. It does not replace the matched Blender and Gazebo distance and heading matrix described in S2.

## Record

`tools/audit/hue_reference_compare.py` saved 2,020 per-crop results, threshold, checkpoint hash and validation directory in `sources/downloads/real_hue_reference/`. The older synthetic and window-footage results are in [[projects/drone/findings/finding-095-wider-hue-jitter-in-training-gives|95]] and [[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|106]]. The RTX lane ran inference on saved weights. No training or rendering ran.

The repeat in `sources/downloads/real_hue_reference_verified/` produced the same prediction CSV hash and added per-seed ranking metrics to its summary. The saved Gazebo frames are `sim/environments/figure_view/scene_grass_trees_figures_mpfb_1fps_fixed/`. `tools/audit/figure_review_proposals.py` generated the local contact sheet, box coordinates and hashes in `sources/downloads/gazebo_figure_hue_review/`. The reviewed CSV records the visual groups. The same scorer saved 350 figure-crop results in `sources/downloads/gazebo_figure_hue_score/`.

## Leads to

[[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]] and [[projects/drone/problems/D4-the-classifier-may-be-reading-the-exact|D4]]. The default remains the control. The present evidence does not support adopting 0.06. A future adoption decision would need independent reviewed capture and a matched figure comparison.
