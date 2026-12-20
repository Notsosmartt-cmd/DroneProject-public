---
title: >-
  F28: The drone gives up looking after 6 seconds, the simulator looks for 30
category: projects
tags: [drone, problem, follow]
node: problem
id: F28
area: follow
status: found
track: software
found_in: R043
sources:
  - "conversation"
created: 2026-12-20T18:37:11Z
updated: 2026-12-20T18:37:11Z
summary: >-
  The drone gives up looking after 6 seconds, the simulator looks for 30
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# F28: The drone gives up looking after 6 seconds, the simulator looks for 30

## Problem and evidence

On the second real follow (flight 41, 2026-12-20, 13:21) the wearer walked up to the drone and out of the bottom of the picture, 27 s into the follow. The drone climbed, turned, looked for 6 s, wrote "target lost for 6.0 s" and handed over to Hold, 34 s after the follow had begun. It then hovered within about 0.1 m/s until the owner landed it by the switch. Nothing was hit; no blow in the log.

In every simulated flight since 2026-12-16 the program was given two settings that are in no file on the drone:

| Setting | Simulator | Drone | What it does |
|---|---|---|---|
| `find_again_s` | 30 | missing: 0, so `lost_stop_s` 6 holds | after the quick turn it looks slowly right round, for 30 s in all |
| `escape_unseen_s` | 3 | missing: 0, off | `EscapeClimb::unseen_s`: the climb's rule for a wearer out of view |

All else the program is given is the same on both, apart from what must differ (camera, models, places, the figure's height). The release check `as_released.py --check` looked for package settings missing in the simulator, never the other way round. So the rehearsals of the first flight (first2 12 of 12, walk53, low33, first_pi) flew with a search the drone did not have.

## Fix

1. `find_again_s=30` and `escape_unseen_s=3` into `tools/one_button/package/pi-follow.txt` and onto the Pi. **Needs the owner's yes; not done.**
2. Done: `as_released.py --check` now also lists what a set was given and the drone lacks.

## Test and pass mark

`as_released.py --check` reports nothing for the sets that release a version. The cost of the gap is measured in the fast simulator (with and without the two settings, the same seeds).

## History

- 2026-12-20: found in flight 41's record.
