---
title: >-
  Finding 71: Distance changes how well side views are read; the angle decides back views
category: projects
tags: [drone, finding, audit]
node: finding
id: 71
number: 71
status: recorded
when: 2026-12-09 16:15
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Distance changes how well side views are read; the angle decides back views
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 71: Distance changes how well side views are read; the angle decides back views

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Distance changes how well side views are read; the angle decides back views** (2026-12-09 16:15; version 3.2's test split, the five 192 px seeds, top answer by distance and view; 7-35 target crops a cell, so the figures are rough). Front views of the target are called target 89-98% of the time from 4 to 28 m. Side views: 97% at 4-8 m, 83% at 8-12 m, 80% at 12-18 m, 68% at 18-28 m. Back views: 18-22% at every distance; closer only turns "not target" (32% at 18-28 m) into "can't tell" (75% at 4-8 m). Blue and navy look-alikes are called target 0-3% of the time at any distance and view. Median person box in the 1344 x 1008 renders: 270 px a side at 4-8 m, 172 at 8-12 m, 114 at 12-18 m, 78 at 18-28 m (the classifier's input is 128 or 192 px). So flying closer helps side views and little else; moving round to the side or front is what turns a back view into one that can be read. No flight logic does either yet: the follow law holds 9 m and the lock rule waits. Simulated stills only.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
