---
title: >-
  Finding 62: The AMD card renders the data stills; it helps most where there is no dense grass
category: projects
tags: [drone, finding, audit]
node: finding
id: 62
number: 62
status: recorded
when: 2026-12-09 09:40-09:58
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The AMD card renders the data stills; it helps most where there is no dense grass
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 62: The AMD card renders the data stills; it helps most where there is no dense grass

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**The AMD card renders the data stills; it helps most where there is no dense grass** (2026-12-09 09:40-09:58). The RX 6700 XT renders version 3.3 stills through Cycles HIP (`SHIRT_RENDER_DEVICE=HIP`; `render_queue.py --hip-workers`): City 6-13 s a still against 6-14 s on the RTX card, the lawn 33-43 s against 21-23 s; AMD hardware ray tracing gave nothing. Same cameras and people; with the same exposure the images match at 48-51 dB; each card meters its own render, so exposure can differ by 0.03 stop. Not used for version 3.3 batch `a` (its queue started before the option existed).

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 62 | AMD RX 6700 XT for data stills (Cycles HIP) | City 6-13 s against 6-14 s (RTX); yard 33-43 s against 21-23 s; 48-51 dB at equal exposure | 2026-12-09 09:40-09:58 | `docs/RENDER_SPEED_PLAN.md` (Second graphics card) | the speed plan's step 4 pass marks |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
