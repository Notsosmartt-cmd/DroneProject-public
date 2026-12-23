---
title: >-
  H19: The battery warnings come far too early because the sag under load is not allowed for
category: projects
tags: [drone, problem, bench]
node: problem
id: H19
area: bench
status: found
track: hardware
found_in: R044
sources:
  - "conversation"
created: 2026-12-20T18:10:10Z
updated: 2026-12-20T18:10:10Z
summary: >-
  The battery warnings come far too early because the sag under load is not allowed for
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# H19: The battery warnings come far too early because the sag under load is not allowed for

## Problem and evidence

In the first real follow ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]) the Pixhawk called the battery low after 43 s and empty after 100 s; a second after the motors stopped it said 36%. It takes 3.6 V a cell for empty and is meant to add back the voltage lost under load, from a resistance it works out itself (`BAT1_R_INTERNAL` -1). In flight that figure stood near 0, so the normal loss counted as an empty battery.

The loss measured: 12.35 V at rest against about 11.4 V at 12 A at the start, 10.68 against 11.40 V at the end: **0.019 to 0.021 ohm a cell**.

The Pixhawk's own sum done again on the recorded flights (it repeats the log's percentage within 1.2 points on average), 14 flights with the motors under load, 2026-12-07 to 2026-12-20:

| Flights | As set | 0.016 | 0.020 |
|---|---|---|---|
| 9 with a pack resting at 11.5 V or more before and after | 1 false warning | none | none |
| The follow, 121 s, 12.35 to 11.42 V | warned at 44 s, 0% | none, lowest 33% | none, lowest 41% |
| 4 begun on a nearly empty pack (11.23 to 11.29 V at rest; `log_31` to `log_34`) | 4 warned | 2 warned | 2 warned |

So the false alarms go and the real ones on the emptiest pack stay.

## Fix

Proposed, not loaded: `BAT1_R_INTERNAL` **0.016** (a little under what was measured, so that it errs early), everything else as it is. Needs a restart of the Pixhawk. No program and no simulation.

## Test and pass mark

1. Next flight from a full pack: no warning in the first 2 minutes, and the percentage in the air within 10 points of the one 30 s after landing.
2. The milliamp-hours the charger puts back against the Pixhawk's count (419 for this flight): within 15%, or the current reading (`BAT1_A_PER_V`) is put right too. It has never been checked.

Limits: one pack; cold, age and a hard climb raise the resistance. No flight has been flown on to a real low warning, so where 15% falls in minutes is not known.

## History

- 2026-12-20: found in the first real follow; worked out on the recordings (`data/flight-review-2026-12-20/battery_settings.py`, `battery_all.py`).
- 2026-12-20, about 14:33: **loaded, the owner's yes**: `BAT1_R_INTERNAL` 0.016 (`data/load-2026-12-20/battery.params`; before it: `before-*.params` there), the Pixhawk restarted, read back: the one of 1,207 that changed. No battery was plugged in, so the percentage itself is checked on the next power-up. Test 1 of this page then.
- 2026-12-20, 15:44 ([[projects/drone/findings/finding-283-the-first-real-follow-with-the|finding 283]]): test 1 passed: no warning, 70% at the least under load, 78% after the landing. The charger's mAh is still to be compared (test 2).
