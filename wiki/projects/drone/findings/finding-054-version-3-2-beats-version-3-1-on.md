---
title: >-
  Finding 54: Version 3.2 beats version 3.1 on its own test and on safety, not on the plain look-alike
category: projects
tags: [drone, finding, audit]
node: finding
id: 54
number: 54
status: recorded
when: 2026-12-09 02:22-07:58
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Version 3.2 beats version 3.1 on its own test and on safety, not on the plain look-alike
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 54: Version 3.2 beats version 3.1 on its own test and on safety, not on the plain look-alike

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Version 3.2 beats version 3.1 on its own test and on safety, not on the plain look-alike** (2026-12-09 02:22-07:58; `tools/audit/scoreboard.py`, five seeds each, 128 px). On version 3.2's test split: top-label accuracy 82.0% against 66.7%, not-target and can't-tell called target 7.1% against 11.0% (still above the 2% limit), the other-print look-alike accepted 16.7% against 82.2%, target backs called "not target" 20 against 32. Worse: the same cloth without print accepted 12.2% against 5.1%, navy 8.0% against 5.1%. On version 3.1's test split: top-label accuracy 75.3% against 85.8% (that split labels look-alike backs "not target", this rule "can't tell"), targets found 86.2% against 89.1%, target backs called "not target" 14 against 22, can't tell called target 6.7% against 13.8%. Roadmap step 12's exit ("beats version 3.1") is mixed, not met. Saved: `results/2026-12-09/scoreboard_v32_vs_v31.txt`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 54 | Version 3.2 against 3.1, five seeds, 128 px | v3.2 test: accuracy 82.0 against 66.7%, safety 7.1 against 11.0%, print_long accepted 16.7 against 82.2%, plain same cloth 12.2 against 5.1% | 2026-12-09 02:22-07:58 | `results/2026-12-09/scoreboard_v32_vs_v31.txt` | roadmap step 12's exit; spec point 8 (2%) |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
