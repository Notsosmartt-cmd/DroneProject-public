---
title: >-
  L12: A hover run can lose the wearer in its first 3 s
category: projects
tags: [drone, problem, lock]
node: problem
id: L12
area: lock
status: done
track: software
sources:
  - "conversation"
created: 2026-12-11T09:13:57Z
updated: 2026-12-11T10:02:20Z
summary: >-
  A hover run can lose the wearer in its first 3 s
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# L12: A hover run can lose the wearer in its first 3 s

## Problem and evidence

Two hover runs stopped within 3 s of their start with about 1-3 s on another person: R025 run 5 (`conf_hover`, colour check, 1.1 s wrong) and R027 run 2 (`gt5_noise`, the adopted stack with camera noise, 2.0 s on the wearer then 2.7 s wrong). Both are second-or-later runs of a set, as in L11, but in the hover course, where L11's far-walker overlap does not explain it yet. The other 13 hover runs of those rounds lasted.

## Fix

Read both runs' first seconds against the truth (tracks, lock, evidence, who is near the wearer at the start); compare with L11's cause.

## Test and pass mark

Three hover rounds in a row with every run lasting.

## History

- 2026-12-11 04:20: found in round R027.
- 2026-12-11 04:30: cause found in round R027b (the print look-alike crossing, runs 2 and 4: 7.3 s and 8.7 s on the look-alike): both people left the picture together in the first 3 s, the locked track waited through the gap, and the look-alike, back first, was matched to it; with the evidence at its cap the drop took 7-9 s. Fix built: `regain_doubt_s` (the locked track, unseen for at least that long and matched again, falls to the doubt level). Round R028.
- 2026-12-11 05:05: done (round R028): no start loss in 5 print look-alike runs (2 of 5 before), hover 5 of 5 and the follow 3 of 3 with the option; adopted in both config files.
