---
title: >-
  F13: The level camera cuts off the feet at the follow distance
category: projects
tags: [drone, problem, follow]
node: problem
id: F13
area: follow
status: done
track: software
found_in: 2026-12-11
sources:
  - "conversation"
created: 2026-12-12T02:01:29Z
updated: 2026-12-12T21:43:47Z
summary: >-
  The level camera cuts off the feet at the follow distance
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# F13: The level camera cuts off the feet at the follow distance

## Problem and evidence

The camera is level ([[references/drone-camera-mount-as-built]]); the profile and every follow flown so far assume 25 degrees down. Computed from the published lens (33 degrees below level at the bottom of the turned picture), not measured:

- With the lens 2 m up and the drone level, the ground shows only from 3.06 m ahead (1.61 m with the tilt). At 2.5 m the feet are out of the picture; a 5 degree nose-down pitch brings that to 2.55 m.
- The node's distance comes from the feet. Without them it takes the nearest of the picture's bottom row and the cut box's height, and **reads about 3.06 m whether the wearer is at 1.5, 2 or 2.5 m**: it would keep flying towards someone who is already too close. The head's row is not used there, because the lens is only 0.2 m above a 1.8 m wearer and the rule asks for 0.3 m (`head_above_min_m`).
- What is left is the wearer's learned width. It is right only from the side it was learned: learned from behind, a wearer who turns side-on at 1.5 m would read about 2.5 m.
- The node does not start a follow unless the whole person is in the picture, so it could not engage nearer than about 3.1 m.
- The height correction from the picture (F4) needs head and feet, so it stops too, and the ground-flow velocity (F9) takes its scale from that height and has less, farther ground to look at.

## Fix

First fly it as built in Gazebo (S15) to see how bad it is. Then, in software: a distance that does not need the feet (the shoulders or the torso box, whose size the node already sees), and a rule that a cut-off person inside about 3 m is never approached. If that is not enough the flight itself has to change, which is the owner's choice: about 1.6 m up at 2.5 m behind, or about 3.1 m behind at 2 m up, both of which show the feet with the drone level.

## Test and pass mark

Gazebo with the as-built camera at the Pi's speed, the wearer walking, stopping and turning side-on: the nearest approach 1.0 m or more in every run, and the distance inside its band as often as with the tilted camera.

## History

- 2026-12-11: found while checking what the camera's mount changes ([[projects/drone/plan/camera-mount-changes]]).
- 2026-12-11 22:35 ([[projects/drone/findings/finding-143-with-the-camera-as-mounted-the|finding 143]]): confirmed in Gazebo: 0 of 3 at the goal, nearest 0.61 m. 1.8 m up with 3.0 or 3.5 m behind held 3 of 3 each. Left: the rule for a wearer whose feet are cut off, and the owner's choice of place.
- 2026-12-11 23:00 ([[projects/drone/findings/finding-144-a-close-wearer-reads-too-far|finding 144]]): why it misreads, and a fix in the node (off by default until flown). Being flown at 13 places with and without GPS.
- 2026-12-11 (tilt): the best downward tilt for this rolled camera is about 25 degrees (22 to 28 fine), worked out from the lens and the follow band; at 25 degrees the feet are in the picture from 1.2 m ahead and there is room for 10 degrees of drone pitch. A diagram of the angle, the wedge and the check is `docs/qav250-reference/camera-tilt-diagram.png`; the reasoning is under "Tilt" on [[references/drone-camera-mount-as-built]]. Not measured on the drone.
- 2026-12-11 23:20 ([[projects/drone/findings/finding-145-the-early-losses-are-the-tracker|finding 145]]): two of three flights at the goal came within 0.26 and 0.15 m after losing the wearer.
- 2026-12-12 00:55 ([[projects/drone/findings/finding-147-a-truer-close-distance-made-the|finding 147]]): the rules of finding 144 make the distance truer but the follow worse (in band 60% against 72%). They now only brake; being flown.
- 2026-12-12 01:00: **the camera is no longer level.** The owner tilted it on the evening of 2026-12-11; about 16 degrees down, likely 11 to 20 ([[projects/drone/findings/finding-146-the-cameras-tilt-read-from-the|finding 146]]). Worked out for 16 degrees the feet are in the picture at 2.5 m behind and 2.0 m up with 9 degrees to spare. Everything flown as "as mounted" before this line was level. Rounds `tilt11` to `tilt25` fly the new view.
- 2026-12-12 ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]): the owner has angled the camera about 22 degrees down (no longer level): with the lens 2 m up and the drone level the feet at 2.5 m are 38.7 degrees below level and the picture reaches 55 degrees below, so they are in the picture, and the ground shows from about 1.4 m ahead. The level-camera case this problem was written for no longer matches the drone; the software rule for a cut-off wearer is still wanted for hard braking (the nose lifts up to 11 degrees).
- 2026-12-12 01:25: the tilt is now 22 degrees, give or take 2 ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]). Worked out: 2.0 m up and 2.5 m behind sits in the middle of the picture (15 degrees of room both ways). Ten places and the effect of a wrong tilt setting are being flown (rounds `tilt22*`).
- 2026-12-12 06:00 ([[projects/drone/findings/finding-150-at-22-degrees-every-place-tried|finding 150]]): at 22 degrees all 40 flights held; 2.0 m up and 2.5 m behind is good again. At the Pi's measured speed it is still to be shown.
- 2026-12-12 17:00: closed for the camera as it is now (22 degrees down). The last 24 flights at 2.0 m up and 2.5 m behind (rounds `pi_turn`, `pi_turn2`, `chip14`, `rolled`, with the wearer stopping and turning): nearest 1.01 m, and in band as often as with the assumed camera at the chip's speed ([[projects/drone/findings/finding-163-the-follow-flies-as-well-with|finding 163]]). If the camera is ever level again this comes back.
- 2026-12-16: the 22 degrees are against the frame. The real drone hovers 10.4 degrees nose-up, so in the air the camera looks about 12 degrees down ([[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]]), as in the case of 2026-12-12 01:00. At 2.5 m behind and 2 m up the feet are 6 degrees from the edge, and they left the picture in the hand-over flights. The flights that closed this problem were on the stock drone, which hovers level. Not opened again yet: the hand-over flights on the fitted drone will show whether the follow holds.
