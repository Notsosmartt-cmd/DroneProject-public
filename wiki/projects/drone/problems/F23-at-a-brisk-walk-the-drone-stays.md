---
title: >-
  F23: At a brisk walk the drone stays half a metre too far behind
category: projects
tags: [drone, problem, follow]
node: problem
id: F23
area: follow
status: found
track: software
found_in: R043
sources:
  - "conversation"
created: 2026-12-19T11:31:25Z
updated: 2026-12-19T11:31:25Z
summary: >-
  At 1.4 m/s the drone follows at 3.0 m instead of 2.5, on the PC and on the Pi alike: at the edge of too far (3.2 m from its middle), so the time too far is 4 to 14 s by chance.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# F23: At a brisk walk the drone stays half a metre too far behind

## Problem and evidence

A wearer who walks straight away at 1.4 m/s (`line_04`), once the drone has caught up, distance from the lens:

| | Distance kept | Wants |
|---|---|---|
| `line14`, `line16`, `line17`, `line18` (PC) | 3.02, 3.06, 3.03, 2.99 m | 1.42 to 1.45 m/s |
| `low_pi1`, `low_pi2` (real Pi) | 2.99, 2.99 m | 1.40, 1.41 m/s |
| for comparison: 0.8 m/s, PC and Pi | 2.63, 2.57 m | 0.88, 0.84 m/s |

From the drone's middle 3.0 m are 3.08, and too far begins at 3.2. So the longest time too far is 4.5 to 6.9 s on the PC and 13.6 and 12.8 s on the Pi ([[projects/drone/findings/finding-257-with-the-real-pi-in-control|finding 257]]), with the same distance kept.

A likely cause, to be checked: the braking room. Forward speed is kept to what still stops 1.3 m short of somebody who stops dead (2 m/s2, 0.5 s to react): at 3.0 m that allows 1.6 m/s, at 2.5 m only 1.2.

## Fix

Open. It pulls against [[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]], where more braking room is what keeps the drone from passing close over the head.

## Test and pass mark

`line_04` ten times on the fast simulator and the real Pi's `pi_line_04`: too far for at most 10 s every time, and F22 no worse.

## History

- 2026-12-19, 08:18: the cause is the braking room. With 0.4 s to react instead of 0.5 the fast simulator has `line_04` good in 100% instead of 64% ([[projects/drone/findings/finding-259-stepping-aside-halves-the-near-approaches|finding 259]]). Being flown in Gazebo and on the real Pi.
- 2026-12-19, 08:35: Gazebo with 0.4 s, first torso classifier, none disturbed: `line21` 12 of 12, `low30` (crouches and walls) 8 of 8. The real Pi (`low_pi4`) flies with it now. In no settings file yet.
- 2026-12-19, 09:33: the real Pi with 0.4 s: `low_pi4` 3 of 3, `pi_line_04` too far for 3.6 s (6.8 s with 0.5). Flown and met in Gazebo, too; left: to put 0.4 into the drone's settings (the owner's word) and one set with the second torso classifier.
- 2026-12-20 ([[projects/drone/findings/finding-283-the-first-real-follow-with-the|finding 283]]): on the real drone with the angle and box fix the distance is now read right (0.99 of the video's) and it still holds about 4.2 m behind a walking wearer, 2.5 asked: the trailing is the follow's own. Handed to the simulation session.
- 2026-12-20, about 16:30: **taken on by the simulation session** (guard name b095cdda, "Drone takeoff/hover Gazebo simulation"), on a branch of its own; the evidence of the real flights 40 to 42 was handed to it (findings 276, 280, 283). The release of any fix to the drone stays with the session that holds the drone, and needs the owner's yes.
- 2026-12-20, 16:00 (handed over to the session of F9): **why it trails at about 4 m with the lens at its real place.** Flight 42's own record, the follow's limits worked out row by row: while more than 1 m too far, the follow's limits allowed 2.05 m/s in the middle and 0.94 was ordered. **With the feet cut by the picture's edge the order was 0 m/s in the middle** (68% of those rows under 0.3; 53 rows, 4.9 m off), with them in view 1.02. That is `approach_needs_feet`: no speed towards them while the feet are out of view. With the lens nearly level the feet leave the picture nearer than about 3 m, so the drone could not come nearer than that. The first approach (0.8 m/s until within 3.0 m) held the first 9 s.
- 2026-12-20, 16:20: fast simulator, the lens at its real place (`FAST_MOUNT` 1.0, branch `follow-fixes`), GPS, the shirt refused as on the real clips, 672 flights an arm, new seeds 101-112: as on the drone 37% good, distance 3.2 m in the middle; `approach_needs_feet` off 44% (touches in turning walks 3.8 to 4.9%); **the feet rule eased by the shoulders** (`approach_feet_or_shoulders`: towards them on a shoulders' distance less than 0.35 s old) 46%, 3.0 m. **The lens tilted back to 22 degrees on the frame, the program as it is: 74%, 2.7 m, touches 1.6 to 0.3%.** The fast simulator's errors were all recorded at the planned angle, so the real lens is the less sure of the two; the difference is too large to be that alone.
- 2026-12-20, 17:07: Gazebo, real lens, unseen walks, the three fixes together: 14 of 24 against 12, no touch, no engage after landing ([[projects/drone/findings/finding-285-three-follow-fixes-with-the-real|finding 285]]). Release with the owner's yes, through the session of the drone's state.
- 2026-12-21: the fourth real follow ([[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]]): six searches, held 46%; the losses come from the wearer slipping under the picture at 2.5 to 3 m with the lens level.
- 2026-12-21: the asked distance is now 4.0 m on the drone ([[projects/drone/findings/finding-288-in-gazebo-with-the-real-camera|finding 288]]); trailing is to be judged against that.
- 2026-12-21: at 4 m on the drone the true distance was 5.3 and 6.5 m in the middle (believed 5.1 and 5.7); the forward command at its 2.5 m/s cap in the top tenth while the wearer walked at up to 2.0-2.3 m/s ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]).
- 2026-12-21, 19:00 (flights 44 and 45, 4 m asked, the drone's speeds kept as the owner asked): **while more than 1 m too far the follow law asked for the 2.5 m/s cap in about two thirds of the time and 1.5 to 1.7 m/s went out.** The fast simulator, the lens at its real place, losses under the picture fitted to flight 43, the wearer 1.5 times as fast, reproduces it to the tenth (law 2.5, out 1.7). A new log column, `fwd_steps`, gives the order after each step: the cut is made by the controller's ramp and filter (43% of those rows: up 2 m/s2, down 4, the filter only on the way up, so brief dips of the law pass at once and the recoveries slowly; on the same demands open loop 1.90 m/s against 2.50) and by the first approach (29%: 0.8 m/s plus the wearer's own speed until within 0.5 m of the distance asked, which a walking wearer never allows). **Two fixes that keep the speeds, tried and not adopted** (1,344 flights each, seeds 1-12 and 101-112): `follow_far_hold_s` 0.3 and 0.5 (far behind, the highest of the law's last fraction of a second goes to the ramp) and `first_approach_near_m` 1.5 leave the distance held at 4.1 to 4.2 m in the middle and the good shares within their noise; no more touches. **What remains:** the wearer walked away at up to 2.4 m/s (top tenth) in flights 44 and 45, about the drone's cap, and the program believed 5.1 and 5.7 m where the simulator holds 4.1 to 4.3. A gap opened at nearly the top speed is not closed within it. **Proposal, for the owner's yes only:** a higher cap for the follow when more than 2 m too far, or a symmetric ramp there; neither is flown.
- 2026-12-21: the simulated walks top out at 1.4 m/s against about 2 m/s in the real follows ([[projects/drone/findings/finding-290-what-the-six-real-follows-measure|finding 290]], S41).
- 2026-12-21, 19:25 (the owner's go to test flight 1's real setup, through the hardware session; the fast simulator calibrated for flight 43, the drone's settings, speeds unchanged, 1,104 flights a setup with walkers at 1.5 times the pace among them): **3.2 m at 1.8 m** kept 3.62 m in the middle (90%: 7.75), touched 15.9% of flights against 9.1%, under 0.5 m over the head 24.5% against 19.1%, good 39.5% against 47.4%, lean 9.6 against 10.3 degrees (90%), speeding up and braking alike; **4.0 m at 2.0 m** (as the drone is) kept 4.30 m. All touches fall in the walks that turn back past the drone (fast_walk and rel_walk: 30-31% at 3.2 m, 17-18% at 4.0 m); the straight and rehearsal walks touched none in either. Flight 1 itself (lens told 11.62 down, 2.5 m) kept 3.22 m and 1.40 m up where the drone truly kept 4.44 m and 1.85 m: not reproduced, so S45, and this comparison carries that gap. Gazebo arms by the hardware session.
- 2026-12-21: in Gazebo at 1.5 times the pace (1.2-2.1 m/s) the drone kept 3.97 m against 4.0 asked: the real trailing is not the pace alone ([[projects/drone/findings/finding-291-in-gazebo-flight-1s-geometry-at|finding 291]]).
