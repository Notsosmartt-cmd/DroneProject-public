---
title: >-
  F18: In the hover the camera looks 12 degrees down, not the 22 measured on the bench
category: projects
tags: [drone, problem, follow]
node: problem
id: F18
area: follow
status: in-progress
track: software
found_in: S28
sources:
  - "conversation"
created: 2026-12-16T06:52:24Z
updated: 2026-12-17T18:40:00Z
summary: >-
  In the hover the camera looks 12 degrees down, not the 22 measured on the bench
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# F18: In the hover the camera looks 12 degrees down, not the 22 measured on the bench

## Problem and evidence

The camera was measured 22 degrees down with the drone standing level ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]). The drone does not hover level: the rotors lean 10.4 degrees forward, so it hovers 10.4 degrees nose-up ([[projects/drone/findings/finding-206-the-simulated-drone-fitted-to-eight|finding 206]]), and the camera then looks about 11.6 degrees down.

- With the Pixhawk's level as it is now, its pitch reading holds the 10.4 degrees and `camera_pitch_deg = -22` in `node/config/bench.conf` stays right: the node adds the two.
- With the level trimmed to the hover attitude (one of the three settings of [[projects/drone/findings/finding-210-three-settings-stop-the-slide-and|finding 210]]) the reading is 0 in the hover, and the node has to be given **-11.6**. Left at -22 it would read every distance and height wrong.
- At 2.5 m and 2 m up the feet are 39 degrees below the horizon; the tall picture then reaches 45 degrees down, so they are still in it, with 6 degrees to spare.

## Fix

`camera_pitch_deg` goes with the level trim: one setting decides both. In the take-off package ([[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]]) the two are written together and checked against each other.

## Test and pass mark

The hand-over flights of S28 with the trimmed drone and -11.6: true distance and height within their marks. On the bench, after the trim is set: the Pixhawk's pitch reads about -10 degrees with the drone standing level.

## History

- Found 2026-12-16 while the hand-over from the take-off to the Pi was built.
- 2026-12-16, 05:16: the sign settled in the simulator on the drone as built (`tools/one_button/cases/sign1.json`). `SENS_BOARD_Y_OFF` **+10.38**: PX4 reads -10.6 degrees standing level and -0.1 in the hover, and the take-off stayed within 0.41 m. With **-10.38** it read +10.2, hovered at a reading of 20.6 and slid 8.8 m. On the real board the value is 9.874 (its own -0.506 added). The flight card's check, pitch about -10 on a level table, tells the two apart.
- 2026-12-16, 17:10: **why the walking wearer is lost, and what the camera's angle has to do with it.** In walk5's `walk_05` the wearer stopped 2.0 to 2.1 m away; the Pi read 1.47 m, climbed, and lost them. From the moment the feet leave the picture the distance comes from the head's row, and the lens is only half a metre over the head: 47% of the distances read that way are short by over 0.4 m, against 10% of those read from the feet (33,240 and 4,473 pictures of walk4, walk5, hand6, pi5). Learning the head's row while the feet are still in view helps a little (half within 0.33 m in place of 0.48).
- The follow was designed and tuned with a lens looking 22 degrees down. In the hover it looks 11.6 down, and the feet leave the picture at 2.0 m. With 32 degrees on the frame it would look 21.6 down and keep the feet to 1.5 m, the horizon still in view. Tried in the simulator: `walk6`, `pi6` (`camera_tilt` 32). The first flight: feet out of the picture 0% of the time against 18%, in range 97% against 83%.
- If it holds, it is a change for the owner's hands: the camera 10 degrees further down on the frame, measured again, and `camera_pitch_deg` with it.
- 2026-12-16, 18:03: **32 degrees on the frame, all flights: 7 of 12 walking (5 with 22), 5 of 6 on the real Pi (3).** Same build and settings as `walk5`/`pi5`. Losses 20 against 31; found again within 6.0 s in 90% against 10.5; over 8 s 1 against 5. Every flight followed to the end, no touch, never the other person. The standing hand-overs are as good as before (3 of 3). One set a side, so the size of the gain is rough; its direction agrees in every count.
- 18:20: the trial had written -32 into `node/config/bench.conf` (run_sim.sh brings the files in step with the profile and the trial's tilt was in the environment). Put back to -22; the Pi's copy was never changed. `tools/flight_profile.py --sync` now leaves the drone's file alone while `ASBUILT_TILT` is set.
- 2026-12-16, 19:40: **the owner: the camera stays as it is mounted.** The fix is in the program: [[projects/drone/findings/finding-222-the-camera-looks-too-high-for|finding 222]] (`range_carry`). The trial at 32 degrees is closed.
- 2026-12-16, 20:37: `walk8` with it: 5 of 12, as before. The distance at a climb is off by 0.11 m in place of 0.36; what is left is [[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]]. Adopted or not after `cross_first12` and `norm_first12`.
- 2026-12-17, 06:55: with a wearer coming at the drone and the feet out of the picture, the carried distance read 0.5 to 0.7 m long (walk16 flight 4, walk17 flight 6), because out of sight they are taken to stop. Build first22: `range_carry_keep_coming` (off by default) keeps the part of their walk towards the drone. Tested in walk19 and both courses ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
- 2026-12-17, 07:50: `range_carry_keep_coming` **rejected**: walk19 9 of 12 against 11, 30 losses against 12, one pass 0.08 m over the head. Off by default and in no config. The late climb when the wearer comes with the feet out of the picture is still open ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
- 2026-12-17, 09:37: the climb's trigger widened everywhere (walk20, walk21) is rejected: 7 of 12 each. Build first23's `escape_carried_near_m` widens it only for the carried distance; walk22 and walk23 test it ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
- 2026-12-17, 10:58: `escape_carried_near_m` rejected (walk22, walk23: 9 of 12 each). The chase speed limit is tried next (walk24, walk25; [[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
- 2026-12-17, 13:40: no late-climb fix found: a wider climb trigger (walk20 to walk23) and a chase limit (walk24, walk25) were all no better than walk17 ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
