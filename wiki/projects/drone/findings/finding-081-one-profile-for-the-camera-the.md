---
title: >-
  Finding 81: One profile for the camera, the heights and the follow distance; the follow flown down the rungs toward the owner's goal of 2 m behind at 2 m up
category: projects
tags: [drone, finding, audit]
node: finding
id: 81
number: 81
status: recorded
when: 2026-12-09 22:00-22:47
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:03:46Z
updated: 2026-12-10T04:03:46Z
summary: >-
  One profile for the camera, the heights and the follow distance; the follow flown down the rungs toward the owner's goal of 2 m behind at 2 m up
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 81: One profile for the camera, the heights and the follow distance; the follow flown down the rungs toward the owner's goal of 2 m behind at 2 m up

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**One profile for the camera, the heights and the follow distance; the follow flown down the rungs toward the owner's goal of 2 m behind at 2 m up** (2026-12-09 22:00-22:47; three more ladder sets were scored afterwards, see (f); `docs/SIM_SETUP.md`, "One camera, one height, one follow distance"; `docs/SIM_PLAN.md`, phase 8B).

- (a) The sync. `sim/flight_profile.json` and `tools/flight_profile.py` now set the Gazebo camera (the AI Camera's published 66.3-degree lens, 1280 x 960, tilted 25 degrees down, in place of PX4's level 99.7 degrees), the node's configs, the truth tools, the follow test and its marks; `--check` reports all in step and two gaps: rungs r3 and r2 lie outside the stills' viewpoint grid, which starts 4 m from the camera (candidate 13). Checked in Gazebo: `camera_info` fx 979.888 px; in the first follow with it the true and detected boxes were 16 px apart on a person about 330 px tall and the range estimate within 0.20 m (median). The node's height-based range assumed a level lens (2.6 m read for a true 2.0 m at the goal rung with the tilt) and now works from the head and feet rows with the tilt and the pitch (72 unit tests, 691 checks pass). `DRONE_CAM=stock` reproduces finding 79's flown viewpoints from the old logs (7.2 / 9.9 / 11.6 m, 4.7 / 5.1 / 5.6 m, back 80%).
- (b) The 2 m goal, worked out: at 2 m behind and 2 m up the person spans 8 to 45 degrees below the horizon and fills about two thirds of the picture's height; a level lens shows head to waist, a tilt of 19-34 degrees shows head and feet. A person walking across at 1.3 m/s needs 37 degrees a second of turn (8 at 9 m) against a cap of 30.
- (c) The ladder, flown (`tools/chain_gazebo_leg.sh lad_*`: the follow course with the ported people, the camera's detector, the colour check as the identity so the lock rule does not decide, 2 runs of 100 s a set, PC speed unless said; real-time factor 1.000): at 2 m behind and 2 m up, 0 of 4 runs lasted (43-47 s), the drone closing to 0.3-0.5 m of the person, with today's limits and with the near limits alike; at 3 m and 2.5 m up with the near limits 0 of 2 lasted (49 and 75 s), nearest 1.2-1.3 m against a floor of 1.5 m, worst offset 0.45-0.71 of the half picture; at 4 m and 3 m up with the near limits both runs lasted, never under 2.4 m, in band 83-89% (mark 90%), and with today's limits one run lasted (in band 70%) and one ended at 24 s at the crossing: the tracker swapped the two people's track numbers and the person's track carried the other's evidence of -8. Range estimate within 0.21-0.35 m of the truth (median) at every rung; no set passed its marks.
- (d) Why the 2 m rung failed (timeline of `lad_r2_near` run 1): the person stopped and the true gap fell from 2.2 m to under 0.4 m in 2 s while the follow law still commanded 0.7-0.9 m/s forward from the person's fitted walking speed (a 1.5 s window) and the range read 1.65-1.80 m, because with the feet out of the picture the nearest ground the tilted lens sees is 1.8 m ahead. The near limits (60 degrees a second, 1.5 m/s back, 2 m/s2, 0.2 m dead band, gain 0.8) do not touch either cause.
- (e) With `identity = truth` (the first try) a run ended at a crossing: the tracker swapped the two people's numbers, and truth identity answers "can't tell" on a back view as the label rule does, so the lock could not return; the colour check holds the shirt figure from every side (locked 99% of the frames of finding 79's recording).
- (f) The owner's decisions (2026-12-09): the wearer is 1.75-1.85 m (1.80 m in the profile); prop guards go on the buy list; version 3.5 is proposed in writing and renders nothing until the owner's yes; the follow is one close distance, not a series of distances (the follow goal page). The remaining three sets, flown after this was written: 6 m behind at 4 m up passed 2 of 2 (never under 4.1 m, in band 97-98%); 9 m behind passed 1 of 2 (the other ended at the crossing); 2 m behind at the Pi's speed failed (nearest 0.6 m). The full table is in round R003. Outputs: `tools/audit/results/2026-12-09/chain_ladder/`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 81 | One flight profile for camera, heights and follow distance; the follow ladder toward 2 m behind at 2 m up | Gazebo camera now the AI Camera's lens, tilted 25 degrees (fx 979.888 px reported; boxes 16 px apart; range within 0.20 m); 2 m and 3 m rungs fail (the drone closes to 0.3-1.3 m when the person stops), 4 m with the near limits holds 2.4 m and 83-89% in band | 2026-12-09 22:00-22:47 | `results/2026-12-09/chain_ladder/` (set tables, `ladder_report.txt`, `manifest.tsv`) | register rows S1, F1-F7, L9 in `docs/STAGED_PLAN.md`; `docs/SIM_PLAN.md` phase 8B; candidates 13-15; version 3.5's proposal |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
