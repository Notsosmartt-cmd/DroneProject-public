---
title: >-
  Finding 90: The node's config files and the Pi's copy held the goal's distance with other settings: the 9 m limits in the repo, the stock camera and a 9 m follow on the Pi
category: projects
tags: [drone, finding, audit]
node: finding
id: 90
number: 90
status: recorded
when: 2026-12-10 01:35-02:15
sources:
  - "local: tools/audit/results/2026-12-10/chain_conf/"
  - "local: tools/flight_profile.py"
  - "local: tools/pi_node_sync.sh"
created: 2026-12-10T07:21:06Z
updated: 2026-12-10T07:21:06Z
summary: >-
  The config files held the 2.5 m follow with the limits set for 9 m, and the Pi's copy of the node still had the stock camera, a 9 m follow and the old crop. The goal's limits are now synced and checked with the distance, the Pi's copy is replaced, built and tested, and --check-pi compares it.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 90: The node's config files and the Pi's copy held the goal's distance with other settings: the 9 m limits in the repo, the stock camera and a 9 m follow on the Pi

*A check of the settings across the workflow, 2026-12-10 01:35-02:15, asked for by the owner before the commit.*

## What was found

`tools/flight_profile.py --check` said every place was in step, and for what it compared (lens, tilt, picture size, hover height, the goal's follow distance) that was true. Two things it did not compare were out of step:

| Place | What it held | What the tested follow uses |
|---|---|---|
| `node/config/sim.conf`, `bench.conf` | the goal's distance, 2.5 m, with the limits set for 9 m: 30°/s turn, 1.5 m/s forward, 0.5 m/s back, 0.5 m/s², gain 0.4, dead band 0.5 m, no braking room, no fade, no height from the picture | 60°/s, 2.5 m/s, 1.5 m/s, 2 m/s², gain 0.8, dead band 0.05 m, braking room 1.3 m, the fade, the height from the picture (rounds R004 to R007). Only the test scripts passed these |
| The Pi's own copy (`~/node_src`, last copied 2026-12-09) | PX4's stock camera (fx 539.94, level), a 9 m follow, a 2.5 m hover, the 9 m limits, the old classifier crop | the profile camera (fx 979.89, 25° down), 2.5 m behind, 2 m up, the goal's limits, the matched crop |

The first pairing, 2.5 m with the 9 m limits and nothing protecting the gap, is the one that came within 0.5 m of the person in round R004.

**What was done:**

- The profile now holds two blocks of limits: `near_limits`, the goal's, which `--sync` writes into both config files and `--check` compares, and `far_limits`, the 9 m ones, which the follow test passes when asked for the baseline (`LIMITS=far`, the default without `NEAR=1`), so earlier sets fly as they did. `LIMITS=config` passes none.
- Flown from the config file alone (`lad_r25_conf`, 2 runs, 01:52-01:58): distance held 2.7-2.8 m, nearest 1.1 m on a stop, in band 67-72%, against 73-83% in rounds R006 and R007 with the same limits passed on the command line (2 runs each).
- The Pi's copy replaced with the repo's node (its old tree kept beside it), built there, 82 unit tests pass on the Pi, and the node starts with the synced `bench.conf`. `tools/flight_profile.py --check-pi` now compares the Pi's two config files and its 54 source and config files with the repo; `tools/pi_node_sync.sh` copies, builds and tests in one step.
- `lad_<rung>_near_drift` passes `visual_height=false`: since round R007 put the height from the picture into the goal's limits, that comparison set had it on.

## Record

- Saved output: `tools/audit/results/2026-12-10/chain_conf/` (the flight from the config alone).
- The Pi: checked 02:00, copied and built 02:02-02:03, tests 02:14; old tree at `~/node_src/node.before_20261210`.
- Limits: the hover-and-turn sets take their turn-rate limit from the config, so it rose from 30 to 60°/s for them; the limit binds only above an offset of 0.6 of the half-picture and the worst offset in those sets was 0.45, so they fly the same. The older phase 4 and 5 test scripts were not flown again with the new limit.

## Leads to

[[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]] (the limits are now where the distance is). No open problem is left from this: the two checks cover it.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
