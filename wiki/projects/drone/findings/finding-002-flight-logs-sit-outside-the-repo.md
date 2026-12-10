---
title: >-
  Finding 2: Flight logs sit outside the repo
category: projects
tags: [drone, finding, audit]
node: finding
id: 2
number: 2
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Flight logs sit outside the repo
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 2: Flight logs sit outside the repo

*Section of the audit: A. Work at risk.*

## What was found

**Flight logs sit outside the repo.** The phase 6-8 logs are only in WSL `~/node_logs` (202 entries). `sim/flights/phase6/` is empty.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
