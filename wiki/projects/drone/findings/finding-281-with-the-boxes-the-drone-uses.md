---
title: >-
  Finding 281: With the boxes the drone uses today's classifier refuses the wearer's back on 44% of its own pictures, with right boxes on 19%
category: projects
tags: [drone, finding, audit]
node: finding
id: 281
number: 281
status: recorded
sources:
  - "conversation"
created: 2026-12-20T18:53:31Z
updated: 2026-12-20T18:53:31Z
summary: >-
  The drone camera's own recordings are labelled (1,036 crops, 657 of the wearer, 77 readable daylight backs). On the same backs today's pair refuses 19% with right boxes and 44% with the chip's, which sit 66 px too high (52% in flight); the boxes shifted down by fixed figures give 25%. What is left, 13 to 26% by model, is the classifier's and as on the phone photos
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 281: With the boxes the drone uses today's classifier refuses the wearer's back on 44% of its own pictures, with right boxes on 19%

*2026-12-20, 13:47 to 13:54. The owner: "Label the recordings". Pool `real_drone_2026-12-19_20`, test only, private: the first two daylight flights ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]], [[projects/drone/findings/finding-280-the-second-real-follow-a-feeder|finding 280]]), the bench run and the night clips of 2026-12-19. Nothing is trained, picked or tuned on it. The second flight's box figures are measured for the first time here.*

## What was found

**1. The boxes cost more back views than the classifier does.** The same 369 crops of the wearer in the two daylight flights, today's pair, with the stock detector's boxes (right), with the drone's own boxes (66 px of 1,280 too high in the middle, [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]), and what it said in flight. "Target" / "can't tell" / **"not target"**, %:

| View | Crops | Right boxes | The drone's boxes | Said in flight |
|---|---|---|---|---|
| front | 228 | 96 / 2 / **2** | 94 / 3 / **3** | 95 / 3 / **2** |
| side | 64 | 92 / 0 / **8** | 89 / 0 / **11** | 88 / 0 / **12** |
| **back** | 77 | 55 / 26 / **19** | 45 / 10 / **44** | 42 / 6 / **52** |

- On the backs the high boxes add **25 points of refusals (8 to 39; pieces of 5 s drawn again, 14 of them)**. The replay gives the flight's answer in 91% of the crops.
- **The shift taken out by D20's fixed figures** (41 px for a box under 270 px tall, 71 over 310, learned on half of the first flight) brings the backs from 44 to **25%** refused (-19 points, -36 to -5), all views from 13 to 8% (-9 to -1). On the second flight, which the figures never saw, 38 to 19% on 16 crops.
- The box cuts off the legs and puts air over the head; from the front the heart still stands in it.

**2. What is left is the classifier's, and is the same as on the phone photos.** With right boxes the daylight backs are refused: today's 19%; version 3.2's other runs 18 to 38%; version 3.7's runs 13, 21, 26%; its five runs averaged 16%. Finding 275 had 17 to 32% on the phone's. Rendered backs of this size: 1 to 7%. So the gap is real on the drone's camera, for every model.

**3. Version 3.7 bears the high boxes better from behind and worse from the side and front:** backs 18 to 22% refused with them (today's 44%), side views 14 to 25% (11%), front 9 to 11% (3%) for single runs. All views together: 9 to 15% against 13%. No model is better throughout.

**4. Everything else holds.**

| | Crops | Today's pair |
|---|---|---|
| the wearer at night, all from the front | 171 | 100% target |
| the wearer indoors, front and side / back | 69 / 20 | 88 / 65% target, 12 / 10% refused |
| two other people in daylight | 75 | 0% target |
| another person at night, light jacket | 80 | 6% target (version 3.7: 0 to 1%) |
| the same person without the shirt, indoors | 218 | 0% target |
| the shirt held in the hand | 52 | 13% target |

## What this does not show

- Pictures half a second apart are alike: the 77 backs are 14 pieces of 5 s, one wearer, one yard, one afternoon. Differences between models of some points mean nothing here.
- Nobody else wears blue in these recordings, so nothing is said about look-alikes.
- The lock: it held through the refusals in the first flight (96.7% of the follow), with refusals counted a third while nobody else is in view ([[projects/drone/findings/finding-268-refusals-counted-a-third-while-nobody|finding 268]]).
- The shift was tried on the PC; nothing on the drone is changed.

## Record

- Labels: `sources/downloads/real_drone_2026-12-19_20/` (`RULES.md` written first, `labels.csv`, `MANIFEST.md`), in the private list and copied. 1,113 people found; 25 no person, 52 the shirt held in a hand. A second pass over the 388 daylight crops of the wearer: label the same in 387, view in 377. Before it 20 borderline backs were looked at enlarged and four changed, so it is not wholly independent.
- `tools/audit/drone_crops.py`, `drone_pool.py`, `drone_scores.py`; `tools/audit/results/2026-12-20/drone_scores.txt`.

## Leads to

- [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]: its second test, answered. The shift is the cheapest gain there is for real backs: no data, no training.
- [[projects/drone/problems/L20-real-back-views-of-the-wearer-are|L20]] and row 6 of [[projects/drone/plan/data-version-next|the next version]]: what is left after the boxes.
