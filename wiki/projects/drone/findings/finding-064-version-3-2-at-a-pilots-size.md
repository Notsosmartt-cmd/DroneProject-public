---
title: >-
  Finding 64: Version 3.2 at a pilot's size is the line a version 3.3 pilot has to beat, and shows what the full batch bought
category: projects
tags: [drone, finding, audit]
node: finding
id: 64
number: 64
status: recorded
when: 2026-12-09 10:10-10:40
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Version 3.2 at a pilot's size is the line a version 3.3 pilot has to beat, and shows what the full batch bought
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 64: Version 3.2 at a pilot's size is the line a version 3.3 pilot has to beat, and shows what the full batch bought

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Version 3.2 at a pilot's size is the line a version 3.3 pilot has to beat, and shows what the full batch bought** (2026-12-09 10:10-10:40; recipe `cls_v3.2_a_share`, a fixed 37.5% of batch `a`'s training and validation stills, five seeds, 192 px). On version 3.2's test: accuracy 79.1% against 83.5% for the full batch, targets found 83.7% against 88.2%, wrong accepts 8.6% against 6.2%, the other-print look-alike accepted 34.9% against 9.8%, the plain same cloth 12.5% against 11.2%. The other-print look-alike is where more stills helped most. Scores in `sim/shirt_render/runs/audit/scoreboard/cls_v3.2_a_share_192/` (git-ignored).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
