---
title: >-
  Finding 147: A truer close distance made the follow worse so it should only brake
category: projects
tags: [drone, finding, audit]
node: finding
id: 147
number: 147
status: recorded
sources:
  - "conversation"
created: 2026-12-12T05:52:52Z
updated: 2026-12-12T05:52:52Z
summary: >-
  A truer close distance made the follow worse so it should only brake
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 147: A truer close distance made the follow worse so it should only brake

> **Flown with the camera level.** The owner tilted it that same evening, to about 22 degrees down ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]); rounds `tilt*` fly that view.

*2026-12-11 23:58 to 2026-12-12 00:51, rounds `rules_*`: 1.8 m up, 3.0 m behind, GPS on, the camera as mounted, the Pi's speed and detector; the tracker fix of [[projects/drone/findings/finding-145-the-early-losses-are-the-tracker|finding 145]] on in all. Problem F13; tests the fix of [[projects/drone/findings/finding-144-a-close-wearer-reads-too-far|finding 144]].*

## What was found

| Distance rules | ran 100 s | in band | too far | nearest in any flight | misread nearer than 2.5 m: mean / 95% |
|---|---|---|---|---|---|
| **none (tracker fix only)** | 3 of 3 | **72%** | 17% | **1.19 m** | +0.44 / +2.11 m |
| all three, the hands' share gradual | 3 of 3 | 60% | 29% | 0.83 m | +0.18 / +0.48 m |
| without the hands' share | 3 of 3 | 64% | 24% | 0.93 m | +0.25 / +0.59 m |
| without the 1 m/s limit | 2 of 3 | 70% | 18% | 1.10 m | +0.35 / +1.47 m |

- **The rules make the distance truer and the flying worse.** The 1 m/s limit does most of the harm: while the wearer walks off with the feet cut off it holds the distance short, the drone drops back, then the feet reappear, the distance jumps and the drone rushes.
- **The misreads hardly push the drone at the wearer.** With the old rules it was told to go ahead (over 0.3 m/s) with the wearer nearer than 2.0 m for 0.2-0.3 s in a flight, at most 0.5 m/s; with the rules 0.2-0.8 s, at most 0.8 m/s. The long misreads come while the wearer turns round, when the drone is braking already.
- The one loss (44 s) was the wearer turning round and walking past the drone about 1.1 m away, out of the picture in half a second.

**So the corrected distance is now a brake only** (`range_cut_brake_gap_m` 0.3): the follow keeps the plain reading, and when the corrected one is more than 0.3 m nearer the forward speed is kept to what stops short of it. Test: `follow_brakes_for_a_person_who_may_be_nearer`. Being flown (`rules_brake_only`).

Three flights a row: enough for the 10-point differences in band, not for the nearest approach.

## Record

- `sim/flights/places/rules_*/`, `tools/audit/results/follow_places/rules_*.csv`.

## Leads to

[[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]].
