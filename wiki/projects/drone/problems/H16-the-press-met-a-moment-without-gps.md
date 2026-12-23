---
title: >-
  H16: The press met a moment without GPS, so the automatic take-off was refused
category: projects
tags: [drone, problem, bench]
node: problem
id: H16
area: bench
status: done
track: hardware
sources:
  - "conversation"
created: 2026-12-19T21:14:43Z
updated: 2026-12-19T23:12:04Z
summary: >-
  The press met a moment without GPS, so the automatic take-off was refused
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# H16: The press met a moment without GPS, so the automatic take-off was refused

## Problem and evidence

First try of the automatic take-off outdoors, 2026-12-19, the owner alone with the field card: SE pressed, nothing happened. Nothing was broken. PX4 had no position in that moment and Takeoff mode needs one.

**The time line.** PC time, good to about 2 s. The Pixhawk was not restarted between the field and the desk, so its own clock and memory were read afterwards. The Pi's clock was 90 minutes slow that day; its files carry 14:31 for 16:01.

| PC time | Since power on | What happened | Read from |
|---|---|---|---|
| 16:01:04 | 0 s | battery in | the Pixhawk's clock |
| 16:01:46 | 42.5 s | first position accepted | `vehicle_local_position.ref_timestamp` |
| about 16:02:11 | about 67 s | position dropped: the estimate jumps 0.7 m, then stands still to the centimetre for about 10 s | the Pi's log, 45.8 s |
| **16:02:13** | **69.5 s** | **SE pressed** | Hold came at 89.5 s (`nav_state_timestamp`), and the radio gives Hold 20.0 s after the press |
| about 16:02:21 | about 77 s | position back, and held until the drone was picked up | the Pi's log, 56 s |
| 16:03:29 | 145.4 s | kill on | `action_request`, action 4 |
| about 16:03:34 | about 150 s | drone picked up | pitch in the Pi's log |

- Pressed 70 s after power on, not the card's 2 minutes. Waiting would have helped, not settled it: the position came and went by itself.
- The radio, the battery, the Pi (`throttled=0x0`) and the node were fine. The node saw the wearer at about 7 m outdoors (its own range).
- **Cause:** the receiver reports a speed accuracy of 0.4 to 0.9 m/s and the limit on the ground is 0.5 (`EKF2_REQ_SACC`). One bad sample starts the waiting time (`EKF2_REQ_GPS_H`, 10 s) again, and after some seconds without a pass PX4 stops using GPS. Known from indoors: [[projects/drone/findings/finding-193-gps-position-was-accepted-in-2|finding 193]].
- Seen at the desk afterwards: horizontal accuracy 3.07 m against a limit of 3.0, and the drift check, refuse it too.
- Not the cause: the Pi's camera. Speed accuracy 0.73 off, 0.73 on, 0.76 off. The receiver's interference figure reads 150 to 250 at this desk.
- **A second block after carrying it:** the fence (`GF_MAX_HOR_DIST`, 40 m from where it got its position) counts as left, and that refuses arming in every mode until the next power on.

**In the code** (PX4 v1.18.0, 935addf1d6):

| What | Where |
|---|---|
| Takeoff needs a local position on a multicopter | `src/modules/commander/ModeUtil/mode_requirements.cpp`, lines 172 to 180 |
| The strict checks on the ground, each sample, for `EKF2_REQ_GPS_H` on end | `src/modules/ekf2/EKF/aid_sources/gnss/gnss_checks.cpp`, `GnssChecks::run` and `runInitialFixChecks` |
| In the air only far wider limits count (50 m, 10 m/s) | the same file, `runSimplifiedChecks` |
| GPS given up when no sample passes | `src/modules/ekf2/EKF/aid_sources/gnss/gps_control.cpp`, "GNSS quality poor - stopping use" |
| The fence refuses arming | `src/modules/commander/HealthAndArmingChecks/checks/geofenceCheck.cpp` |
| The follow steers by speed over the ground | `node/src/link/px4_link.cpp`, `send_velocity` |

## Fix

Softened on the Pixhawk at the owner's order, disarmed, kill on (`data/bench-2026-12-19/gps-soft.params`):

| Setting | Was | Now |
|---|---|---|
| `EKF2_REQ_SACC`, speed accuracy | 0.5 m/s | 1.5 |
| `EKF2_REQ_EPH`, horizontal accuracy | 3 m | 5 |
| `EKF2_REQ_EPV`, vertical accuracy | 5 m | 8 |
| `EKF2_REQ_PDOP` | 2.5 | 4 |
| `EKF2_REQ_HDRIFT` | 0.3 m/s | 1.0 |
| `EKF2_REQ_VDRIFT` | 0.5 m/s | 1.5 |
| `EKF2_REQ_GPS_H`, time without a fault | 10 s | 5 |

Kept: a 3D fix, 6 satellites, the spoofing check, the fence. To go back: `data/bench-2026-12-19/pixhawk-before-gps-144054.params` (the settings before both changes; its name has the Pi's clock).

**What it costs:** it can now take off with a poorer position and may wander more in the hover. Not flown in the simulator with these limits. What the limits do in the air does not change.

**GPS is not removed.** The take-off, the hover and the follow need a position or a speed over the ground, and on the real drone GPS is the only source. The simulated flights of the take-off package used GPS too; without it the take-off is refused ([[projects/drone/findings/finding-164-one-button-take-off-works-in|finding 164]]). The way without it is the ground speed from the camera ([[projects/drone/plan/position-and-speed-sources|position and speed sources]]): it has held the follow in the simulator with GPS off ([[projects/drone/findings/finding-133-declaring-the-estimates-age-to-px4|finding 133]]), is not on the drone, and has not been shown for the take-off.

## Test and pass mark

- At the desk: GPS accepted without a break for 40 s. **Passed:** 228 of 236 looks (the first 5 s are the waiting time), no check failing; before, 16 of 209.
- Outdoors: the press arms and climbs at the first try after 2 minutes, and the hover stays within 2 m for 20 s. Open.

## History

- 2026-12-19, 16:06 to 16:11: the drone read at the desk as it came from the field. Copies: `sim/flights/real/field_2026-12-19_no-takeoff/` (not in git).
- 2026-12-19, about 16:11: `EKF2_REQ_SACC` 0.5 to 1.0. Not enough: horizontal accuracy and drift still failed.
- 2026-12-19, about 16:13: the seven settings above, 7 of 7 read back.
- 2026-12-19, 16:21: armed outdoors at the first press, 53 s after power on. GPS there: speed accuracy 0.20 to 0.36 m/s, horizontal 0.6 m, 22 to 23 satellites, inside the old limits too. The hover is still open ([[projects/drone/problems/H17-the-first-automatic-take-off-tipped-onto|H17]]).
- 2026-12-19, 18:04: armed at the press, hover within 0.34 m for 30 s ([[projects/drone/findings/finding-272-the-first-automatic-take-off-hover|finding 272]]). **Passed.**
- 2026-12-19, 21:27: **the 40 m fence is off** (`GF_MAX_HOR_DIST` 40 to 0, the owner's order), so carrying the drone with the battery in no longer blocks the take-off. Read back: the only one of 1,207 settings that changed. The 20 m height limit stays; nothing now stops the drone by distance except the pilot. Set on 2026-12-08 by an agent from the simulator's values, not by the owner. `data/bench-2026-12-19/fence-off.params`; before it: `pixhawk-before-fence-212651.params`.
