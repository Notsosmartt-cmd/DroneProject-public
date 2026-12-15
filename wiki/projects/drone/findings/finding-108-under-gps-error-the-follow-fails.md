---
title: >-
  Finding 108: Under GPS error the follow fails every run
category: projects
tags: [drone, finding, audit]
node: finding
id: 108
number: 108
status: recorded
sources:
  - "conversation"
created: 2026-12-10T23:41:01Z
updated: 2026-12-10T23:41:01Z
summary: >-
  Under GPS error the follow fails every run
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 108: Under GPS error the follow fails every run

## What was found

Round R022 flew the 2.5 m follow with the adopted stack, one run per PX4 start (so a failed run cannot put the next out of step with the walking figures), in the PX4 build with the GPS error presets (`~/PX4-gpsnoise`) and the height drift on in every set.

| set | GPS error (switched on 10 s after arming) | how the run ended |
|---|---|---|
| nogps a | none | lasted the 100 s |
| gps1 a | open ground | lost after 78 s (in band 50%, out to 16.9 m) |
| gps3 a | under trees | no lock within 150 s; "GPS PDOP too high" before take-off |
| nogps b | none | lasted the 100 s |
| gps1 b | open ground | lost after 23 s, never in band, 3.7-13.4 m |
| gps3 b | under trees | no lock within 150 s |
| gps1 c | open ground | no lock within 150 s |
| gps3 c | under trees | lost after 5 s |

Without the error both runs lasted; with it all six failed: three never locked (the drone wandered while it waited for the lock), three lost the person after 5-78 s with the distance swinging from 1.5 to 17 m. The round R017c result was the GPS error, not the runs' start. As built, the follow leans on PX4's GPS position for its velocity commands; with open-ground or under-trees error it cannot hold a 2.5 m gap.

## Record

- 2026-12-10 18:08-18:40, round R022, no render running: `tools/audit/results/2026-12-10/chain_r022/`.
- Round: [[projects/drone/rounds/R022-gps-error-with-one-run-per-px4|R022]].

## Leads to

[[projects/drone/problems/S8-gps-and-height-errors-are-not-in|S8]]: the error is now in the loop and the follow fails under it. The fix is the options already on S8's page (a camera-based position for control, the raw GPS for the fence only), a larger piece of work for the checkpoints that fly under trees.
