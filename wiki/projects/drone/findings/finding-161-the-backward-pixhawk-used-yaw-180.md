---
title: >-
  Finding 161: The backward Pixhawk used Yaw 180 in all four second flight logs
category: projects
tags: [drone, finding, audit]
node: finding
id: 161
number: 161
status: recorded
when: 2026-12-12
sources:
  - "conversation"
  - "data/flight-review-2026-12-12-1333/mount_audit.json"
  - "wiki/projects/drone/build-photos/2026-12-06_201359_pixhawk-mounted-01.jpg"
  - "https://docs.px4.io/v1.18/en/config/flight_controller_orientation"
created: 2026-12-12T19:19:48Z
updated: 2026-12-12T19:19:48Z
summary: >-
  The rear-facing board setting matches the mount. Check level, compass and radio separately. The first-second pitch readings were 2.8–4.4 degrees nose down.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 161: The backward Pixhawk used Yaw 180 in all four second flight logs

## What was found

The owner reports an upright Pixhawk with its arrow toward the tail. The [mounting photo](../build-photos/2026-12-06_201359_pixhawk-mounted-01.jpg) shows the arrow away from the camera opening. The earlier [[projects/drone/drone-electronics-map|physical tilt checks]] agreed with the camera end as forward. These records predate the impact.

All four PX4 1.18.0 logs show the same settings. The board rotation is correct for that installation. A 180° turn around the vertical axis flips the two horizontal axes and preserves the vertical axis. It cannot by itself reverse the gyro's yaw sign. ^[inferred]

| Item | Recorded state | Interpretation |
|---|---|---|
| Board | `SENS_BOARD_ROT=4`, offsets X +0.066°, Y +2.626°, Z 0° | Yaw 180°. The offsets are fine corrections. Do not add 180° again or zero the pitch offset without checking level. |
| Internal IMUs | ACC0/1 and GYRO0/1 rotations −1, recorded IDs match calibration IDs | Internal convention. Stored IDs alone cannot certify current calibration. |
| Compass | Published sensor 396809 matches MAG0, rotation 0, priority 75. MAG1 priority 0. Auto-rotation enabled. | MAG0 has its own alignment. Check its actual mounting and real heading independently. |
| Actuators | AUX1–4 map to M4, M1, M2, M3. Rotor corner and torque signs agree with [[projects/drone/findings/finding-126-first-flight-motor-commands-and-yaw|the construction record]]. | Keep nose-relative corners. The log cannot verify current wiring, propeller installation or thrust. |
| Board position | `EKF2_IMU_POS_X/Y/Z` all zero | Offset from the center of gravity is unmeasured. The arrow establishes orientation only. |

First-second median roll/pitch in degrees for logs 8–11 were −2.08/−2.81, −1.22/−4.40, −0.80/−3.18 and −0.90/−3.34. The frame could have been resting unevenly. Check independently level motor mounts before judging the horizon. ^[ambiguous]

Two magnetometer observations were rejected during log 8 at +9.913 and +13.333 s. Log 11 had zero rejections and the first false heading-consistency flag at +5.708 s followed the +5.456 s impact. No logged magnetometer fault in any run. These samples do not diagnose a reversed compass.

## Record

Measured 2026-12-12. In `data/flight-review-2026-12-12-1333/`, run `mount_audit.py` with the flight_evidence Python environment. It reads logs 8–11, compares the selected settings and converts the attitude quaternions to roll and pitch over [0, 1) s. The saved output is `mount_audit.json`. An optional component 1 QGC export argument prints differences as [log 8, export], with null for missing fields.

All eight configuration checks passed per log. All 110 selected values matched both December 11 exports in `data/first-flight-review/`. No parameter change events appeared. In-memory test changes to rotation, torque sign, AUX mapping, yaw channel and compass ID were each detected. CH4 exceeded the configured maximum of 1784 in all four recordings, reaching 2005. This separate range issue remains open. No live readback or hardware write was performed.

## Leads to

[[projects/drone/plan/second-flight-checks|Next-flight checklist]] · [[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|Flight timeline]] · [[references/secondmanualflight-px4-mode-requirements|PX4 documentation]] · [[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]]
