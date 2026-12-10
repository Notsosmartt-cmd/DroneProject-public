---
title: >-
  Finding 82: With the gap protected, a follow 2.5 m behind at 2 m up stays 1.3-1.5 m from a person who stops; it does not yet hold its distance band
category: projects
tags: [drone, finding, audit]
node: finding
id: 82
number: 82
status: recorded
when: 2026-12-09 23:00-23:19
sources:
  - "local: tools/audit/results/2026-12-09/chain_try25/"
created: 2026-12-10T04:20:02Z
updated: 2026-12-10T04:20:02Z
summary: >-
  With two changes to the follow law the drone no longer flies into a person who stops at 2.5 m behind and 2 m up (nearest 1.3-1.5 m against 0.5 m); the distance is in its band 65% of the time against a mark of 90%.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 82: With the gap protected, a follow 2.5 m behind at 2 m up stays 1.3-1.5 m from a person who stops; it does not yet hold its distance band

*Measured in [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|round R004]], 2026-12-09 23:00-23:19.*

## What was found

The follow course with the people ported from the renders, the profile camera, the camera's detector, the colour check as the identity and the profile's near limits; 2 runs of 100 s a set; real-time factor 1.000.

| Set | Program | Runs that lasted | Distance held (median) | Nearest | In band | Worst offset |
|---|---|---|---|---|---|---|
| 2.5 m behind, 2 m up | before the changes | 0 of 2 (68 s; one lost the person at once) | 2.7 m | 0.5 m | 63% | 0.78 |
| 2.5 m behind, 2 m up | with the changes | 1 of 2 (the other ended at the crossing after 23 s) | 2.9 m | 1.5 m, 2.7 m | 65%, 100% | 0.52, 0.24 |
| 2.5 m behind, 2 m up, the Pi's speed | with the changes | 1 of 2 (the other lost the person 39 m away after 7 s) | 3.0 m | 1.3 m | 65% | 0.82 |
| 2 m behind, 2 m up | with the changes | 1 of 2 (100, 45 s) | 2.4 m | 0.9 m, 1.0 m | 68%, 70% | 0.60, 0.20 |

The changes: inside the standoff the person's fitted walking speed is no longer added to the forward command (`follow_ff_fade_m = 0.5`), and with the feet out of the picture the range comes from the head's row and the person's height (range source `head`, used on 5-10% of frames). Unit tests `follow_drops_the_targets_speed_inside_the_standoff` and `range_from_the_head_when_the_frame_cuts_the_feet`; 74 tests, 698 checks pass.

In the full 2.5 m run, from arrival: under 1.3 m 0% of the time, 1.3-1.8 m 7%, 1.8-3.2 m 64%, 3.2-4 m 19%, beyond 4 m 9%. Range estimate within 0.21-0.26 m of the truth (median).

## Record

- Flown 23:00-23:03 (before the changes) and 23:04-23:19 (with them); node build `~/build/shirt_node_chain`.
- Saved output: `tools/audit/results/2026-12-09/chain_try25/asis/` and `fix/` (a table per set, `ladder_report.txt`, `manifest.tsv`).
- Judged against: the profile's marks for the distance (`sim/flight_profile.json`: band 1.8-3.2 m 90% of the time from arrival, never under 1.3 m; 2 m behind: band 1.3-2.7 m, never under 1.2 m).
- Limits: 2 runs a set, not the 5 runs of 3 minutes the problem's test asks for; the colour check, not the shirt classifier.

## Leads to

[[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]] (the back-off rule and the long runs are left), [[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]] (the distance band), [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]] (turning), [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]] (the crossing).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
