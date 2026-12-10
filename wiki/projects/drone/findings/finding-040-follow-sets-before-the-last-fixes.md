---
title: >-
  Finding 40: Follow sets before the last fixes
category: projects
tags: [drone, finding, audit]
node: finding
id: 40
number: 40
status: recorded
when: 2026-12-08 17:28-18:11
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Follow sets before the last fixes
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 40: Follow sets before the last fixes

*Section of the audit: H. Simulation: start-up fix, slow follow and phase 6 again (added 21:30 the same day).*

## What was found

**Follow sets before the last fixes.** stopped runs: a hard lean tipped the camera and lost the tracker (twice), a crosser behind the target held the lock 2.3 s, an engagement with the feet cut off, a run that never started

## Record

- Flown: 17:28-18:11
- Saved output: `sim_phase8a_follow_failed_sets.txt`
- Judged against: each led to a fix recorded in `docs/SIM_SETUP.md`

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
