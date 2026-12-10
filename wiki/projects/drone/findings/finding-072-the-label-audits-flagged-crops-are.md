---
title: >-
  Finding 72: The label audit's flagged crops are the far, small and back-view ones, not the bad-weather ones
category: projects
tags: [drone, finding, audit]
node: finding
id: 72
number: 72
status: recorded
when: 2026-12-09 16:30
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The label audit's flagged crops are the far, small and back-view ones, not the bad-weather ones
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 72: The label audit's flagged crops are the far, small and back-view ones, not the bad-weather ones

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**The label audit's flagged crops are the far, small and back-view ones, not the bad-weather ones** (2026-12-09 16:30; version 3.2 batch `a`, the 173 of 2,600 training crops flagged by confident learning, finding 61). Flagged share by distance: 3.9% at 4-8 m, 4.4% at 8-12 m, 7.7% at 12-18 m, 10.3% at 18-28 m. By person box in the frame: 4.2% at 200 px and more, 10.2% under 80 px. By view: front 3.5%, side 6.6%, back 9.4%. By weather: clear 7.3%, haze 5.0%, fog 8.1%, rain 7.8%: no weather effect to speak of. People in other colours: 2.1% when 400 px of clothing shows, 6.7-10% below. So the label rule, which counts pixels after scaling the box up to the crop, labels far and back views more firmly than a classifier at 128-192 px can tell them apart; findings 58, 70 and 71 are the same thing from other sides. The back-view threshold (70) addresses the largest group; a floor on the person's size in the frame for a firm label is the other candidate.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
