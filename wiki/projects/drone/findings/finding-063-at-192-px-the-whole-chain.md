---
title: >-
  Finding 63: At 192 px the whole chain at 320 px holds back views but no seed passes all five marks
category: projects
tags: [drone, finding, audit]
node: finding
id: 63
number: 63
status: recorded
when: 2026-12-09 09:20-09:40
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  At 192 px the whole chain at 320 px holds back views but no seed passes all five marks
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 63: At 192 px the whole chain at 320 px holds back views but no seed passes all five marks

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**At 192 px the whole chain at 320 px holds back views but no seed passes all five marks** (2026-12-09 09:20-09:40). Version 3.2's 192 px seeds 1-3 with the fine-tuned detector, per-second rule: back views 100% in all three, no wrong lock, all three miss the re-lock after the 9.7 s hidden stretch (128 px: one of three passes all marks). Under the node's per-frame rule seed 1 locked in the look-alikes-only clip and made two short wrong locks. The larger input helps on the stills test (59), not here.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 63 | Whole chain at 320 px, version 3.2 at 192 px, seeds 1-3 | per-second: 0 of 3 all marks (re-lock after hiding), back views 1.00 | 2026-12-09 09:20-09:40 | `sim/shirt_render/runs/audit/chain320_v32_192/` (git-ignored) | pass marks in `docs/VIDEO_TEST_PLAN.md` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
