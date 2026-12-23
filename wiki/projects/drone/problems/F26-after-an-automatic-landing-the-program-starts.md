---
title: >-
  F26: After an automatic landing the program starts to follow again on the ground
category: projects
tags: [drone, problem, follow]
node: problem
id: F26
area: follow
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-20T17:42:45Z
updated: 2026-12-20T17:42:45Z
summary: >-
  After an automatic landing the program starts to follow again on the ground
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# F26: After an automatic landing the program starts to follow again on the ground

## Problem and evidence

After the landing of 2026-12-20 ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]) the Pixhawk switched the motors off and reported the mode it had before the landing, "Offboard", though the owner's Follow switch was off. The program takes "Offboard" alone for the pilot's order (`Px4Link::offboard_active`), so it engaged on the ground, sent speeds (up to 2 m/s back) for 12 s and started to look for the wearer, until it gave up. With the motors off nothing moved. They would have to be armed for it to matter, and the press that arms takes off in another mode.

## Fix

Engage only when the Pixhawk also says armed and in the air (`armed()`, `in_air()` are there).

## Test and pass mark

In the simulator: after a landing with the switch the program stays idle until the next take-off, in 3 of 3; the one-press flight still engages, 12 of 12.

## History

- 2026-12-20: found in the first real follow.
- 2026-12-20, 15:44 ([[projects/drone/findings/finding-283-the-first-real-follow-with-the|finding 283]]): happened again after the third follow's landing; motors off. Handed to the simulation session.
- 2026-12-20, about 16:30: **taken on by the simulation session** (guard name b095cdda, "Drone takeoff/hover Gazebo simulation"), on a branch of its own; the evidence of the real flights 40 to 42 was handed to it (findings 276, 280, 283). The release of any fix to the drone stays with the session that holds the drone, and needs the owner's yes.
- 2026-12-20 (handed over to the session of F9): it happens in every simulated flight too (40 of 40 looked at: "Disarmed by landing", then "tracking engaged (2)"). `engage_in_air_only` (branch `follow-fixes`, off by default): Offboard counts only while PX4 says the drone is in the air. Being flown (`f26_air`).
- 2026-12-20, 16:31: **`engage_in_air_only` works in Gazebo** (`f26_air`, build `shirt_node_fol1`, the drone's settings since 15:20 with the lens at its real place): 4 of 4 flights engaged once in the air and **never after "Disarmed by landing"**; without it 40 of 40 engaged again. The follow itself as before (2 of 4 within the marks, the trailing of F23; all followed to the end). Ready for release with the owner's yes, together with or apart from F23 and F24.
- 2026-12-20, 17:07: Gazebo, real lens, unseen walks, the three fixes together: 14 of 24 against 12, no touch, no engage after landing ([[projects/drone/findings/finding-285-three-follow-fixes-with-the-real|finding 285]]). Release with the owner's yes, through the session of the drone's state.
- 2026-12-21: the fourth real follow ([[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]]): six searches, held 46%; the losses come from the wearer slipping under the picture at 2.5 to 3 m with the lens level.
- 2026-12-21: seen again on the drone after both landings of flights 44 and 45 (the fix is not loaded) ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]).
