---
title: >-
  Finding 70: From behind the label rule calls readable what the classifier cannot read; a higher threshold for back views helps the lock
category: projects
tags: [drone, finding, audit]
node: finding
id: 70
number: 70
status: recorded
when: 2026-12-09 15:25-16:20
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  From behind the label rule calls readable what the classifier cannot read; a higher threshold for back views helps the lock
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 70: From behind the label rule calls readable what the classifier cannot read; a higher threshold for back views helps the lock

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**From behind the label rule calls readable what the classifier cannot read; a higher threshold for back views helps the lock** (2026-12-09 15:25-16:20). Version 3.3 labels 65% of target back views "target" (version 3.2: 32%) and 47% of look-alike backs "not target" (24%), because the longer sleeve lettering lifts more back views over the 36 px line. Out of fold (`evidence3_checks.py kfold`), the classifier sides with the target on 42-70% of target backs with 36-80 px of readable print, against 76-91% for side views; look-alikes are sided with "not target" 81-97% of the time. Tested without rendering: a recipe on version 3.2 (`cls_v3.2_a_backs80`, five seeds, 192 px) that files target and look-alike backs under "can't tell" below 80 px cut target backs given the top label "not target" from 19 to 12 (version 3.2's test) and 12 to 5 (3.1's). Targets found at 2% wrong accepts fell (79.1 to 76.1%, 87.9 to 76.8%), which the tests' own labels partly force: they still count 36-80 px backs as targets. On the video test at 320 px (three seeds, fine-tuned detector) the worst back-view lock share under the node's per-frame rule rose from 0-41% to 47-83% and the locked share from 82-92% to 93-98%; under the per-second rule nothing changed (100% both). Seed 1 still makes two short wrong locks and locks in the look-alikes-only clip under the per-frame rule, with or without the change. The threshold is version 3.4's label rule (`back_min_print_128`). Saved: `results/2026-12-09/backs80.txt`.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
