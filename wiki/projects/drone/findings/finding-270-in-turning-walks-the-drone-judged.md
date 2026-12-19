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
  Three faults of distance and one of giving up too soon behind most bad turning walks. Mended, walks never used for choosing are 72% good instead of 58% in the fast simulator (58 for 41 with refusals as on the real clips), passes under 1 m over the head 6% instead of 12. In Gazebo there is no gain (26 and 25 good of 35), so they are not adopted.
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

**In Gazebo: no gain.** With the package's settings in both versions:

| Pairs | Released | With the fixes |
|---|---|---|
| 24 walks never used for choosing (`walk53`, `walk54`) | 18 good | 18 good |
| with `walk48` and `walk50`, 35 pairs | 26 good | 25 good |
| nearer than 1 m, of 35 | 11 | 5 |
| too far for over 10 s, of 35 | 3 | 7 |

They keep the drone off the wearer and cost as much in falling behind. **Not adopted.** Crouches and walls 8 of 8 (`low34`), the first real flight's plan 12 of 12 (`first3`).

**Only the part that makes the distance true** (without the earlier brake and the backing after a loss), the same 24 walks, `walk56`: 18 good for 18, nearer than 1 m in 4 for 6, under 1 m over the head in 1 for 3, too far for over 10 s in 4 for 1. No gain either.

**A first comparison was void.** `walk47` and `walk51` were called "the released settings" but had been made from an older set without the package's search and braking settings, and `walk49` and `walk52` lacked them too: 36 pairs. Found at 14:50 from the flights' own records. `tools/one_button/as_released.py` now makes such sets from the package and checks them. The tests before the release are not touched: `first2` and `low33` flew the package's settings to the letter, and `first_pi` the package itself.

**Why the fast simulator promised more:** on the same walks it has the drone lose the wearer for over 6 s in 2% of losses with the fixes, Gazebo in 9 to 11%. Distances and speeds agree between the two; losses do not.

What the void flights still show, since it does not hang on the search settings:
- **No distance for 15 s** in `walk50` flight 12: the rule taken out had also covered feet and height that disagree. Put back for that case (walks3).
- With the fixes the drone judges somebody over 3.5 m away to be nearer than 3 m half as often in the turns it hardly moves (18 to 9%), and comes nearer than 1 m in half as many flights (20 to 10 of 47).
- In both simulators the long losses are time **out of the camera's view**: 6 of 7 seconds. In view again they are followed within about a second.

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
