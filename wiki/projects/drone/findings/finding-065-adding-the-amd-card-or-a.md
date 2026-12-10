---
title: >-
  Finding 65: Adding the AMD card or a third process to the renders gains 7-15%; the RTX card is the limit
category: projects
tags: [drone, finding, audit]
node: finding
id: 65
number: 65
status: recorded
when: 2026-12-09 12:02-12:49, `sim/shirt_render/card_bench.sh`, 120 stills a configuration on a quiet PC
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Adding the AMD card or a third process to the renders gains 7-15%; the RTX card is the limit
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 65: Adding the AMD card or a third process to the renders gains 7-15%; the RTX card is the limit

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Adding the AMD card or a third process to the renders gains 7-15%; the RTX card is the limit** (2026-12-09 12:02-12:49, `sim/shirt_render/card_bench.sh`, 120 stills a configuration on a quiet PC). Two RTX processes 875 s; two RTX plus one AMD (routed to places without dense grass) 760 s; three RTX 815 s; three RTX plus one AMD ran out of memory (stopped by the queue at 50 stills). The processor averaged 22% with three processes while the RTX card was at 97-99%; start-up is 22-24 s a run. Finding 62's two-still AMD timings were too few: over ten stills a place the AMD card matches the RTX card only in City. Projected full batch: 3.4 h, 2.8 h and 2.6 h. Saved: `results/2026-12-09/card_bench.txt`; `docs/RENDER_SPEED_PLAN.md`.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
