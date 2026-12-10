---
title: >-
  Finding 48: The version 3.2 generator renders all ten places
category: projects
tags: [drone, finding, audit]
node: finding
id: 48
number: 48
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The version 3.2 generator renders all ten places
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 48: The version 3.2 generator renders all ten places

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**The version 3.2 generator renders all ten places** (smoke test 22:04-22:27, two stills each, `sim/shirt_render/v32_smoke.sh`; `check_id_pass.py` passes with the new look-alike). Two faults found and fixed on the way: the ray-cast tree ran out of memory in Winter Forest (now small copies are left out, heavy repeated meshes go in as boxes, and the search falls back to `scene.ray_cast` over a triangle budget), and two processes in one scene folder clashed over one exposure meter file (now one per process; found in the calibration batch, where the queue re-ran the stopped run).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
