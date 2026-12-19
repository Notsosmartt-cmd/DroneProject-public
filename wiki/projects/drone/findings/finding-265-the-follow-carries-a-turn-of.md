---
title: >-
  Finding 265: The follow carries a turn of up to 90 degrees, and walking round the drone turns it
category: projects
tags: [drone, finding, audit]
node: finding
id: 265
number: 265
status: recorded
sources:
  - "conversation"
created: 2026-12-19T15:55:15Z
updated: 2026-12-19T15:55:15Z
summary: >-
  Fast simulator, 90 flights an angle: up to 90 degrees 98 to 100% good, never nearer than 1.5 m; 120: 92%; 150: 80%; 180: 79%, nearer than 1 m in 31%. Walked round slowly, the drone turns along, by about two thirds of the way.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 265: The follow carries a turn of up to 90 degrees, and walking round the drone turns it

## What was found

The owner's questions, 2026-12-19: how much turn can the drone take, does it keep the wearer in the middle, and can it be turned by walking round it? Fast simulator, program first49 with the drone's own settings, new torso classifier.

**One turn on the spot after 9 m straight away** (`turnangle`, 0.8, 1.1 and 1.4 m/s, 90 flights an angle):

| Turn | Good | Nearest in any | Nearer than 1 m | Under 1 m over the head |
|---|---|---|---|---|
| none | 98% | 1.54 m | 0 | 0 |
| 30, 45, 60 degrees | 99, 100, 100% | 1.55 m | 0 | 0 |
| **90** | **99%** | 1.50 m | 0 | 0 |
| 120 | 92% | 1.16 m | 0 | 0 |
| 150 | 80% | 0.81 m | 1% | 1% |
| **180** | 79% | 0.02 m | **31%** | **13%** |

So up to a right angle a turn is as good as none. Beyond 120 degrees they come back at the drone.

**In the middle of the picture** (`controller.cpp`): at all times while it follows, walking or standing, by turning on the spot: 50 deg/s for half a picture off, at most 60, nothing within 5% of half the picture (about 1.4 degrees). It never moves sideways for it. Measured: somebody standing is within 1.7 degrees of the middle 90% of the time, walking round it within 4 to 6.

**Steering by walking round it** (`steer`: standing before it, round it at 2.6 m, 6 s still, then 9 m away from it; 80 flights an angle, the turn from 8 flights each):

| Round it by | Good | Nearer than 1 m | Drone turned, at 0.4 m/s | at 0.8 m/s |
|---|---|---|---|---|
| 45 degrees | 90% | 0 | 31 | 28 |
| 90 | 88% | 0 | 60 | 47 |
| 135 | 88% | 2% | 82 | 58 |
| 180 | 78% | 15% | 97 | 58 |

- It works, slowly better than fast. The drone turns by about two thirds of the way round it and moves 3 to 6 m meanwhile, since it also keeps its distance: go by where its nose points, not by one's own angle.
- In steps of 45 to 90 degrees with a stop between, not half round at once. 6 of 320 let go for good.

**With the new search** ([[projects/drone/findings/finding-264-lost-straight-ahead-the-drone-turned|finding 264]], off by default), same seeds: up to 60 degrees 100%, 90: 97%, 120: 89%, 150: 88%, 180: 87% with 23% nearer than 1 m. Better at a full turn back (79 to 87%, 1.4 standard errors), no better between. The nearest in a straight walk falls from 1.54 to 1.22 m.

## Record

- `tools/one_button/cases/turnangle.json`, `steer.json`; seeds 71000 on. Not flown in Gazebo yet.

## Leads to

[[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]]
