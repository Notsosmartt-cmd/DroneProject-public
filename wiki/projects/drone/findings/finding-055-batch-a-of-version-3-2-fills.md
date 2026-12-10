---
title: >-
  Finding 55: Batch `a` of version 3.2 fills the grid but no cell, and few back views, reach 30 target crops
category: projects
tags: [drone, finding, audit]
node: finding
id: 55
number: 55
status: recorded
when: 02:12-02:40
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Batch a of version 3.2 fills the grid but no cell, and few back views, reach 30 target crops
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 55: Batch `a` of version 3.2 fills the grid but no cell, and few back views, reach 30 target crops

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Batch `a` of version 3.2 fills the grid but no cell, and few back views, reach 30 target crops** (02:12-02:40). 1,680 of 1,730 stills: the two woodland runs that drew 5 m and 3 m tree spacing found no camera place (full-size oaks that close, each a solid box in the camera search), so all 100 woodland stills are of the 8 m layout. 431 training targets, the same as version 3.1 (the margin band keeps 319 crops out, and the grid puts more people far away, where the stock detector at 1280 px misses them: 634 of 3,651 in training). All 192 grid cells were used (4-18 stills each); 147 have a training target crop, none has 30; straight-behind views give 10-13 target crops per 30-degree step; fog 17 training and 7 test targets. The near-copy check first failed (test 4.2% against train 2.3%), but by eye the pairs were different people: on thin far crops the padding dominated the hash. With padding left out of the distance (altered copies still within 10 bits in 97% and 67% of cases) 7 test crops have a twin, none a real copy. Saved: `results/2026-12-09/v32_nearcopy.txt`; `tools/audit/cell_coverage.py`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 55 | Version 3.2 batch `a` coverage and near copies | 192 of 192 cells used, 0 with 30 target crops; 7 test twins, none a copy | 2026-12-09 02:12-02:40 | `results/2026-12-09/v32_nearcopy.txt` | spec points 4 and 5 |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
