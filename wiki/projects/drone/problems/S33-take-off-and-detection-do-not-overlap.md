---
title: >-
  S33: Take-off and detection do not overlap: Follow waits 20 s, and the Pi's program does not start by itself
category: projects
tags: [drone, problem, simulator]
node: problem
id: S33
area: simulator
status: in-progress
track: software
found_in: S28
sources:
  - "conversation"
created: 2026-12-17T03:11:48Z
updated: 2026-12-17T03:11:48Z
summary: >-
  Take-off and detection do not overlap: Follow waits 20 s, and the Pi's program does not start by itself
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# S33: Take-off and detection do not overlap: Follow waits 20 s, and the Pi's program does not start by itself

## Problem and evidence

The owner, 2026-12-16: in the first physical flight the automatic take-off and the detection are to run together, with the wearer standing in front, so that the picture corrects the height early. What stood in the way:

1. The radio's logic held Follow back for 20.5 s after the press, so the Pi only ever took over in the hover.
2. Nothing starts the Pi's program: it was started by hand over the network cable. Outdoors there is none.
3. Nobody could tell in the field whether the Pi is ready.
4. Taken over at 0.7 m, the drone could have flown towards the wearer below the height of their head.

Already so: the program looks from the moment it starts, also on the ground; it steers only after Follow.

## Fix

1. A second radio file, `tools/one_button/radio/takeoff_model_early.yml` (`make_model.py --early`): Follow put on from 6 s after the press ends the take-off, Hold for half a second, then Follow. The arm channel stays up its 20 s. The first file is unchanged. 20 tests on the radio's firmware code passed for each.
2. `tools/pi_service/`: a service that starts the program at power-on and again if it ends. Not installed; `install.sh` refuses until `pi-follow.txt` is released.
3. `announce = true`: a message in QGroundControl and two notes from the Pixhawk's buzzer when pictures are being looked at, three rising notes when the wearer is seen, on the ground only. Whether the owner's GPS has the buzzer is not checked.
4. `approach_min_height_m = 1.6`: towards the wearer only from that height up, confirmed by the picture; backwards always.

The height itself stays the autopilot's during the take-off. The picture's correction is used from the moment Follow is on, not fed to the Pixhawk.

## Test and pass mark

`tools/one_button/cases/join1.json`, the marks in the file: 12 flights, Follow on half a second after passing 0.7 m, wearer 5 to 9 m ahead; 11 of 12, none nearer than 1.0 m. Then on the Pi: the time from power-on to "ready", the service started and stopped, the program killed in standby (H3's lead first).

## History

- 2026-12-16, 22:15: built (`shirt_node_first15`, 1,011 checks). Flying: `join1`.
- 22:27: **`join1` stopped after three flights.** 02 and 03 good: the wearer seen on the ground before the press, Follow taken at about 0.75 m, 1.92 and 1.98 m high in the middle afterwards, never nearer than 2.03 m. 01 did not start (the simulator, left over from a set stopped just before). In 03 the wearer slid out of the picture to the left in the climb, and the look round began to the right: 280 degrees and 15 s. It now begins on the side where they were last seen. `join4` (`shirt_node_first19`) with the settings of `walk14` follows that set.
- The owner, 22:20: "nobody within 10 m" is taken off the flight card; the owner stands 8 big steps ahead of the nose. It was in no program.
- 2026-12-17, 00:15: `join4`, the first ten: **10 of 10 good**, the wearer seen on the ground in each.
- 2026-12-17, 00:50: **`join4` done: 11 of 12 good, the mark not met** (it also asks that none comes nearer than 1.0 m). The wearer was seen on the ground before the press in all twelve, Follow was taken at about 0.75 m, and the height settled at 1.80 to 1.86 m at the least and 1.95 to 2.03 m in the middle. In `join_12` the walker's path loops: after standing 45 s they walked straight at the drone from 2.8 m. The distance carried on, which now takes a wearer out of the feet's sight to be stopping, showed them coming only after 0.7 s; the drone backed away at 0.2 to 0.5 m/s, climbed late, and they passed 0.95 m under it. Same fault as the walking sets: a wearer who comes at the drone is seen late once the feet are out of view ([[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]]).
- 2026-12-17, 02:15: **`join5`: 11 of 12, never over anyone** (join_12, join4's 0.95 m pass, now 1.81 m nearest). The miss, join_10: the drone was for a while nearer the other person than the wearer, though it kept following the wearer. The take-off keys (`approach_min_height_m` 1.6, `announce`) are now defaults in both config files; `join6` flies them so with the camera's noise on ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
- 2026-12-18, about 03:30: **the Pi's half of the test done, without installing the service** (`tools/pi_bench/service_test.sh`: a transient unit with the service's own settings, gone afterwards; the Pixhawk on the lead, disarmed). From start to "ready" 6.4 s. The program killed in standby three times: started again by itself each time, ready after 7.6, 7.6 and 7.7 s. Stopped cleanly in 1.1 s. "Ready" counts only pictures the camera's chip has answered, so it is not said while the chip loads (3.5 s; the 70 s in older notes was the network's first upload). The Pi itself reaches the point where the service starts about 9.5 s after its kernel begins, so about 16 s from power-on to ready: an estimate, added up, not timed. Output: `tools/audit/results/2026-12-18/service_test.txt`. Left: the same from the drone's battery ([[projects/drone/problems/H13-the-pi-has-not-run-on-flight|H13]]), and installing it once the package is released.
