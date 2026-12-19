---
title: >-
  Finding 246: One choice half a second after a crouch was a toss-up: the height is now weighed picture by picture
category: projects
tags: [drone, finding, audit]
node: finding
id: 246
number: 246
status: recorded
sources:
  - "conversation"
created: 2026-12-19T02:01:32Z
updated: 2026-12-19T02:01:32Z
summary: >-
  low13 5 of 8. The wearer's own old track set off the crossing rule, and how low they are was chosen once, at the worst moment. Weighed picture by picture, the most sinking in 18 replayed flights falls from 0.86 to 0.31 m, low14 flew 8 of 8 and line14 12 of 12.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 246: One choice half a second after a crouch was a toss-up: the height is now weighed picture by picture

## What was found

`low13` (`shirt_node_first36`, 2026-12-18): **5 of 8, mark 8, not met**, all eight steady; `line13` not flown. Flight 3 went down to 1.43 m, flight 8 to 1.48 m, and flight 7 lost the wearer. Two causes.

**1. The wearer's own old track passed for another person.** When a wall hides the legs the tracker starts a new track and the old one stays behind without a box. As it slid off the new one the crossing rule set the trust back to its doubt level: seven such alarms in the 18 flights with shoulders (`low12p`, `low12`, `low13`), and all seven were this ghost. So the trust carried over ([[projects/drone/findings/finding-245-recognised-by-place-the-wearer-lost|finding 245]]) was gone after 5 s. A track that was the wearer and has no box no longer counts as somebody else (`LockManager::was_wearer`).

**2. How low the wearer is was chosen once, at the worst moment.** In a crouch the height by the feet is right to about 0.1 m and the one that takes them to stand is as much too high as they are down (0.6 m). The choice fell half a second after the crouch, by which came nearer to the height expected. The autopilot's height had slipped 0.1 to 0.2 m by then, so it was close to a toss-up, and it stayed for the whole crouch.

Now every possibility is weighed with every picture (`ShoulderHeight`, `node/src/control/shoulders.hpp`): standing, or down by 5 cm to 1 m, each with the feet in view or hidden; the autopilot's slipping of the last seconds goes on while that is unsure; after a gap the old height counts for less the longer it was.

| Replayed, open loop | as flown | weighed |
|---|---|---|
| 18 flights, shoulders as found in flight: most sinking | 0.86 m | 0.31 m |
| sinking over 0.3 m, over 0.4 m | 4, 3 | 1, 0 |
| over 0.4 m too high | 1 | 1 |
| 31 older crouch and wall flights, true points with 5% error: sinking over 0.3 m, over 0.4 m | 6, 2 | 2, 1 |
| over 0.4 m too high | 10 | 10 |
| 46 straight-line flights: sinking over 0.3 m, over 0.4 m too high | 0, 0 | 0, 0 |
| 48 turning walks: sinking over 0.3 m, over 0.4 m, over 0.4 m too high | 3, 2, 2 | 2, 0, 2 |

**The 18 flights are no unseen test:** the settings were first tuned on the older ones, but one was changed after looking at these. `low14` is the judge.

**Tried and not kept.** The shoulders' width learned while the wearer stands at the start: no difference. A fixed width 5% narrower: less sinking, but 10 of 18 flights over 0.4 m too high. Each picture counting for 0.15 of one: no less sinking on the 18, and 9 of them too high.

Build `shirt_node_first37`: 1,181 checks, 0 failed on the Pi, the earlier limits unchanged. One new check was written wrongly and put right: feet hidden and 9 s or more out of view, a slipped height and a crouch cannot be told apart, so it asks only that the belief errs to the low side, which sends the drone up.

**21:33: `low14` (first37) 8 of 8, met.** All eight steady at the first try (15.0 pictures a second). Lowest 1.75 m (mark 1.6), nearest 1.59 m (mark 1.0), none lost. Flight 7, the 1.2 m wall, flew at 2.85 m in the last 20 s; this set has no mark for too high.

One set of eight proves no build: first32 also had 8 of 8, and its successor, the same in all eight by replay, 5 of 8 ([[projects/drone/findings/finding-240-the-crouch-rule-flown-as-builds|finding 240]]). So a second set never flown before was written at 21:45 (`low15`: other directions, depths, times, walls and seeds, the same marks).

**The same program on the Pi**, two clips at 15 pictures a second with the person detections given, twice each, nothing else running: 388 or 389 of 389 pictures worked with and without shoulders; the shirt check 39 to 49 ms in the middle with them, 36 to 40 without.

**22:46: `line14` (first37) 12 of 12, met** (mark 11). Median height over the last 20 s 1.96 to 2.12 m (mark 1.7 to 2.3), nearest 1.66 m, too near for 0.6 s at most (mark 5), too far for 5.5 s at most (mark 10). All twelve steady, 14.5 to 15.0 pictures a second; flight 3 was set aside once at 7.7, beside a replay that took 13 of the PC's 32 threads, and flown again.

Next: `low15` (8 of 8), `walk38` (10 of 12).

## Record

- Replay: `FOUND=1 tools/one_button/shoulder_rows.py`, then `tools/one_button/shoulder_replay.cpp` (mode 3, `TAU=0.3`).

## Leads to

[[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], [[projects/drone/findings/finding-245-recognised-by-place-the-wearer-lost|finding 245]]
