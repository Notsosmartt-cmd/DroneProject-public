---
title: >-
  F15: The drone hovers when the wearer walks past it
category: projects
tags: [drone, problem, follow]
node: problem
id: F15
area: follow
status: done
track: software
found_in: 2026-12-12
sources:
  - "conversation"
created: 2026-12-12T11:52:13Z
updated: 2026-12-12T21:43:47Z
summary: >-
  The drone hovers when the wearer walks past it
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# F15: The drone hovers when the wearer walks past it

## Problem and evidence

At the speed the Pi really reaches with everything running (a picture every 0.31 s, 0.3 s of delay: [[projects/drone/findings/finding-149-with-everything-running-the-pi-sees|finding 149]]) **15 of 16 follows lost the wearer** (rounds `pi_tuned` and `pi_fullload2`, 22 degrees, three places, GPS on and off; two of them never got a lock to start with). The five looked at frame by frame all went the same way, about 40 s in: the wearer turns round, walks past the drone about 1 m away, and is out of the left side of the picture between two or three pictures. The drone then hovers for 3 s facing where they were and stops, with the wearer 1 to 3 m away the whole time. At the faster rate flown before (a picture every 0.13 s) the drone kept them in the picture: 40 of 40 flights lasted.

## Fix

`lost_turn_deg_s` in the node (off by default until flown): the drone stays where it is and turns towards the side the wearer left by, until it sees them or has turned `lost_turn_max_deg` (150). Lost near the middle of the picture (behind a tree, say) it hovers as before. With it `lost_stop_s` 6, so there is time to turn. Test: `lost_turn_goes_to_the_side_they_left_by_and_stops`.

The other way round is more pictures: a lighter detector, or the camera's own (D11).

## Test and pass mark

At the Pi's real speed, 2.0 m up and 2.5 m behind: at least 9 of 10 flights last, none nearer than 1.0 m, never locked on anyone else.

## History

- 2026-12-12 06:55: found; built; rounds `pi_turn` and `pi_turn_brake` fly it.
- 2026-12-12 08:50 ([[projects/drone/findings/finding-152-turning-after-a-wearer-who-walks|finding 152]]): 12 of 12 flights last at the Pi's speed, nearest 1.02 m; the settings are the default. Left: with other people about (round `turnreg`).
- 2026-12-12 09:30, round `turnreg` (the older assumed camera, 25 degrees and a wide picture, a picture every 0.13 s), the new settings on: **no more mix-ups than before.** The hover course 5 of 5 (wrong person 0.0-1.4 s, as in R029); the print look-alike 2 of 5 runs on the wrong person (8.8 and 9.1 s; R027b had 2 of 5, 7.3 and 8.7 s: problem L13, the training data). But the 2.5 m follow lost 2 of 5 within 8 s (5 of 5 lasted in R026): the nose dips as the drone sets off, the far wearer's top half leaves the picture, and the cut box changes height too much for the tracker. No turning was involved. Whether the new settings have a part in it is being flown (round `turnreg2`).
- 2026-12-12 10:00, round `turnreg2`: the early losses with the older camera are an old weakness, not one of the new settings: with everything taken back 5 of 5 lasted but went through the same moment (the wearer unseen for a frame or two, then caught again); without the tracker setting alone 3 of 5. The tracker remembers the half person the picture's top left and will not take the whole one back, twice the height. `tracker_cut_regain` (off by default) compares with the last whole height and the edge still in the picture; test `tracker_knows_a_person_again_after_the_top_of_the_picture_cut_them`. Being flown: round `cutreg`, ten follows and ten with other people about.
- 2026-12-12 10:55, round `cutreg` (the older camera, `tracker_cut_regain` on): the follow lasts 8 of 10 (6 of 10 without it), the hover course 5 of 5, the look-alike 4 of 5. Two things found in the two losses. (1) The wearer came back still cut by the picture's top: now matched by width when both boxes are cut by the same edge. (2) **The turn went the wrong way:** the lock had slid onto the other walker, was given up ("not target"), and the drone turned after them, away from the wearer, who ended 0.15 m away. The node now never turns after someone the lock was given up for; it hovers. This is in the settings' default since 08:50, so a node built before 10:50 has the fault (the Pi's copy of 10:29 does). Being flown: rounds `cutreg2`, `pi_turn2`.
- 2026-12-12 15:00 ([[projects/drone/findings/finding-162-with-the-cut-off-person-fix|finding 162]]): with both corrections 10 of 10 follows lasted with the older camera and 6 of 6 with the mounted one at the Pi's speed. `tracker_cut_regain = true` adopted.
- 2026-12-12 17:00: the mark is met. At the Pi's real speed 18 of 18 flights with the turn lasted (`pi_turn` and its repeat 12, `pi_turn2` 6), nearest 1.02 m, never on anyone else ([[projects/drone/findings/finding-152-turning-after-a-wearer-who-walks|finding 152]], [[projects/drone/findings/finding-162-with-the-cut-off-person-fix|finding 162]]). Closed.
