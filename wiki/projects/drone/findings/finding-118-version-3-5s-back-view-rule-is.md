---
title: >-
  Finding 118: Version 3.5's back-view rule is what hurt it; its other prints help
category: projects
tags: [drone, finding, audit]
node: finding
id: 118
number: 118
status: recorded
sources:
  - "conversation"
created: 2026-12-11T09:12:23Z
updated: 2026-12-11T09:12:23Z
summary: >-
  Version 3.5's back-view rule is what hurt it; its other prints help
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 118: Version 3.5's back-view rule is what hurt it; its other prints help

*2026-12-11 03:25-04:12, problem [[projects/drone/problems/D9-version-3-5s-changes-were-never-tested-one|D9]]. Version 3.5's pilot trained six times, each with one change taken out by recipe (no render): five seeds at 192 px each, validation and test unchanged. Recipes `sim/shirt_render/recipes/cls_v3.5_pilot1_no*.json`; `pools.py` gained `<column>_min/_max/_prefix` filters for them.*

## What was found

| Taken out | Training crops (target / not / can't tell) | Area under the curve, v3.1 / v3.2 / v3.3 pilot tests | Targets at 5% wrong, v3.3 pilot test | Backs accepted: v3.2 test / v3.3 pilot test / reference clips | Print look-alike accepted (v3.2 test) |
|---|---|---|---|---|---|
| nothing (the pilot) | 110 / 578 / 470 | 0.910 / 0.903 / 0.882 | 0.653 | 22% / 32% / 16% | 70% |
| **row 3, the back-view rule** (backs with 30 px of readable print labelled target again) | 178 / 578 / 402 | **0.959 / 0.909 / 0.917** | **0.716** | **33% / 49% / 41%** | 62% |
| row 1, the near band (crops under 4 m) | 100 / 472 / 347 | 0.898 / 0.898 / 0.869 | 0.664 | 26% / 31% / 14% | 74% |
| row 2, the flown-table places | 78 / 294 / 181 | 0.915 / 0.900 / 0.878 | 0.635 | 20% / 28% / 18% | 67% |
| rows 12-13, the body states | 85 / 380 / 331 | 0.891 / 0.907 / 0.867 | 0.622 | 22% / 30% / 13% | 70% |
| row 14, the other prints' wearers | 110 / 516 / 404 | 0.898 / 0.898 / 0.873 | 0.629 | 24% / 28% / 19% | **87%** |
| row 11, snow | 90 / 476 / 401 | 0.915 / 0.895 / 0.877 | 0.642 | | 63% |
| for comparison: the version 3.3 pilot | 179 / 639 / 139 | 0.964 / 0.937 / 0.935 | 0.782 | | 31% |

1. **Row 3 (the back-view rule) is the change that hurt.** Turning it off gives back the 68 target backs it had moved to "can't tell", raises the area under the curve on every test, and lifts the wearer's backs accepted on the reference clips from 16% to 41% (version 3.3's pilot: 40%). The targets found at the strict 2% point move inside their seed spread, which the 14-target validation batch makes wide (problem C3).
2. **Row 14 (the other prints) helps:** taking it out raises the print look-alike accepted from 70% to 87% and drops targets found at 2% wrong on the version 3.2 test from 0.51 to 0.35.
3. **Rows 1, 2, 11 and 12-13 make no measurable difference on these tests** (inside the seed spread); the near band's value is at the follow distance, which video test set 2 measures, not these tests (finding 117: there the version 3.5 classifier with the torso classifier locked as well as the adopted one).
4. **No single change explains the whole gap to the version 3.3 pilot** (area 0.909-0.959 against 0.937-0.964 even without row 3), nor the print look-alike at 62-87% against 31%. What is left belongs to changes a recipe cannot take out (the level head, the light and place weights, the prints at near range) or to their mix.

## Record

- `tools/audit/results/2026-12-11/d9_ablation_log.txt` (training, scoreboard and operating points); script `tools/d9_ablation_20261211.sh`.

## Leads to

[[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]: a next version keeps the near band, the flown places and the other prints, and drops or changes row 3's rule ([[projects/drone/problems/C2-back-views-need-80-px-of-readable|C2]]); the owner's decision. [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]]: a validation batch with more targets.
