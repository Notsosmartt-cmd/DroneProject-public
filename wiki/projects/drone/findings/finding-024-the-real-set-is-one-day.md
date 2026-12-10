---
title: >-
  Finding 24: The real set is one day and has been used for tuning
category: projects
tags: [drone, finding, audit]
node: finding
id: 24
number: 24
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The real set is one day and has been used for tuning
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 24: The real set is one day and has been used for tuning

*Section of the audit: D. Model and data.*

## What was found

**The real set is one day and has been used for tuning.** 253 crops from two videos of one person on 2026-12-03, frames 0.5 s apart, through a window. The shirt textures, colour match, lighting checks and model comparison all used it, so no real footage is untouched by development. The spec asks for 450 real target crops and 750 of other people from a day never used.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 24 | Real set | 253 target crops, one recording day (2026-12-03), one person, test only, also used during development | 16:38:24 (count); read 16:39 | `classifier_rescore.txt`; the registry entry; `sources/downloads/target_shirt_2026-12-03/MANIFEST.md` (git-ignored) | spec point 1: 450 target and 750 other crops from a day never used |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
