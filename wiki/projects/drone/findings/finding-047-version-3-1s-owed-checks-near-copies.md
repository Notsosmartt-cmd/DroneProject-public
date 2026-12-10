---
title: >-
  Finding 47: Version 3.1's owed checks: near copies pass, the label audit fails, the learning curve still rises
category: projects
tags: [drone, finding, audit]
node: finding
id: 47
number: 47
status: recorded
when: 22:04-22:18, `tools/audit/evidence3_checks.py`
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Version 3.1's owed checks: near copies pass, the label audit fails, the learning curve still rises
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 47: Version 3.1's owed checks: near copies pass, the label audit fails, the learning curve still rises

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Version 3.1's owed checks: near copies pass, the label audit fails, the learning curve still rises** (22:04-22:18, `tools/audit/evidence3_checks.py`; finding 25 closed). Near copies: 1.57% of test crops have a training crop of another still within 10 of 256 hash bits, against 1.60% among training crops (spec point 5: pass). Label audit: five-fold out-of-fold scores and confident learning (written into the script; cleanlab is not installed) flag 223 of 2,869 training crops, 7.8% against the spec's 1% (point 9: fail); 156 of them sit between "can't tell" and "not target". By eye: plain backs of blue look-alikes (finding 32), small or blurred people in other colours labelled "can't tell" although their colour shows, fogged targets labelled "target". Learning curve (two seeds each): test top-label accuracy 79.2, 83.7 and 86.5% at 25, 50 and 100% of the training stills; target backs called "not target" 42, 35 and 18 of 90 (point 10: render more). Saved: `tools/audit/results/2026-12-08/v31_nearcopy.json`, `v31_label_check.json`, `v31_learning_curve.json`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 47 | Version 3.1's owed checks | near copies pass (1.57% against 1.60%); label audit 7.8% flagged (fail, spec under 1%); learning curve 79.2 / 83.7 / 86.5% | 22:04-22:18 | `v31_nearcopy.json`, `v31_label_check.json`, `v31_learning_curve.json` | spec points 5, 9 and 10 |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
