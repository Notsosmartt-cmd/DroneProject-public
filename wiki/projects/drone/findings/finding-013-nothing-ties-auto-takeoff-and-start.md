---
title: >-
  Finding 13: Nothing ties `auto_takeoff` and `start_offboard` to a simulation link
category: projects
tags: [drone, finding, audit]
node: finding
id: 13
number: 13
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Nothing ties auto_takeoff and start_offboard to a simulation link
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 13: Nothing ties `auto_takeoff` and `start_offboard` to a simulation link

*Section of the audit: C. Flight code (`node/`).*

## What was found

**Nothing ties `auto_takeoff` and `start_offboard` to a simulation link** (`main.cpp:149-195`). `sim.conf` is the only config file; run against the real Pixhawk it would arm, take off and request Offboard.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
