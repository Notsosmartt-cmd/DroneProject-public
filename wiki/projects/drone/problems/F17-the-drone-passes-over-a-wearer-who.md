---
title: >-
  F17: The drone passes over a wearer who turns round and walks back at it
category: projects
tags: [drone, problem, follow]
node: problem
id: F17
area: follow
status: done
track: software
sources:
  - "conversation"
created: 2026-12-12T22:44:47Z
updated: 2026-12-13T01:43:30Z
summary: >-
  The drone passes over a wearer who turns round and walks back at it
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# F17: The drone passes over a wearer who turns round and walks back at it

## Problem and evidence

**A collision in real life.** In the first flights of the crossing course (round `course_cross`, 2026-12-12, 17:00-17:30; the mounted camera, the chip's speed, 2.0 m up, 2.5 m behind) the drone passed over the wearer in 6 of 6, 0.01 to 0.27 m away over the ground, with **-0.02 to 0.07 m between its body and their head**.

Walking across was not the cause. At the end of a leg the wearer turns round on the spot and walks straight back at 1.3 m/s. The drone is 2.9 m behind, flying 1.1 m/s towards them:

- for half a second it goes on at 0.9 m/s, because the wearer's speed is fitted over 0.5-1.5 s and still reads "walking away";
- its speed changes by at most 2 m/s each second, so it is backing only a second later;
- by then they are 0.8 m apart and closing at over 2 m/s; the wearer leaves the picture and the drone stops where it is, in their way.

The braking rule ([[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]) is for someone who stops, and the follow course only ever had the wearer turn back past the drone, never at it: there the true distance over the ground was 1.31 m or more in all 24 recent flights.

## Fix

Two changes in the node, off until flown:

1. **Brake harder than it speeds up** (`max_brake_accel_m_s2`), allow for a wearer who walks nearer (`follow_brake_closing`), back away a little faster (`max_backward_m_s`).
2. **Up and out of the way** (`node/src/control/escape_climb.hpp`, `escape_near_m`): when the measured distance shrinks so fast that they would be within 0.5 m in 0.4 s, or they vanish from close by while coming nearer, climb 1.5 m at 1.5 m/s; come down once they have been seen beyond 2 m for a second.

## Test and pass mark

The crossing course, 10 flights with GPS on and off: never within 0.7 m over the ground with less than 1.0 m over the head. And the ordinary follow no worse than before (round `rolled`: in band 74-78%).

## History

- 2026-12-12 17:45: found with the courses built for [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]], [[projects/drone/problems/F8-the-follow-engages-on-a-person-35|F8]] and [[projects/drone/problems/L4-no-lock-at-the-start-when-the|L4]]. `tools/audit/gap_score.py` measures the true gap.
- 2026-12-12 18:05, rounds `cross_brake`, `cross_up`, `cross_both` (3 flights each): not enough. Least room over the head: braking alone -0.02 m, the climb alone 0.03 m, both 0.03 m. The drone still flies 1 m/s forward for almost a second after the wearer has stopped to turn: the speed fit is slow (a shorter one is too noisy: 0.5 m/s at 0.35 s), and the command is smoothed over 0.2 s.
- 2026-12-12 18:32, rounds `cross2_both`, `cross2_brake`, `norm2_both`: **the three quicker steps together work.** The wearer's walking speed is no longer matched once the measured distance shrinks (`follow_closing_to_m_s` 0.8), braking is not smoothed (`brake_filter_tau_s` 0), and the climb starts earlier and faster (0.7 m within 0.6 s, 3 m/s). Six passes in 3 flights: 1.39 m or more over the head. Without the climb: 0.00-0.10 m. The ordinary follow: nearest 1.65 m over the ground (1.31 before), in band 78% (77-79 before), the climb used once or twice a flight. Being flown: the full mark (`cross3`, `norm3`, `face3`, `far3`).
- Open: after the second pass the wearer is lost and the follow ends in a hover at about 3.5 m (safe, but it ends). **The climb needs free air above: not for flight under trees.**
- 2026-12-12 19:20 ([[projects/drone/findings/finding-165-a-wearer-who-walks-back-at|finding 165]]): the mark is met (11 flights, GPS on and off, 1.34 m or more over the head; the ordinary follow no worse). The default since now. Left: the follow ending after the second pass (round `cross4`).
- 2026-12-12 20:45 ([[projects/drone/findings/finding-165-a-wearer-who-walks-back-at|finding 165]]): after a pass the drone looks behind itself and stops for someone who may be the wearer: 10 of 10 flights last, GPS on and off, 1.32 m or more over the head. No worse among other people ([[projects/drone/problems/L15-a-wearer-standing-far-off-in-plain|L15]] is another matter). Closed for open ground. Under trees the climb cannot be used: to be solved before the tree stage.

## Links

[[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]], [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]], [[projects/drone/problems/F7-bare-props-close-to-the-wearer|F7]]
