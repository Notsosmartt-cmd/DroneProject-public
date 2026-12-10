---
title: >-
  Finding 83: At 2.5 m behind the follow now holds its distance 76-83% of the time, and a dead stop still brings the drone to about 1 m
category: projects
tags: [drone, finding, audit]
node: finding
id: 83
number: 83
status: recorded
when: 2026-12-09 23:39-23:59
sources:
  - "local: tools/audit/results/2026-12-09/chain_r005/"
  - "local: tools/audit/results/2026-12-09/chain_r006/"
created: 2026-12-10T05:01:49Z
updated: 2026-12-10T05:01:49Z
summary: >-
  With the fade starting inside the set distance and braking room, the follow at 2.5 m behind holds 2.6-2.7 m and is in band 76-83% of the time (65% before); a person who stops dead still ends about 1 m from the drone.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 83: At 2.5 m behind the follow now holds its distance 76-83% of the time, and a dead stop still brings the drone to about 1 m

*Measured in rounds [[projects/drone/rounds/R005-hold-the-distance-at-2-5-m-behind|R005]] and [[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|R006]], 2026-12-09 23:39-23:59.*

## What was found

The follow course at 2.5 m behind and 2 m up, the people ported from the renders, the profile camera, the colour check as the identity, 2 runs of 100 s a set.

| Round | Change | In band (1.8-3.2 m) | Distance held | Nearest on a stop | Range error (median) |
|---|---|---|---|---|---|
| R004 | the person's speed dropped inside the set distance; range from the head | 65% | 2.9-3.0 m | 1.3-1.5 m | 0.21-0.26 m |
| R005 | dead band 0.05 m, slow correction, short fit, feet offset 0.15 m, catching up to 2.5 m/s | 56-70% | 2.8-2.9 m | 0.6-1.0 m | 0.14 m |
| R006 | the fade starting 0.3 m inside the set distance; braking room for a 1.3 m floor | 76-83% | 2.6-2.7 m | 1.0-1.1 m | 0.09-0.10 m |

- **The feet offset is measured, not guessed:** in R004's logs the detector's box bottom was 34-36 px (median) below the body's own ground point at 2.5-3 m, and the box top within 4-8 px of the head: the box's bottom is the nearest foot.
- **R005's fault, from the log:** the drone slowed to 0.4 m/s on reaching the set distance (the fade started there), fell back to 3.0 m, chased at 1.2-1.3 m/s, and met a stopped person at that speed.
- **The stop uses about 1.5 m** at every distance held, which fits about 0.9 s to react and 2 m/s2 of braking from 1.0-1.2 m/s. The simulated person stops dead.
- **Starts lost:** in 3 of 8 runs the follow engaged on a person 35-38 m away and lost them within 10 s.

## Record

- Flown 23:39-23:50 (R005) and 23:52-23:59 (R006); node build `~/build/shirt_node_chain` (79 unit tests, 725 checks at R006).
- Saved output: `tools/audit/results/2026-12-09/chain_r005/`, `chain_r006/` (a table per set, `ladder_report.txt`, `gates.txt`, `stamp.txt`).
- Judged against: the profile's marks for 2.5 m behind (in band 90% from arrival, never under 1.3 m).
- Limits: 2 runs a set; the colour check, not the shirt classifier; a person who stops dead.

## Leads to

[[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]], [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]], [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]], [[projects/drone/problems/F8-the-follow-engages-on-a-person-35|F8]]

## Links

- Index: [[projects/drone/findings/findings|all findings]]
