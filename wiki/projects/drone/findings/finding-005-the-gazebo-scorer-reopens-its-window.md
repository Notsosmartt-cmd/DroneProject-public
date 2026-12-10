---
title: >-
  Finding 5: The Gazebo scorer reopens its window after every gap
category: projects
tags: [drone, finding, audit]
node: finding
id: 5
number: 5
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The Gazebo scorer reopens its window after every gap
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 5: The Gazebo scorer reopens its window after every gap

*Section of the audit: B. The passes are softer than they read.*

## What was found

**The Gazebo scorer reopens its window after every gap.** `tools/score_vision.py:199-217` counts only rows in state `tracking`, and after any gap of 1 s or more it drops samples until the error is back within 0.25. The pass mark (`docs/SIM_PLAN.md`, phase 6) says the target stays in the central 40% for 2 minutes. Counting every tracked sample, 3 of the 10 phase 6 runs and none of the 10 Pi runs stay inside. The misses are short: the true target was inside the band in 98.6-100% of Offboard rows on the PC and 99.0-99.8% on the Pi, and the peaks come right after each hide. The reported "worst offset 0.24-0.25" is the re-entry sample that the 0.25 rule pins.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
