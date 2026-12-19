---
title: >-
  Finding 270: In turning walks the drone judged side-on wearers too near and flew on at one who had turned
category: projects
tags: [drone, finding, audit]
node: finding
id: 270
number: 270
status: recorded
sources:
  - "conversation"
created: 2026-12-19T18:28:09Z
updated: 2026-12-19T18:28:09Z
summary: >-
  Three faults of distance and one of giving up too soon behind most bad turning walks. Mended, walks never used for choosing are 72% good instead of 58% in the fast simulator (58 for 41 with refusals as on the real clips), passes under 1 m over the head 6% instead of 12. Gazebo does not confirm it yet: 12 good of 23 for 15.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 270: In turning walks the drone judged side-on wearers too near and flew on at one who had turned

## What was found

Fast simulator, the settings released for the drone on 2026-12-19 (first51), then the true distance beside what the program believed, turn by turn.

**1. Side-on, their width gave the distance, and it was wrong.** While the wearer is not known to be upright, the width of their box gives the distance, because a wall can hide their legs ([[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]]). Side-on and in mid-step somebody is as wide as a person much nearer: over a quarter short in 54% of such looks, where the feet's row was within about a tenth in the middle. So the drone stayed 4 to 6 m off with them in full view. Since the shoulders give the distance, the walls no longer need that rule.

**2. They turned round, and for half a second the drone flew on at them.** Their shoulders cannot be seen side-on, and the last distance from them stood: believed 3.3 m, true 3.5 falling to 2.2, the drone forwards at 1.7 m/s. The feet showed it all along.

**3. Once their feet had left the picture they were taken to slow down.** Believed 2.2 m, true 1.2 and coming on.

**4. Out of view from close by, the drone came to a stand within half a second** and they walked under it.

## What was built (branch `walks-turns`, every setting off by default)

| Setting | What it does |
|---|---|
| `range_width_when_unsure=false`, `upright_at_once=0` | the width left out of 1 |
| `shoulder_feet_nearer_s=0.1` | a shoulder distance older than this gives way to the feet's when that is **nearer**; farther is not believed, since a wall only reads farther |
| `range_carry_keep_coming=true` | somebody who comes on is not taken to slow down |
| `lost_back_s=1`, `lost_back_peak_s=0.8`, `lost_back_from_m=3` | lost close by while coming: back for a second as fast as they came. Blind, but to where it has just come from |
| `turned_within_m=5` | the brake at a turn from 5 m on, not 3 |

**Walks for choosing** (`walkg1`, `walkg3`, 480 flights): 60% good; 70 with the width out; 78 with the feet and the backing; 81 with all.

**Walks never used to choose** (`walkg2`, `walkg4`, 480 flights each, the same seeds):

| | Released | With the fixes |
|---|---|---|
| Good | 58% | **72%** |
| Under 1 m over the head | 12.3% | **6.0%** |
| Nearer than 1 m | 27% | **11%** |
| Too far for over 10 s | 26% | 19% |
| Refusals as on the real clips: good | 41% | **58%** |
| the same, under 1 m over the head | 14.2% | **5.6%** |
| Crouches and walls (384), straight lines (192) | 99.5, 100% | 100, 99.0% |

Flight by flight 50 were good only before and 116 only now; with refusals 45 and 129.

**In Gazebo, not confirmed** (13:48). The same walks and seeds, 23 flown both ways (`walk47`, `walk48` with the released settings, `walk49`, `walk50` with the fixes):

| | Released | With the fixes |
|---|---|---|
| Good | 15 | 12 |
| Nearer than 1 m | 10 | 6 |
| Under 1 m over the head | 3 | 2 |
| Too far for over 10 s | 3 | 7 |

Good only before 6, only now 3: may be chance, but it is no gain. The fast simulator expects 57 and 69% on these very walks. Crouches and walls 8 of 8 (`low34`), the first real flight's plan 12 of 12 (`first3`).

Two things Gazebo showed and the fast simulator had not:
- **No distance for 15 s** in `walk50` flight 12: the rule taken out had also covered feet and height that disagree. Put back for that case (walks3).
- **Looking round for 8 to 18 s** in most of the other bad ones, once round and more. In the fast simulator 9 in 10 such looks end within 8 s.

Being flown next: 24 walks never used for choosing, each with both versions (`walk51` released, `walk52` the fixes with that hole closed).

## Tried and left out

Stepping aside, more room for catching up, 2.8 m behind, faster backing, less of the overshoot control, more acceleration, no "wider means turning" rule: each gave back on one side what it won on the other.

## Seen on the way

- With refusals as on the clips the wearer is not found at all within the 45 s of the first look in about 6% of straight walks. SD up and down starts a new look.
- One deep crouch (`low16` flight 4, one seed) brought the drone from 2 m down to about 1 m, with the released settings as with the new ones. No straight walk looked at sank after it had been up.
- The first answer after a gap counts for the whole gap: one "not target" after 3 s out of view takes somebody to the bottom at once. Limiting that, and letting a verdict against somebody fade while they are out of view, changed nothing in 640 fast walks each, with easy and with realistic answers; left out.
- The PC is not stable under full load: Python crashed on cores 5, 14 and 15, ruby on 7 and 9, the compiler failed with an internal error, and the whole of WSL went down at 13:26. A batch flown twice gave the same numbers to the last digit (912 flights), so results are not touched.

## Record

- Fast simulator seeds 101000 (choosing), 131000 (judging). `walk49`, `walk50`, `low34`, `first3` in Gazebo against `walk47`, `walk48`, `low33`, `first2`.

## Leads to

[[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]]
