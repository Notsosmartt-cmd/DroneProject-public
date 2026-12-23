---
title: >-
  Finding 286: After the angle fix the drone comes near enough to lose the wearer under the picture, climbs and searches
category: projects
tags: [drone, finding, audit]
node: finding
id: 286
number: 286
status: recorded
sources:
  - "conversation"
created: 2026-12-21T09:06:40Z
updated: 2026-12-21T09:06:40Z
summary: >-
  After the angle fix the drone comes near enough to lose the wearer under the picture, climbs and searches
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-21
---

# Finding 286: After the angle fix the drone comes near enough to lose the wearer under the picture, climbs and searches

## What was found

The owner, 2026-12-21: since the angle and box fix the drone "would randomly increase in altitude and start its searching sequence as if it had lost me"; before them it followed. Flight 43 (2026-12-20, 19:09, `log_43`), the second with the fix, and the four real follows on record compared from the Pi's own records and the videos.

| Flight | Follow s | Wearer held | Climbs (a minute) | Losses (a minute) | Searches | Longest lost | Nobody detected | Wearer cut by the bottom edge |
|---|---|---|---|---|---|---|---|---|
| 40, before ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]) | 94 | 97% | 1 (0.6) | 5 (3.2) | 2 | 1.0 s | 1% | 0% |
| 41, before ([[projects/drone/findings/finding-280-the-second-real-follow-a-feeder|finding 280]]) | 33 | 81% | 2 (3.6) | 3 (5.4) | 1 | 0.2 s | 20% (the pole) | 0% |
| 42, fixed ([[projects/drone/findings/finding-283-the-first-real-follow-with-the|finding 283]]) | 19 | 93% | 1 (3.2) | 4 (12.6) | 1 | 0.9 s | 6% | 28% |
| **43, fixed** | 81 | **46%** | 4 (3.0) | 11 (8.1) | **6** | **28.4 s** | **47%** | 31% |

**What happened.** Nobody was in the picture in 47% of flight 43, the wearer slipping out at its bottom edge. Ten of the fourteen losses and climbs came with the feet out of the picture; at each the wearer's box slides down and off the picture and the detector loses them. Then the climb out of the way fires (out of view from near by and closing), the drone goes to about 3.5 m, from there the wearer near by is below the picture, and it searches: once for 28 s and 760 degrees. It held 3.5 m up for most of the flight (the program's height, middle 3.48).

**By distance** (the program's distance after the fix is right, 0.99 of the video's; before it about 0.8, given as true here):

| Distance | Before: nobody detected | After: nobody detected | After: height held |
|---|---|---|---|
| under 2.5 m | 7% | **80%** | 3.5 m |
| 2.5 to 3.0 m | 5% | **58%** | 3.5 m |
| 3.0 to 3.5 m | 28% (the pole) | 11% | 2.2 m |
| 3.5 to 4.0 m | 4% | 4% | 2.2 m |
| over 4 m | 0 to 1% | 1 to 3% | 2.2 to 2.4 m |

**Why the fix led to it.** The lens looks about level ([[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]]). With the old, wrong angle the program thought the wearer nearer than they were and the drone higher than it was: it hung back at about 4.4 m and 1.6 to 1.8 m up, where the whole body fitted in the picture, but with the propellers at head height. Put right, it holds 2.0 to 2.5 m up and comes to the 2.5 m asked, and there the picture's lowest point is 0.4 to 0.7 m above the ground: the feet are out from 3.2 m (at 2.0 m up) and the legs soon after. The box shift ([[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]) let the program see that the feet were out (28 to 31% of the time; before, the shins passed for the feet), which brought in the weaker distances (carried on, from the width) and the climb rule for a wearer lost near by. Both fixes are right about the measurement; the follow they feed was tuned for the camera at 22 degrees down.

**Why it could not be launched again.** The take-off model arms through a switch on channel 7 (`RC_MAP_ARM_SW` 7) that the radio drives after the SE press, and arming with the sticks is off (`MAN_ARM_GESTURE` 0): the sticks never arm this drone. The owner took over with the sticks at 101.3 s of the log (Position), landed by hand, and the Pixhawk disarmed itself at 108.7 s; no later log exists, so it never armed again. The radio's latch keeps the arm switch on until SB goes down, and PX4 arms only on the switch going from off to on, so a new SE press does nothing until SB has been down and up again (field card: SC normal, SA off, SB down then up, throttle down). Not checked on the radio itself, which was not connected.

**The attempts, from the Pi's records** (the battery was taken out and put back twice: the Pi started anew at 01:31:33 and 01:32:33 by its clock):
- First attempt: the Pixhawk was in **Land** (`connected to PX4 ... mode Land`): SC was on LAND, and the radio counts SE only with SC off LAND.
- Second attempt: **Hold**, SC back; still nothing armed, and no log was written.
- The radio's take-off logic (slot 1, TAKEOFF1): L4 = throttle under 20% and SB in automatic and SE let go once since power-on and SC not on LAND; L5 = the SE press while L4; **L6 = sticky, set by L5 and let go only when SB leaves automatic**; the arm channel follows L6. So after a flight L6 stays set until SB is moved, a further SE press changes nothing, and with the arm switch already on when the Pixhawk started PX4 waits to see it go off first.
- **To launch again:** SC normal, SA off, **SB down (or middle) and back up**, throttle at the bottom, then SE. To fly by hand: the sticks never arm on this setup (`MAN_ARM_GESTURE` 0, arming on the switch only).

## Save states to go back to

Labelled 1 to 4 in `data/save-states/README.md` (2026-12-21): **1 `first-follows-2026-12-20`**, the state of flights 40 and 41 (followed steadily, far and at head height); **4 `system-log-2026-12-20`**, the set of flight 43. Each has a README and a rollback on the Pi.

## Ways out, by the real data

1. **Back to the state before the fix** (`before-angle-fix-2026-12-20`): follows as flights 40 and 41 did, steadily, but at about 4.4 m and with the propellers at head height 43 to 88% of the time.
2. **Keep the fixes and follow farther, about 3.5 to 4 m at 2.0 m up**: by the table the wearer is lost as seldom as before (4% and less), the propellers above the head. It moves the owner's follow goal (2.5 m), so it is the owner's choice; to be flown in the fast simulator and Gazebo with the lens at its real place first.
3. **Tilt the camera down again** (hardware): 74% good against 37 to 44% in the fast simulator ([[projects/drone/findings/finding-285-three-follow-fixes-with-the-real|finding 285]]). The owner has said it cannot be moved.
4. Whichever: the three follow fixes of [[projects/drone/findings/finding-285-three-follow-fixes-with-the-real|finding 285]] ([[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]], [[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]], [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]) and the climb rule that loses the wearer near by under a level lens.

## Record

`data/flight-review-2026-12-20/`: `compare_follows.py`, `climbs_43.py`, `view_by_distance.py`, `metrics_flight43.json`, `timeline_flight43.md`. Private: `sim/flights/real/field_2026-12-21_fix2/` (the Pi's records of the flight and of two starts after it with no flight, the video, `log_43.ulg`), videos `2026-12-20_19-09-20_fourth-follow-new-overlay-climbs-and-searches`; second copy made. Pi time = log time + 94.13 s = video time + 100.62 s. The Pi's records end in zero bytes where its power was cut after the landing.

## Leads to

[[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]], [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]], [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]], [[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]], [[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]]. Nothing was changed on the drone.
- 2026-12-21, about 05:00: the farther follow tested and loaded: 4.0 m ([[projects/drone/findings/finding-288-in-gazebo-with-the-real-camera|finding 288]]).
