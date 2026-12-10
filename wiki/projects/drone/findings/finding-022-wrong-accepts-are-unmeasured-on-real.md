---
title: >-
  Finding 22: Wrong accepts are unmeasured on real footage and unstable on renders
category: projects
tags: [drone, finding, audit]
node: finding
id: 22
number: 22
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Wrong accepts are unmeasured on real footage and unstable on renders
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 22: Wrong accepts are unmeasured on real footage and unstable on renders

*Section of the audit: D. Model and data.*

## What was found

**Wrong accepts are unmeasured on real footage and unstable on renders.** There are still no real crops of other people. The threshold comes from 44 validation targets and moves between 0.07 and 0.30. At its 0.30 threshold the saved model calls 3.1% of not-target and can't-tell test crops "target" against the 2% limit in `docs/DATA_QUALITY_SPEC.md` point 8 (1.5% by top label). Navy long sleeves are the worst look-alike: 4 of 44 accepted (9.1%), against 3 of 137 for the same blue cloth without print and 1 of 114 for plain blue long sleeves. The other point 8 limits are met: fronts all target, 5.7% lazy "can't tell" against 15%.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 22 | Not-target and can't-tell crops called target (test split, 720 crops) | 3.1% at the 0.30 threshold; 1.5% by top label | 16:40:58 | `classifier_spec_limits.txt` | `docs/DATA_QUALITY_SPEC.md` point 8: at most 2% |
| 22 | Look-alikes accepted at 0.30 (test split) | navy long sleeves 4 of 44; same cloth without print 3 of 137; plain blue long 1 of 114; blue short 0 of 31; other colours 3 of 235 | 16:40:58 | `classifier_spec_limits.txt` | same limit |
| 22 | Can't-tell crops called target (test split, 159 crops) | saved model 6.9%; five more trainings 6.3-24.5% | 16:38:24; 11:15-11:20 | `classifier_rescore.txt`; `earlier_runs/seed*.json` | same limit |
| 22 | Threshold picked on val | 0.30 saved; 0.23, 0.08, 0.29, 0.08, 0.07 in the five trainings; from 44 val targets | 16:38:24; 11:15-11:20 | same two | `train_classifier.py` (`best_threshold`) |
| 22 | Real crops of other people | none: the real pool holds `labels/crops/target` only | read 16:39 | `sim/shirt_render/data_pools.json` | spec point 1: 750 real crops of other people |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
