---
title: >-
  Finding 69: Version 3.3's pilot does not beat version 3.2 at the same size by more than the spread between seeds
category: projects
tags: [drone, finding, audit]
node: finding
id: 69
number: 69
status: recorded
when: 2026-12-09 14:42-15:20
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Version 3.3's pilot does not beat version 3.2 at the same size by more than the spread between seeds
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 69: Version 3.3's pilot does not beat version 3.2 at the same size by more than the spread between seeds

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Version 3.3's pilot does not beat version 3.2 at the same size by more than the spread between seeds** (2026-12-09 14:42-15:20; batch `pilot1`, 600 stills, five seeds at 192 px against `cls_v3.2_a_share_192`; `tools/audit/operating_point.py`). The scoreboard's own numbers mostly show the threshold: the pilot's models picked 0.43 (0.11-0.78) on 25 validation targets against 0.09 (0.02-0.19), so they find fewer targets (79.3% against 83.7% on version 3.2's test) and accept fewer look-alikes (plain same cloth 4.4% against 12.5%; wrong accepts on version 3.1's test 1.6% against 4.7%). With the threshold set to the same wrong-accept share on each test the two are level: targets found at 2% wrong accepts 67.5% against 67.0% (version 3.2's test), 84.3% against 83.2% (3.1's), 65.1% against 62.4% (the pilot's own); at 5%, 78.0 / 77.5, 90.8 / 86.7 and 78.2 / 77.4. One thing is worse whatever the threshold: target back views given the top label "not target", 37 (28-49) against 24 (21-31) on version 3.2's test and 11 against 5 on the pilot's own. The new poses have 3-7 test targets each in a pilot, too few to read. 370 of the 600 stills were rendered on the AMD card. Saved: `results/2026-12-09/pilot_v33.txt`.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
