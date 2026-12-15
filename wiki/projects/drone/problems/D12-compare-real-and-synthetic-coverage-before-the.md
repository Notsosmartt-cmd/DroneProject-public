---
title: >-
  D12: Compare real and synthetic coverage before the next render pilot
category: projects
tags: [drone, problem, data]
node: problem
id: D12
area: data
status: done
track: software
sources:
  - "conversation"
created: 2026-12-13T03:07:45Z
updated: 2026-12-13T03:17:37Z
summary: >-
  Compare real and synthetic coverage before the next render pilot
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# D12: Compare real and synthetic coverage before the next render pilot

## Problem and evidence

[[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|166]] shows large differences between settings in a selected sample. [[projects/drone/findings/finding-167-the-version-3-5-scoreboard-used-155|167]] establishes which validation split was actually used. Neither establishes which render change helps.

## Fix

Start with [[projects/drone/plan/synthetic-quality-execution|the synthetic data plan]], steps 1 and 2. Reuse the existing cell_coverage.py, data_splits.py and slice_scores.py under tools/audit where applicable. Compare saved real and rendered examples and write the paired scene specifications. Preserve frozen pools and record the proposed bundle for D1.

## Test and pass mark

Reconcile all 202 reviewed IDs and hashes. Keep the 4,493 other proposals separate. Report counts, unknowns, unmatched cases, split checks and matched examples. For each proposed scene change name its control, variable, measurement and rejection criterion. Link the report and record which later pilot steps remain pending.

## History

- 2026-12-12 — [[projects/drone/rounds/R031-audit-real-and-rendered-coverage-and-specify|R031]] delivered the verified coverage report, contact sheets and paired scene specifications. D1 retains the pilot decision.
- 2026-12-12 — Opened as an independent software handoff in [[projects/drone/plan/work-order-software|Ready]].
