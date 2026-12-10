---
title: >-
  Finding 38: Slow follow, `shirt_follow`, 5 runs of 3 minutes
category: projects
tags: [drone, finding, audit]
node: finding
id: 38
number: 38
status: recorded
when: 2026-12-08 18:12-18:30
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Slow follow, shirt_follow, 5 runs of 3 minutes
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 38: Slow follow, `shirt_follow`, 5 runs of 3 minutes

*Section of the audit: H. Simulation: start-up fix, slow follow and phase 6 again (added 21:30 the same day).*

## What was found

**Slow follow, `shirt_follow`, 5 runs of 3 minutes.** 5 of 5: 128-131 m flown, true distance median 9.7 m (6.1-12.8), 97-98% within 6-12 m, range estimate error median 0.09-0.11 m, no switch, 49 of 49 gaps re-found within 3 s

## Record

- Flown: 18:12-18:30
- Saved output: `sim_phase8a_follow.txt`
- Judged against: phase 8A done-when (50 m, 90% in 6-12 m, never under 4 m, centred, no switch)

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
