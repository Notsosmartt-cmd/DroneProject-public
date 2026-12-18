---
title: >-
  Finding 239: The drone came down on a wearer who crouched: the height from the picture believed every small step
category: projects
tags: [drone, finding, audit]
node: finding
id: 239
number: 239
status: recorded
sources:
  - "conversation"
created: 2026-12-18T08:43:13Z
updated: 2026-12-18T08:43:13Z
summary: >-
  The drone came down on a wearer who crouched: the height from the picture believed every small step
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# Finding 239: The drone came down on a wearer who crouched: the height from the picture believed every small step

*2026-12-18, from 03:20 EST. Simulator, the drone's own model with the measured faults, the early take-off and the follow as in line3, build `shirt_node_first26`. The last test of [[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], owed before its rule went on the drone; the rule was already in `bench.conf`.*

## What was found

**The fault.** In `low1` the wearer walks 12 m, stands, and crouches twice by 0.5 to 0.8 m (low_1 to low_4), or stands behind a wall that hides the legs (low_5 to low_8). In the first two crouch flights the drone came down to **1.41 and 1.38 m** true height, mark 1.6 m. It touched nobody and stayed 1.8 m or more away. The whole set's result is in the record.

**Why.** The picture gives the drone's height by taking the wearer to be 1.72 m tall. Somebody 0.5 m shorter looks like a drone 0.8 m higher. The old guard asked the wearer's width only about steps over 0.6 m. A crouch takes about a second and the estimate follows within one, so no single step was that large.

**What does not help.** Asking the width about every step: side-on somebody is narrower, and a crouch then fits. Replayed over 31 flights the crouch still brought the drone down by 0.4 m in the middle, 2 m at worst. Nor does keeping a fast change as their share of their height (0.5 m in the middle).

**The rule now built** (`visual_height_upright`, `node/src/control/upright.hpp`, off by default): "higher than believed" counts only from a wearer known to be upright. They stop being so when 13% of their seeming height goes within about two seconds, or when they were out of sight for a second. They are again when they walk over 0.6 m/s for a second, rise as suddenly, or, seen anew, are as tall as they should be for a second. "Lower than believed" always counts, since it only sends the drone up.

Replayed (`tools/one_button/height_replay.py`, the drone's path as flown): in the crouch and wall flights flown by then the drone would be at most 0.31 m low, 0.82 with the present rule. The price: while a wearer stands still after such a loss a sinking barometer is left uncorrected and the drone sits too high, by over 0.6 m for 11% of the time against 1%. The flights decide.

## Record

- `tools/one_button/cases/low1.json` (marks in the file), flights in `sim/flights/takeoff/low1/`.
- Queued 2026-12-18, build `shirt_node_first27` (1,063 checks): `low2` (low1 with the rule), `line5` (line3 with it), `walk30` (walk17 with it). Adopted if low2 passes 8 of 8 and the other two are no worse than the defaults (line3 11 of 12; walk17 and walk29 11 and 10).

## Leads to

[[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]], [[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]]
