---
title: >-
  Finding 181: Phase 2 calibration session and live orientation check
category: projects
tags: [drone, finding, audit]
node: finding
id: 181
number: 181
status: recorded
sources:
  - "conversation"
created: 2026-12-13T16:10:15Z
updated: 2026-12-13T16:10:15Z
summary: >-
  Phase 2 calibration session and live orientation check
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 181: Phase 2 calibration session and live orientation check

## What was found

2026-12-13 11:10 EST — QGroundControl Sensors > Orientations displayed Autopilot Yaw 180° and Mag 0 No rotation. No orientation values changed. The refreshed pre-calibration parameter backup is `data/flight-review-2026-12-12-1333/pixhawk-phase1-refreshed-2026-12-13.params`. See [[projects/drone/findings/finding-161-the-backward-pixhawk-used-yaw-180|mount audit]].

## Record

2026-12-13 11:10 EST — Phase 2 started. No sensor calibration, radio calibration, motor test, parameter write or reboot has occurred in this session. Physical leveling and live attitude response are pending the owner's preparation.

2026-12-13 11:12 EST — Owner reported aircraft positioned. QGroundControl MAVLink Inspector ATTITUDE component 1 updated at approximately 100 Hz. Two readings showed roll −0.00758 and −0.00778 rad (−0.43° and −0.45°), pitch −0.05139 and −0.05150 rad (−2.94° and −2.95°). Whether the motor plane was independently measured level remains to be established. Do not interpret this as a measured sensor error without that reference. No calibration or settings were changed.

2026-12-13 11:19 EST — Owner authorized recalibration. With aircraft stationary, QGroundControl Sensors > Gyroscope > Calibrate Gyroscope was started. QGC displayed “Calibration complete” and a green Completed indicator by 11:19:55 EST. The comparison below found no parameter change. Pre-calibration backup is in the Record above. Level Horizon remains uncalibrated in this session because physical level is unverified.

2026-12-13 11:21 EST — Refreshed QGC's parameter list and exported `data/flight-review-2026-12-12-1333/pixhawk-after-gyro-2026-12-13.params`. Compared all 1,207 values against the refreshed pre-calibration export with absolute tolerance 0.000001 and relative tolerance 0.0000001. No changes detected. Machine-readable diff `data/flight-review-2026-12-12-1333/gyro-calibration-diff-2026-12-13.json`. QGC reported completion, but the exported comparison does not establish that persistent calibration coefficients changed. No reboot or post-reboot verification performed.

2026-12-13 — Opened QGroundControl accelerometer calibration confirmation. It displays Autopilot Orientation Yaw 180° and instructions to hold the aircraft still in six orientations. The confirmation is pending; no accelerometer calibration has started. Owner needs to position the aircraft during the timed sequence.

2026-12-13 — Owner performed the six-position accelerometer calibration. At follow-up QGC displayed “Calibration complete” with all six positions green. Refreshed and saved `data/flight-review-2026-12-12-1333/pixhawk-after-accel-2026-12-13.params`. Compared 1,207 values to the post-gyro export. Nine accelerometer parameters changed, including six offsets and three ACC0 scales. No other differences were detected at the documented tolerance. Full before and after values are in `data/flight-review-2026-12-12-1333/accel-calibration-diff-2026-12-13.json`. Completion was observed on QGC at follow-up, not timed at the exact moment it finished. No post-reboot verification yet.

2026-12-13 — Owner turned on Pocket transmitter and reported a display value of −1 when a spring-centered right stick was released. QGC radio monitor showed centered roll, pitch and yaw at the observed instant. The requested throttle-only sweep and its channel-4 response are pending. No radio calibration or trim change was made by the agent. A one-unit display offset alone does not establish a flight-control problem; the exact field in the supplied photograph remains unverified.

2026-12-13 — Owner reports that channel 4 remained stationary during a throttle-only sweep and moved when the left stick was moved sideways. This is a user-observed pass of the throttle/yaw independence check, not a numeric endpoint calibration. QGC Radio > Calibrate was opened and shows a Zero Trims prompt; calibration has not started or been saved. User previously reported a −1 on the Pocket display. Confirm the trim field and zero trims and subtrims as appropriate before proceeding.

2026-12-13 — QGC repeatedly displayed “GNSS signal jammed” indoors. Reexamined `sensor_gps` in archived SecondManualFlight logs 8–11. Jamming state contained 1 and 2, which PX4 1.18 documents as OK and mitigated, respectively. State 3 (detected) was not present in those logged samples. Log 11 jamming indicator ranged from 9 to 49 and reported a 3D fix. These historical values do not establish the current cause or reliable indoor position. Source for the enum: https://docs.px4.io/v1.18/en/msg_docs/SensorGps. Indoor USB or other local interference is a possibility. Compare a props-off clear-sky baseline and powered configurations; do not weaken GPS checks to clear the warning.

2026-12-13 — Owner reports completing QGC radio calibration and seeing the parameters written. At follow-up QGC was back on the Radio page; the completion message itself was no longer visible. The agent refreshed the parameter list and exported `data/flight-review-2026-12-12-1333/pixhawk-after-radio-2026-12-13.params`. Comparison with the post-accelerometer, pre-radio export found three changes among 1,207 parameters: RC4_MIN 1201→1000, RC4_MAX 1784→2000, RC1_TRIM 1489→1488. RC4_TRIM remained 1494, RC3 range remained 1000–2000, axis mapping remained roll 1, pitch 2, throttle 3, yaw 4, and board rotation remained 4. Exact diff `data/flight-review-2026-12-12-1333/radio-calibration-diff-2026-12-13.json`. The revised yaw range includes the prior flight's observed 2005 approximately; it does not prove the yaw problem or flight instability is resolved. Endpoints, switch functions and persistence after reboot still require checks. No subsequent reboot or additional calibration performed.

2026-12-13 11:45 EST — Owner reports moving all sticks for the post-calibration check. Individual movement outcomes were not explicitly reported and the agent did not observe the sweeps. A refreshed QGC export `data/flight-review-2026-12-12-1333/pixhawk-after-stick-check-2026-12-13.params` compared against the post-radio export contained two differences among 1,207 parameters: RC1_TRIM 1488→1489 and RC4_TRIM 1494→1507. RC4 range remained 1000–2000, mapping and orientation unchanged. Cause of these trim-value changes is not established. No agent parameter edits or reboot occurred. A refreshed readback alone does not prove persistence through reboot.

## Leads to

The rest of the session, from the attitude-direction check to Level Horizon: [[projects/drone/findings/finding-199-attitude-direction-mode-switch-battery-and|finding 199]].

[[projects/drone/plan/second-flight-checks|Calibration and flight checklist]] and [[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|flight analysis]].
