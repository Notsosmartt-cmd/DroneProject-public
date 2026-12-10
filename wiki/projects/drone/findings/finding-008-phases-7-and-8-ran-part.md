---
title: >-
  Finding 8: Phases 7 and 8 ran part of the phase 6 test
category: projects
tags: [drone, finding, audit]
node: finding
id: 8
number: 8
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Phases 7 and 8 ran part of the phase 6 test
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 8: Phases 7 and 8 ran part of the phase 6 test

*Section of the audit: B. The passes are softer than they read.*

## What was found

**Phases 7 and 8 ran part of the phase 6 test.** On the Pi: the colour 10-run set only; no truth-mode back views, no blind fault, no kill test. Phase 7 step 4 ran 5 flights at 12.6-12.9 frames a second with a constant 100 ms delay, not the Pi's measured rate (the review's recompute).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
