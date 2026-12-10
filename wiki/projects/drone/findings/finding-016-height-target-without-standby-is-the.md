---
title: >-
  Finding 16: Height target without standby is the config value
category: projects
tags: [drone, finding, audit]
node: finding
id: 16
number: 16
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Height target without standby is the config value
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 16: Height target without standby is the config value

*Section of the audit: C. Flight code (`node/`).*

## What was found

**Height target without standby is the config value**, not the engage height (`main.cpp:113-118, 262-265`): engaging at another height climbs or descends at up to 0.5 m/s to 2.5 m.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
