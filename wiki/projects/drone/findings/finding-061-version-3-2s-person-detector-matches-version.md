---
title: >-
  Finding 61: Version 3.2's person detector matches version 3.1's; its label audit still fails
category: projects
tags: [drone, finding, audit]
node: finding
id: 61
number: 61
status: recorded
when: 2026-12-09 09:00-09:40
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Version 3.2's person detector matches version 3.1's; its label audit still fails
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 61: Version 3.2's person detector matches version 3.1's; its label audit still fails

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Version 3.2's person detector matches version 3.1's; its label audit still fails** (2026-12-09 09:00-09:40). The detector fine-tuned on version 3.2 batch `a` (single class, 416 px, 40 epochs; validation precision 0.963, recall 0.894) finds the target on the video test at 320 px in 100% of visible frames at 8-10 m, 98% at 10-12 m, 100% at 12-15 m, 38% beyond 15 m (version 3.1's 31%) and 100% in fog. Confident learning on out-of-fold scores (five folds by still) flags 6.7% of 2,600 training crops (version 3.1: 7.8%; spec point 9 asks under 1%), most between "can't tell" and "not target": dark or far people in other colours, plain backs, boxes that show only legs. Saved: `results/2026-12-09/det_v32.txt`, `v32_label_check.json`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 61 | Version 3.2 detector on the video test at 320 px; label audit | 100 / 98 / 100% at 8-10 / 10-12 / 12-15 m, fog 100%; 6.7% of training crops flagged | 2026-12-09 09:00-09:40 | `results/2026-12-09/det_v32.txt`, `v32_label_check.json` | step 14's exit; spec point 9 |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
