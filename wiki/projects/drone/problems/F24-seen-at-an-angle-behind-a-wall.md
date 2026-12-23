---
title: >-
  F24: Seen at an angle behind a wall the shoulders read too far and the drone comes onto the wearer
category: projects
tags: [drone, problem, follow]
node: problem
id: F24
area: follow
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-19T21:32:46Z
updated: 2026-12-19T21:32:46Z
summary: >-
  With the legs hidden the distance comes from how wide the shoulders are. Seen from an angle they are narrower and read too far: 3.2 m for 2.4, in the fast simulator down to 0.04 m from the wearer. All wall tests so far had the drone straight behind.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# F24: Seen at an angle behind a wall the shoulders read too far and the drone comes onto the wearer

## Problem and evidence

Found on 2026-12-19 while the drone was made to follow a little to one side ([[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]]). Fast simulator, `low18` and `low22`, 96 flights: nearer than 1 m in 19, with the released settings in none. Traced (`low18` flight 6): the wearer stops behind a wall, the drone looks at them 25 to 55 degrees off their back. Their shoulders are then that much narrower in the picture: judged 3.2 m, true 2.4; judged 2.7, true 1.7. The nearer it comes, the larger the angle and the error.

The side step brings the angle about, but nothing says that it needs one: every wall set has the wearer walk straight at the wall with the drone behind them. Somebody who turns behind a wall, or walks up to it at a slant, shows the same view.

**The settings on the drone have it too** (`low36`, 18 walls reached at a slant, 360 fast flights): turned by 30 and 50 degrees before the wall 100% good, never nearer than 1.49 m; by 70 degrees 82% good, nearer than 1 m in 10 of 120, 0.20 m the nearest.

## Fix

Their way is known while they walk (`walk_on.hpp`), so the angle is too: the shoulders' width divided by its cosine, the last angle kept once they stand. Over some 45 degrees the shoulders are not to be believed at all; then the last place they were trusted at.

## Test and pass mark

- First the released settings on walls reached at a slant and with a turn behind the wall, in the fast simulator and then 8 in Gazebo.
- Mark: never nearer than 1 m, 8 of 8.

## History

- 2026-12-19: found; no change made. The first real flights are in open ground without walls.
- 2026-12-19, 16:38: **the fix above tried the plain way fails** (the shoulders' width times the cosine of the angle between their way and our view, their way from `walk_on.hpp`; code thrown away). 320 walks: 9% good instead of 58, the straight line 49% instead of 100, walls 93 instead of 99. Their way is worked out from the distance and the distance is changed by their way: a wrong way in a turn halves the distance, and the jump makes a new wrong way. Another try needs the angle from something that does not hang on the distance: the shoulders against the hips in the same picture, or the bearing alone; or takes the correction only once they stand.
- 2026-12-20: this is also what breaks the follow without GPS at crouches and walls: the drone drifts round the wearer and sees them from the side ([[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]]). And on a real flight a wearer half hidden by a pole was read at 4.5 to 7.8 m while the body's height said 3.4 ([[projects/drone/findings/finding-280-the-second-real-follow-a-feeder|finding 280]]): the same family, by the box's width. A fix is to be tried on that record too.
- 2026-12-20, 14:00: **the torso's length, shoulders to hips, gives the distance from every side.** Looks recorded in Gazebo without GPS (about 13,000): shoulders' width +43% at 40 to 55 degrees and +347% nearly side-on, torso +2 and +3% (90% within 11 and 46%); crouched, both +5%. Both real follows, joints measured on the PC at full size, the length taken from the first: +116 and +136% against -3 and -4%. On branch `ground-speed`, off by default (`shoulder_torso`). In place of the shoulders everywhere it makes turning walks worse, with GPS too; from the side only it helps standing wearers and harms walking ones, whose feet tell the distance better. Being tried: from the side and only while the feet cannot be trusted.
- 2026-12-20, from the real flights: the distance from the width reads about a third short in the same pictures (0.68, [[projects/drone/findings/finding-283-the-first-real-follow-with-the|finding 283]]); in flight 41 it set off the climb beside the feeder pole ([[projects/drone/findings/finding-280-the-second-real-follow-a-feeder|finding 280]]), in flight 42 a climb at 34 s.
- 2026-12-20, about 16:30: **taken on by the simulation session** (guard name b095cdda, "Drone takeoff/hover Gazebo simulation"), on a branch of its own; the evidence of the real flights 40 to 42 was handed to it (findings 276, 280, 283). The release of any fix to the drone stays with the session that holds the drone, and needs the owner's yes.
- 2026-12-20, 16:25 (the false climbs, handed over to the session of F9): in both real false climbs the width disagreed with the feet's row and the body's height, which agreed with each other: flight 41 at the pole, width 6.7 to 7.8 m against 3.4 and 3.4; flight 42, width 4.2 against 7.0 and 7.5. `escape_agreeing_gap` 0.3 (branch `follow-fixes`, off by default) gives the climb the feet's distance then; the follow keeps the width's nearer reading. **The drone's own climb class replayed on all three real flights' logged distances:** the false climb at the pole is gone, the two real ones (flight 40 at 104 s, flight 41 at 115 s) stay; flight 42's is not reproduced by the replay, but the width readings that made it (6.0 to 4.2 m in half a second) are the ones replaced. Fast simulator, 2,016 flights: no more touches and no fewer good. Gazebo: `fix2_now` against `fix2_eased`.
- 2026-12-20, 17:07: Gazebo, real lens, unseen walks, the three fixes together: 14 of 24 against 12, no touch, no engage after landing ([[projects/drone/findings/finding-285-three-follow-fixes-with-the-real|finding 285]]). Release with the owner's yes, through the session of the drone's state.
- 2026-12-21: the fourth real follow ([[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]]): six searches, held 46%; the losses come from the wearer slipping under the picture at 2.5 to 3 m with the lens level.
