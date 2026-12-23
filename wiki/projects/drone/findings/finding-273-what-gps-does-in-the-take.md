---
title: >-
  Finding 273: What GPS does in the take-off, the hover, the follow and the landing, and what could replace it
category: projects
tags: [drone, finding, audit]
node: finding
id: 273
number: 273
status: recorded
sources:
  - "conversation"
created: 2026-12-19T23:33:54Z
updated: 2026-12-19T23:33:54Z
summary: >-
  What GPS does in the take-off, the hover, the follow and the landing, and what could replace it
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 273: What GPS does in the take-off, the hover, the follow and the landing, and what could replace it

## What was found

The owner's question, 2026-12-19: GPS has little effect and can be replaced? A review of the code, the first automatic flight ([[projects/drone/findings/finding-272-the-first-automatic-take-off-hover|finding 272]]) and the simulated flights without GPS. Nothing was changed. **Half right: over a second or two GPS does little; over five seconds or more nothing else on this drone stops it drifting.** It is used as a speed and place over the ground, not for where in the world it is.

**Who needs it** (PX4 v1.18.0, `mode_requirements.cpp`, `offboardCheck.cpp`; the node):

| Part | Needs | Without GPS today |
|---|---|---|
| Finding and recognising the wearer | nothing | works the same |
| Take-off | a place | refused |
| Hover (Hold) | a place in the world | refused, or left for a blind descent |
| Landing | a rough place to hold the spot | comes down, drifting |
| Follow, flying (`Px4Link::send_velocity`) | a speed over the ground | Offboard refused |
| Follow, deciding | the picture gives bearing and distance; PX4's place carries the wearer between pictures and when lost | worse |
| The 40 m fence (off since 2026-12-19, 21:27) | a place | gone |
| By hand, Altitude and Stabilized | nothing | flies, as in December |

**In the first automatic flight** (`gps_use.py`; dark, 23 satellites, speed accuracy 0.13 to 0.36 m/s):

- The place and speed of GPS were used in every reading; its height was not (the barometer gave that, and was 2.4 m out after the landing).
- Each reading moved the estimate little: typically 0.11 m and 0.07 m/s.
- The motion sensors alone, from 18 moments of the hover, would have been wrong by:

| After | 1 s | 2 s | 3 s | 5 s | 8 s | 11 s |
|---|---|---|---|---|---|---|
| Speed, m/s, typical | 0.05 | 0.08 | 0.14 | 0.21 | 0.31 | 0.49 |
| Place, m, typical (worst) | 0.2 (0.4) | 0.5 (0.8) | 0.8 (1.2) | 1.3 (2.1) | 2.4 (3.5) | 3.2 (5.5) |

With GPS the same hover stayed within 0.34 m for 30 s.

**What could take its place, without a new sensor:** the ground speed from the camera ([[projects/drone/findings/finding-133-declaring-the-estimates-age-to-px4|finding 133]], problem F9).

| | GPS | Ground speed from the camera |
|---|---|---|
| Error of the speed | 0.13 to 0.36 m/s by its own account, real flight | 0.08 m/s, simulator only |
| Follow in the simulator, time at the right distance | about 80%, 8 of 8 lasted | 65 to 75%, 5 of 5 lasted |
| Heading at set-off | 1 to 2 degrees out | 7 to 20 degrees in some flights ([[projects/drone/findings/finding-139-with-gps-off-a-heading-swing|finding 139]]) |
| In the dark, as this flight | works | not shown; it needs to see the ground |
| On the ground and in the take-off | works | not shown; the camera is centimetres from the ground and the height is not known |
| On the real drone | flown | never |

## For a later change

In this order, each in the simulator first and the owner's yes before the drone:
1. **Watch only:** run the ground speed on the Pi in daylight flights beside GPS and compare the two. No change to how it flies.
2. Both fused, so that a GPS gap of some seconds does not matter. This is the most useful step: it would also have bridged the gap of H16.
3. Follow without GPS, GPS kept for the take-off and the fence.
4. Take-off without GPS last, if at all: the hardest part and the smallest gain.

## Record

`data/flight-review-2026-12-19/gps_use.py` on `log_39.ulg`. The drift figures come from one calm hover of 30 s, worked out afterwards; wind and hard turns would make them larger.

## Leads to

[[projects/drone/plan/position-and-speed-sources|position and speed sources]], [[projects/drone/plan/ground-flow-velocity-proposal|ground speed]], [[projects/drone/plan/gps-fence-only-design|GPS for the fence only]].
