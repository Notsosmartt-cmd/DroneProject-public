---
title: >-
  Finding 56: Version 3.3's generator renders in all 13 places
category: projects
tags: [drone, finding, audit]
node: finding
id: 56
number: 56
status: recorded
when: 07:49-08:30
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Version 3.3's generator renders in all 13 places
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 56: Version 3.3's generator renders in all 13 places

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Version 3.3's generator renders in all 13 places** (07:49-08:30). `env_render.py --v33`: body states and worn things on a share of people, body shapes drawn per process, the sleeve lettering fix (finding 51), street and test-only street and woodland, woodland trees scaled to their spacing, and the camera search with a stack of boxes per repeated mesh (up to 5,000 copies: Winter Forest's 826,705 copies keep one box each, or the search passes its triangle budget and falls back to slow ray casts, as the first smoke run showed at 403 s for two stills). Smoke test: two stills in each place, one failed grid cell in all; the woodland layouts that failed in version 3.2 (5 and 3 m spacing) render 4 of 4 stills each; `check_id_pass.py` passes. The pool is registered (`v3.3`); its calibration batch is rendering.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 56 | Version 3.3 smoke test | 13 of 13 places render; 3 and 5 m woodland 4 of 4 stills each | 2026-12-09 07:49-08:30 | `sim/shirt_render/runs/speed/v33smoke/` (git-ignored) | the version's checks before a batch |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
