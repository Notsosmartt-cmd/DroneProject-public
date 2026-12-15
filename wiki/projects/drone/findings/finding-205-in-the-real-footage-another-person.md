---
title: >-
  Finding 205: In the real footage another person covers the wearer in 23 percent of sightings and an object in 10 percent
category: projects
tags: [drone, finding, audit]
node: finding
id: 205
number: 205
status: corrected
sources:
  - "sources/downloads/real_2026-12-12/labels.csv"
created: 2026-12-15T20:28:42Z
updated: 2026-12-15T21:41:16Z
summary: >-
  In the real footage another person covers the wearer in 23 percent of sightings and an object in 10 percent
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 205: In the real footage another person covers the wearer in 23 percent of sightings and an object in 10 percent

*Counted 2026-12-15, 15:40-16:00 EST, from the labels of [[projects/drone/findings/finding-204-the-real-footage-is-labelled-4|finding 204]]. No training, no render.*

## What was found

**The wearer's 794 sightings in the footage of 2026-12-12**

| Clip | Sightings | Print in view | Another person over 20% of the box | Hidden by an object | Cut by the picture's edge |
|---|---|---|---|---|---|
| Park and woods (2642), with a companion | 365 | 87% | 35% | 11% | 6% |
| Playground (2643) | 165 | 93% | 4% | 15% | 2% |
| Parking lot at dusk (2645), alone | 59 | 100% | 0% | 0% | 12% |
| Mall (2646) | 107 | 90% | 29% | 0% | 0% |
| Mall (2647) | 52 | 85% | 8% | 2% | 0% |
| Mall (2648) | 46 | 91% | 22% | 37% | 0% |
| All | 794 | 89% | 23% | 10% | 4% |

- **Another person:** 179 of 794, and 27 more boxes that hold the wearer and someone else together: about one sighting in four. A second box on the wearer themself is not counted. The renders drop such crops before training: 102 of 1,823 in version 3.5's pilot (5.6%) and 167 of 4,352 in version 3.2 a (3.8%) ([[projects/drone/rounds/R031-audit-real-and-rendered-coverage-and-specify|R031]]).
- **An object:** 83 of 794, where both passes saw the torso partly behind a post, a rail, play equipment, branches or a string of lights.
- **Missed altogether:** in 23 of the 242 frames where the detector found nobody the wearer was there: 12 on the playground, half hidden by the equipment or small, and 11 in the park clip, too close to the phone or among branches.

**The shirt model's saved answers** (version 3.2 a, seed 2, the top class with no threshold; they were stored when the footage was first scanned):

| | Crops | Called target |
|---|---|---|
| Target | 729 | 371 (51%) |
| Not target | 3,719 | 33 (0.9%) |
| Can't tell | 145 | 2 |

- Targets found by clip: playground 26%, park 53%, the three mall clips 62 to 64%, parking lot 68%. By the crop's height: 40% under 150 px, 48% from 150 to 400 px, 58% over 400 px.
- 9 of the 33 wrong accepts are boxes that overlap the wearer's.
- [[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|finding 166]] had 45 of 69 targets found (65%); that sample took the tallest crops.

## What this does not show

- The drone's camera or its height: a phone at eye level, one day.
- Whether rendering overlapped or half-hidden people would raise these scores: nothing was trained.
- A count of other people overlapping one another: a second box on the same person cannot be told from another person without knowing who each is. The figure of 32% of all boxes, given in the session before the labels were done, includes such second boxes.

## Record

`sources/downloads/real_2026-12-12/labels.csv` and `frames.csv` (on this machine); the model's answers are the `prediction` column of `sources/downloads/real_review_2642/boxes.csv`. The counts are printed by the session's checks and can be made again from those two tables.

## Leads to

[[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]]: a person in front of or beside the wearer in the crop, left out of versions 3.5 and 3.6, now has a measured share. [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]]: half-hidden people. Both are named in [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]] under what is left out, for the owner to decide. [[projects/drone/problems/C20-the-test-crops-hold-no-target-with|C20]]: the playground, where people bend and climb, is where the model finds fewest.

## Corrected 2026-12-15, later

- **The renders are nearer to the real footage than the text above suggests.** It set a share of box area (23%, real) beside a share of pixels (3.8 to 5.6%, rendered). By the same box measure, on crops with the print in view, somebody covers the wearer in 165 of 710 real crops (23%), 131 of 886 in version 3.2 a (15%) and 37 of 207 in version 3.5's pilot (18%). The renders drop 3.0% and 4.4% of the wearer's crops.
- **Cover costs the model little.** Targets found: 259 of 488 clear (53%), 77 of 165 covered by a person (47%), 33 of 64 behind an object (52%). The playground is hard even in the clear (37 of 125, 30%), so hiding is not what makes it the worst clip.
- **Wrong accepts gather beside the wearer:** 7 of 194 people whose box the wearer covers by over 20% (3.6%), 26 of 3,525 others (0.7%).

`data/real-footage-review-2026-12-15/cover_effect.py`, output `cover_effect.txt`.
