---
title: >-
  Finding 12: A stalled control loop keeps the last command flying
category: projects
tags: [drone, finding, audit]
node: finding
id: 12
number: 12
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  A stalled control loop keeps the last command flying
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 12: A stalled control loop keeps the last command flying

*Section of the audit: C. Flight code (`node/`).*

## What was found

**A stalled control loop keeps the last command flying.** MAVSDK re-sends the last setpoint by itself (the phase 4 finding), so if the loop in `node/src/main.cpp:210-353` blocks while the process lives, PX4 sees a healthy stream and holds the last yaw rate or speed. The loop writes and flushes a log line to disk every tick (`node/src/log/csv_log.cpp:48`). There is no watchdog, and the header comment at `main.cpp:9-10` says a stalled loop stops the setpoints. The kill test's STOP signal freezes MAVSDK's own thread as well, so it does not cover this case.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
