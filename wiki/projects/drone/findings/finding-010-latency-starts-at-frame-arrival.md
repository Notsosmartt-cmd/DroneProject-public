---
title: >-
  Finding 10: Latency starts at frame arrival
category: projects
tags: [drone, finding, audit]
node: finding
id: 10
number: 10
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Latency starts at frame arrival
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 10: Latency starts at frame arrival

*Section of the audit: B. The passes are softer than they read.*

## What was found

**Latency starts at frame arrival.** The 234-251 ms frame-to-command figure reproduces, but `node/src/vision/pipeline.cpp:336` stamps a frame when it arrives. Camera exposure, readout and capture are not in it, nor is the classifier. The figure already sits at the 250 ms gate.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
