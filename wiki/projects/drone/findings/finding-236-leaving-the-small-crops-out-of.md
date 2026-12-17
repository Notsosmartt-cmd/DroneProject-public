---
title: >-
  Finding 236: Leaving the small crops out of training does not lift the real middle sizes and costs the rendered tests
category: projects
tags: [drone, finding, audit]
node: finding
id: 236
number: 236
status: recorded
sources:
  - "conversation"
created: 2026-12-17T20:16:30Z
updated: 2026-12-17T20:16:30Z
summary: >-
  Training on versions 3.2 and 3.6.2 without crops of 100 px or less: real middle size third 60% to 59%, fixed rendered tests -4.3 (-7 to -2) averaged; the sizes are not the cause of the real misses, and rendering them evenly (3.7 row 3) loses its reason
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 236: Leaving the small crops out of training does not lift the real middle sizes and costs the rendered tests

## What was found

The test before any render for [[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]] (row 3 of [[projects/drone/plan/data-version-3-7|data version 3.7]]): `cls_t_all_nosmall` is `cls_p_all` (versions 3.2 and 3.6.2) with every crop 100 px or smaller left out of training (402 targets, every class, the training split only), so the crops of 200 to 550 px weigh more. Five runs, averaged, against `cls_p_all`. Its pass: the real photos' middle size third up with the range clear of zero, and no loss of 3 points on the fixed rendered tests.

| | fixed rendered tests (the judge) | real photos (beside it) | real middle size third (232 to 448 px) | module test, from behind |
|---|---|---|---|---|
| single runs | −4.7 (−8 to −1) | +3.7 (−2 to 9) | | −11.4 |
| averaged | **−4.3 (−7 to −2)** | 0.0 (−5 to 5) | **60% → 59%** | −14.2 |

1. **It fails both marks.** The middle sizes do not move, and the fixed tests lose 4.3 points with the range clear of zero, most of it in the wearer seen from behind (the small crops held many of the back views).
2. **By the test's own rule the sizes are not the cause** of the real misses at 3.5 to 9 m. Row 3 (render the wearer evenly from 100 to 650 px) loses its reason; the real misses stay with the strangers ([[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]], [[projects/drone/findings/finding-234-no-rendered-source-gives-a-cut|finding 234]]).
3. Size still goes with finding the wearer on the real photos: the largest third is found 72 to 77% of the time against 58 to 60% for the two others, with either model. That is the picture being bigger, not the training mix.

## Record

- 14:37 to 15:16: `bash tools/chain_training_tests_sizes.sh` (NVIDIA lane, started once 20 GB were free; an earlier start was stopped at 12:51 with 2.25 GB free). Output: `tools/audit/results/2026-12-17/training_tests_sizes.log` and `.txt`; models `sim/shirt_render/runs/audit/scoreboard/cls_t_all_nosmall_192`, its averages `_soup4_192` and `_soup5_192`.
- The recipe: `sim/shirt_render/recipes/cls_t_all_nosmall.json` (six relabel rules, `side_px_max` 100, `to` drop, roles train).

## Leads to

- C27 and row 3: proposed dropped, the owner's word with the rest of version 3.7.
