---
title: >-
  Finding 171: Changing the back view rule affects both target labels and look-alike labels
category: projects
tags: [drone, finding, audit]
node: finding
id: 171
number: 171
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T04:22:17Z
updated: 2026-12-13T04:22:17Z
summary: >-
  Changing the back view rule affects both target labels and look-alike labels
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 171: Changing the back view rule affects both target labels and look-alike labels

## What was found

Replayed the frozen v3.5 crop indexes through the current label function. The old rule reconstructed every eligible recorded label from the rounded crop metadata, including the crops excluded by the front-view margin. Detector misses and multi-person exclusions were held fixed. The experiment changes no image, mask, model or recipe.

| Policy | Pilot train becoming target / other / excluded | Separate val1 becoming target / other / excluded | Pilot test becoming target / other |
|---|---:|---:|---:|
| Saved training-only ablation | 68 / 0 / 0 | 0 / 0 / 0 | 0 / 0 |
| Symmetric 30 px back threshold, zero margin on backs | 68 / 105 / 0 | 86 / 151 / 0 | 17 / 45 |
| Drop the back override and restore 24–36 px margin | 43 / 70 / 120 | 59 / 102 / 156 | 17 / 45 |

Every listed change starts in the recorded can't-tell class. For the margin policy, the test uses 30 px as before and retains the band rows. The separate val1 result is the validation batch actually used in the saved scoreboard. The tool also records the pilot's unused internal validation rows separately. The saved checkpoint improvement in [[projects/drone/findings/finding-118-version-3-5s-back-view-rule-is|118]] measures adding 68 positives to training. It does not test a symmetric change or a new evaluation label boundary.

Among pilot training crops at less than 4 m, the 30 px rule changes 27 to target and 22 to not-target. The older ambiguity margin changes 19 to target, 14 to not-target and excludes 26. The difference matters at the close ranges prioritized by the new data proposal.

## Record

`tools/audit/back_rule_impact.py` read the v3.5 pool rule, pilot1 and val1 indexes, and the saved `cls_v3.5_pilot1_nobackrule.json` specification. Outputs are `sources/downloads/v35_back_rule_impact/summary.json` and `changes.csv`. Control mismatches were zero. A repeat produced both files byte for byte.

## Leads to

[[projects/drone/plan/data-version-3-6|The 3.6 proposal]] and [[projects/drone/plan/synthetic-quality-execution|the execution plan]]. Specify which generator policy is intended before rendering. Compare on the current frozen test labels as well as any revised label view to distinguish a model gain from a changed benchmark.
