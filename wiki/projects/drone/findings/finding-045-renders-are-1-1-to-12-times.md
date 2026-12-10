---
title: >-
  Finding 45: Renders are 1.1 to 12 times faster per still with three speed options
category: projects
tags: [drone, finding, audit]
node: finding
id: 45
number: 45
status: recorded
when: 21:32-22:04
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Renders are 1.1 to 12 times faster per still with three speed options
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 45: Renders are 1.1 to 12 times faster per still with three speed options

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Renders are 1.1 to 12 times faster per still with three speed options** (21:32-22:04; `docs/RENDER_SPEED_PLAN.md`, Results): fewer grass blades (Grassland 134.7 to 11.1 s a still, Grass and trees 56.8 to 16.4 s), camera culling of grass outside the view, and the exposure from the image's own render instead of two previews. Same seeds, same camera, people and sky as v3.1 batch `a`. The old previews had metered City about 2 stops too bright (mean 155-166 of 255 against the target's 102). Winter Forest's time is its camera-place search, for which a single ray-cast tree was built (smoke test below).

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 45 | Render time per still, same seeds, version 3.1 options against the speed options | Grassland 134.7 to 11.1 s, Grass and trees 56.8 to 16.4 s, Winter Forest 101.9 to 12.5 s (with the ray-cast trees), Summer Garden 31.1 to 10.2 s | 21:32-22:27 | `docs/RENDER_SPEED_PLAN.md` (Results); `sim/shirt_render/runs/speed/report.json` (git-ignored) | the speed plan's pass marks |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
