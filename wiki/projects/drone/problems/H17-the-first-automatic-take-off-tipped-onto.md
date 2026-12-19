---
title: >-
  H17: The first automatic take-off tipped onto its front left corner and spun on the ground
category: projects
tags: [drone, problem, bench]
node: problem
id: H17
area: bench
status: done
track: hardware
sources:
  - "conversation"
created: 2026-12-19T21:29:53Z
updated: 2026-12-19T23:12:05Z
summary: >-
  The first automatic take-off tipped onto its front left corner and spun on the ground
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# H17: The first automatic take-off tipped onto its front left corner and spun on the ground

## Problem and evidence

2026-12-19, outdoors, the second outing of the day. The first press armed and spun the motors; the drone leaned, spun round and never climbed. After a new battery connection the next press did nothing. Two separate causes.

**The first press** (flight log of 16:21:26, PC time; seconds in the log; video 002):

| Second | What happened |
|---|---|
| 0 | Armed in Takeoff, 53 s after power on. GPS good: speed accuracy 0.20 to 0.36 m/s, horizontal 0.6 m, 22 to 23 satellites |
| 1.0 to 2.4 | Motors run up, the front pair first (0.46 and 0.52 of full against 0.25 and 0.18 behind). The drone stands still |
| 2.5 to 3.3 | Leans left, 11 degrees, though front left has the highest order |
| 3.0 to 4.3 | Spins to its left, up to 330 degrees a second, against the order. Front left is ordered from 0.65 to full power, rear right to nothing |
| 4.3 to 5.3 | Tips nose down, then nose up (-14 to +19 degrees), and stops about 300 degrees round |
| 5.5 to 7.6 | Stuck and leaning: rear left and front left ordered at 0.9 to full, no climb |
| 7.65 | Kill by the owner; the motors stop. Disarmed at 12.67 |

- **The place:** the first picture of the video shows the edge of a small stone slab directly under the nose and grass round it: the drone stood on the slab. In later pictures it is beside the slab, down in the grass. Branches hang overhead.
- **What it is not:** GPS, the battery (11.3 V at the lowest), the radio, the Pi and the follow (Follow was off), a false mode. The Pixhawk ordered the right corrections; the front left corner did not rise.
- **Settled by the third outing, below: not the stone or the grass.** As first written, not told apart by the log: (1) the front left propeller or its neighbour caught by grass or stone, or the drone slipping off the stone; (2) a propeller of the wrong hand, or a loose one, at the front left or rear left. The propellers had been off for the bench tests that day and were fitted again before the flight; nobody has checked their places since. There is no measurement of each motor's speed, and the battery current is too rough to show which motor failed to pull.
- Like the first hops of 2026-12-11 and 12 on carpet in the later spin, not in the first lean (those lifted the nose first): turning against the order, rear left at full and rear right at nothing ([[projects/drone/findings/finding-126-first-flight-motor-commands-and-yaw|finding 126]], [[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|finding 160]], [[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]]). Later flights of those days lifted.
- The front pair runs up first because the Pixhawk reads -9 degrees on level ground (the level setting for the tilted motors) and wants the nose up before it climbs. That is as in the simulator, which has a flat hard floor.

**The second start** (Pixhawk on since about 16:23, read at the desk without a restart):
- The kill switch was on from the first moment the Pixhawk heard the radio, about 57 s after power on, and no switch changed after that (`switch_changes` 1).
- No Takeoff request ever came from the radio. Read at the desk, the throttle stood at 1026, its bottom is 982: above the radio's limit of -95%, so the radio does not count the press (S29's rule L1).
- Either one alone stops the take-off. GPS was accepted.

**The third outing, the same day, 16:52, on a flat hard patio:** the same again (log 36, video 003). Level at first, front pair at 0.51 and 0.53 of full; from 1.4 s it leaned left, 12 degrees at 2 s and 22 at 2.5 s, the nose did not rise; front left ordered to full, rear right to zero; it turned left more than two turns on the ground; killed after 14.5 s. GPS limits, radio and stick setting were not in play: it armed at the first press.

**What it shows** (`data/flight-review-2026-12-19/`: `lift.py`, `compare.py`, `who.py`):

| | First movement after the motors' start |
|---|---|
| Most hand flights of 13 and 14 December | nose up 4 to 5 degrees, roll 0 to 4 |
| The simulated take-off of 2026-12-19, 12:08, same settings | nose up, roll 0, climbs at 3 s |
| Today, both times | **leans left, nose stays down** |

- Today's orders put through what each motor did in the air on 14 December give a push to the **right**, +20 to +49 rad/s2, if all four lift. It leaned **left** both times. Without lift at the front left the sum is -8 to -15; with the front left pushing down, -26 to -33; with both left ones pushing down, -32 to -42.
- So **the front left propeller makes no lift, or pushes down.** It does turn: the drone spins to the left, as the reaction of a motor turning clockwise.
- The rear right motor was slow because the Pixhawk ordered it to zero against the lean; nothing points to a fault there.
- What changed since the flights that lifted: the propellers came off for the bench tests and were fitted again on 2026-12-19. First taken for two swapped left propellers; **that was wrong.** The owner checked them, and the photo from above (`build-photos/2026-12-19_170500_propellers-from-above.jpg`, with the purple counterclockwise one beside them) shows the right kind at all four corners. The reasoning as written then: The front right lifted, so the swap is not across the front; later, with rear left at 0.97 and front left at 0.9, the left side still did not rise. Also possible: the front left one upside down, loose, or that motor or its ESC not pulling.
- The simulator did not show it because all its propellers are right.

**Do the orders reach the right motors?** (`perm.py`: both flights, 128 moments on the ground, all 24 ways to connect four orders to four motors, with and without one dead motor; propellers taken as right.)

| Connection | Explains the lean to the left | Explains the turn to the left |
|---|---|---|
| As set | 0% | 78% |
| As set, front left motor dead | 39% | 0% |
| Rear right gets front left's order, front left gets rear right's, rear left dead | 100% | 100% |
| All four one place on: rear right gets front left's, front left gets front right's, front right gets rear left's, rear left gets rear right's | 100% | 91% |

In every good fit **the rear right motor gets the front left's order**. The Pixhawk's output settings are the same as on 14 December, so a mix-up would be in the plugs (A to D on AUX 1 to 4). Not proven: the model is rough, and whether the plugs were moved when the power leads were fitted on 2026-12-17 is not recorded.

**The same in the simulator** (2026-12-19, 17:04 to 17:10, eight take-offs with the Pixhawk's settings of that day, hard floor; `data/flight-review-2026-12-19/corners1.json`, `signature.py`). Lean from the start, minus is left:

| Flight | Roll, nose at 2.0 s | Afterwards |
|---|---|---|
| Real, 16:21 | -10, -1 | spins left, no climb |
| Real, 16:52 | -12, -1 | stays at -22, spins left, no climb |
| As set, twice | 0, +4 and 0, +5 | climbs, 1.0 m up at 6 s |
| Front left motor dead | 0, 0 | stays down, turns left slowly, **no lean** |
| **Front left and rear right changed over** | **-43, -1** | **spins left**, then rolls over |
| The same, rear left dead | 0, 0 | stays down, turns left |
| All one place on | 0, 0 | rolls right at 2.5 s |
| All reversed | +129 | rolls over |
| Front left and front right changed over | 0, +4 | rolls over later |

- Only the front left and rear right changed over gives the first movement of both real take-offs: left, nose still, turning left. The real drone stopped at 22 degrees where the simulated one rolled over; that difference is not explained.
- With a dead front left motor the simulated drone does not lean at all.
- **The software up to the plugs is right:** every output carried exactly its order on 14 December and today (`outs.py`, median difference 0 us), the output functions are the same, and the settings changed since then climb in the simulator.

**Not the Pixhawk's mounting** (the owner's question, 2026-12-19). Its arrow points to the tail and `SENS_BOARD_ROT` is 4 (Yaw 180) today as in the flights of 14 December ([[projects/drone/findings/finding-161-the-backward-pixhawk-used-yaw-180|finding 161]]). The camera sits on the frame, not on the Pixhawk: in the video of 16:52 the horizon falls about 20 degrees to the right, a lean to the left, and the log says 21 to the left. A wrong half turn would show the lean on the other side, and would change over both pairs of motors, which in the simulator (all reversed) pressed the nose down and rolled right.

**A check that settles nothing** (`push.py`): which way the drone turned each time one order rose. On the simulated flights as set it gives the right signs but hardly beyond its own scatter, and the changed-over one rolled over too soon to use. On the real flights front left comes out at +21 +-10 to the right, which speaks slightly **against** the change-over. So the change-over stays the best fit, not a proof.

**A check without motors or battery:** the plugs' letters. On 2026-12-07 A was on AUX 1 (rear right), B on AUX 2 (front right), C on AUX 3 (rear left), D on AUX 4 (front left) ([[projects/drone/drone-electronics-map|electronics map]]). If A and D have changed places, the fault is found.

**The change-over of two motors is ruled out** (2026-12-19, about 17:30). The owner: the plugs have not been moved since they were put in, and the same plugs and output settings flew on 14 December. The settings file for it is deleted. What stands against the sections above: the simulated drone stands on a square 20 cm wide, the real one on its narrow body (about 4 cm, from the photo from above), so the simulator cannot show this kind of tipping and its "no lean" with a dead front left motor proves nothing.

**What the evidence says now: the front left corner makes little or no lift when it is asked for much.**
- `tip.py` puts today's real orders through a model that tips about the edge of a narrow body, every motor weakened in turn. With all four lifting it misses the logged lean by 17 and 35 degrees; with the front left giving nothing or pushing down by 4 to 11; no other single motor comes near. A rough model: its stance, inertia and centre of mass are estimates.
- `current.py`: with the front left at full order the battery gave 6 to 7 A; hovering on 14 December took about 12.7 A with four motors at 0.59. Leaving the front left out fits the current best in both flights. The fit is loose (3 A).
- It does turn: the drone spins left, as from a motor turning clockwise.

**What happened to it: flight 34, the last one before today, ended in a crash.** At 31.0 s, 2 m up, the current jumped to 30 A, the drone was knocked round, rolled left all the way over at up to 1,290 degrees a second, and hit with 10.5 g and 8.6 g; it ended upside down. The check for crash damage was taken off the list on 2026-12-18 ([[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]]). That the crash did it is an inference.

**Not the camera or the Pi** (the owner's question): both take-offs were in PX4's Takeoff mode from arming to kill, Follow was off, and the Pi's program was idle. At 16:21 it sent 220 standby messages, every one with no speed and no turn; PX4 uses such a message only in Offboard (`src/modules/mavlink/mavlink_receiver.cpp`, "only publish setpoint once in OFFBOARD"). The heading PX4 wanted stayed the same throughout. The camera's small turn to the left only matters in the follow. The Pixhawk itself asked for a turn to the right, against the spin.

**One propeller did slip** ([[projects/drone/problems/H18-the-rear-left-propeller-slipped-on-its|H18]]): the owner found the rear left one turning without its motor, and the logs show that motor at full order without effect since the first flight. With the front left weak as well, or both left ones, it would give today's lean and spin; which of the two did more is not settled.

## Fix

0. **No setting mends a corner that does not pull.** Battery out, by hand: hold the front left motor's bell and try to turn its propeller (it must not slip), turn the motor by a finger beside the other three (rough, gritty, a bent shaft, a loose bell, a wire off), and the raised writing up. Then the motor, its ESC or the propeller is changed. `tools/pi_bench/motor_corner_test.py` turns each motor alone, if wanted.
1. Propellers: each checked against `docs/propeller-directions.png`, tight, no nick or crack after this contact; no grass round a motor shaft; every motor turns freely.
2. Take off from a flat, hard, level surface larger than the drone with its propellers, nothing within reach of a blade, no branches overhead.
3. The radio counts a press with the throttle up to a fifth of its travel (`Thr,-60`, was `Thr,-95`), the owner's order: `data/bench-2026-12-19/takeoff_model_one_loose.yml`, 31 of 31 cases on the radio's firmware code. At half throttle a press is still refused. The same file drops two checks at the radio's power-on that keep it silent until a key is pressed: SB not at the antenna end (it flies at the other end), and the throttle more than 1.6% of half range up (`opentx.cpp`, `checkThrottleStick`; `switches.cpp`, `isSwitchWarningRequired`). It still warns when SA, SC or SD is not in its starting position. **On the radio since 2026-12-19, 16:35**, slot 1, after the checked backup `B:/DroneRadio-Backups/2026-12-19_163325`. Not yet pressed on the radio itself.
4. The card says both now, and SA off and the throttle in the row for a press that does nothing.

## Test and pass mark

The press lifts it off level, under 5 degrees of lean and under 30 degrees of turn in the first 5 s, from a hard floor. If it leans to the front left again there, the floor was not the cause: look at that motor and its ESC.

## History

- 2026-12-19, 17:42: leaned left again with the rear left cured; the front left propeller is what is left ([[projects/drone/problems/H18-the-rear-left-propeller-slipped-on-its|H18]]).
- 2026-12-19, evening: the owner finds the rear left propeller slipping ([[projects/drone/problems/H18-the-rear-left-propeller-slipped-on-its|H18]]).
- 2026-12-19, about 17:30: the change-over ruled out; the front left corner after the crash of flight 34 is the suspect.
- 2026-12-19, 17:04 to 17:15: eight simulated take-offs point to the front left and rear right outputs changed over.
- 2026-12-19, 17:05: the propellers shown to be right; the connection of the motors is the suspect now.
- 2026-12-19, 16:55 to 17:00: the third outing read; the stone taken back as the cause. Files: `sim/flights/real/field_2026-12-19_spin2/` (not in git).
- 2026-12-19, 16:26 to 16:30: read at the desk. Log, video and the Pi's files: `sim/flights/real/field_2026-12-19_rotated/` (not in git).
- 2026-12-19, 18:04: lifted level and flew once the front left propeller gripped ([[projects/drone/findings/finding-272-the-first-automatic-take-off-hover|finding 272]]). **Passed:** the cause was the two left propellers slipping.
