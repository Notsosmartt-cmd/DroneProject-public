---
title: >-
  Finding 195: Simulated take-offs and mass sweeps after flights 18 to 34 did not reproduce the climb of flight 34
category: projects
tags: [drone, finding, audit]
node: finding
id: 195
number: 195
status: recorded
sources:
  - "conversation"
created: 2026-12-15T15:49:50Z
updated: 2026-12-15T15:49:50Z
summary: >-
  Simulated take-offs and mass sweeps after flights 18 to 34 did not reproduce the climb of flight 34
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 195: Simulated take-offs and mass sweeps after flights 18 to 34 did not reproduce the climb of flight 34

*Moved here unchanged on 2026-12-15 from [[projects/drone/findings/finding-189-altitude-mode-flights-18-through-34|finding 189]], which had grown past one page. The times and files are as written then; nothing was measured again.*

## What was found

### Follow-up · 2026-12-14 16:20 EST

Two isolated automatic Gazebo takeoffs with the [[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|experimental model]]. Verified 1.5 and 2.5 m targets in simulated logs. Ground truth last two seconds averaged 1.606 and 2.440 m respectively. Peak horizontal excursions 1.390 and 1.396 m before settling near 10 degrees nose-up. Final mean motor command ~0.476 compared with ~0.62 during a real moving segment. Different conditions preclude a mass inference. No real indoor position source, altitude anomaly or kill transient reproduced. Defer physical automation. No live changes.

Log 34 at 111–121 s shows mean requested downward velocity 0.086 m/s, estimated downward 0.138 and approximate blended feedback downward 0.126. Visible rise against wall features while local height fell about 0.40 m. Control intent unknown. A persistent motor fault is low priority on current evidence. See full methods and motor comparison in `data/flight-review-2026-12-14/followup.md` and [height chart](file:///G:/DroneProject/data/flight-review-2026-12-14/Sixth/height34.png).

### Follow-up on sensor and hover estimates

2026-12-14. User declined extra sensors and considers kill switch resolved. imu_hover_audit.py examines existing ULogs through first kill. Parallel EKF instances are estimator solutions using different IMU inputs and can share barometer and other sensors, so they are not independent ground truth. Log 34 means downward velocity 0.090 and 0.239 m/s across the selected interval. Log 30 means upward velocity 0.312 and 0.255 m/s. These averages include ground and transient periods and do not isolate a defective IMU. Hover thrust estimate valid for 44% of samples in 30, median 0.504 while valid, and 67% in 34, median 0.591 while valid. This is sample fraction, not time fraction, and not necessarily steady hover. Several logs omit the topic. Valid is algorithmic validity and does not prove ground-truth accuracy. No parameter changes are justified by these numbers alone.

Review correction: disagreement between local-position change and integrated velocity can arise from EKF measurement corrections, timestamp interpolation and state definitions. Video scene geometry and range uncertainty limit comparison. This is a real difference between logged fields but it does not prove hardware or altitude failure. Investigate other logs, innovations, cross-axis vibration, barometer airflow and geometry with synchronized frame measurements. RPM and thrust were not present as measured feedback in these ULogs, motor commands are not actual RPM and do not independently determine thrust. Previous assumptions and automated simulation results are documented in followup.md. Further controlled model sweeps and fault injection remain outstanding.

### Cross-flight comparison and simulation sweep, 2026-12-14 22:08 EST

Analyzed logs 18–34 in overlapping 2 s pre-kill windows, using 20 ms interpolated CSV. altitude_crossflight.py produces altitude_crossflight.csv and summary. Maximum absolute local altitude change minus integrated local vertical velocity is 0.636 m in log 32 (11–13 s from log start, video 51.69–53.69 s) and 0.795 m in log 34 (26–28 s, video 125.47–127.47 s). Log 26 had 0.272 m while tilted on the floor. Log 32 has positive 0.805 m height change and +0.169 m integrated velocity, 34 +0.639 m height change versus -0.156 m integrated velocity. EKF instances had opposite mean vertical speeds in 32 and both negative/up convention downward in 34. Prekill window may include contact or motion, particularly close to kill in 32. Differences show logged estimator field inconsistency, not proven hardware failure or independent actual altitude. Height estimator corrections and temporal interpolation are alternatives. 34 window outside camera view, and 32 video needs closer validation. Earlier flights 8–17 not covered by this comparison.

Gazebo controlled 1.5 m takeoff, same configuration as test1.5. Separate model copies, unshare isolation, no live Pixhawk. Base link 0.56 kg (overall nominal 0.63 kg) gives final height 1.586 m and average motor command 0.435, peak XY 1.485 m. Base link 0.76 kg (overall 0.83 kg) gives 1.485 m, 0.513, peak XY 1.322 m. Weak case nominal 0.73 kg with thrust coefficient multiplied by 0.8 and motor time constants doubled gives 1.450 m, 0.542, peak XY 1.380 m. Each 18 s one run, last two second averages, no verified landing, no independent sensor fault injection. Mass variations did not adjust inertia. Weak case combines two changes and is not a physical battery model. Individual logs, SDFs and scripts in sweep_light, sweep_heavy, sweep_weak. Simulation has ideal positioning compared with indoor real flight. These are sensitivity tests, not calibrated proof of real behavior. Actual voltage-to-thrust relation, voltage sag, imperfect navigation and flight14 log34 matching remain unmodeled. No physical writes.

RPM could be available through compatible ESC telemetry, DShot or bidirectional DShot with supporting hardware and firmware. The actual ESC model and protocol compatibility remain unknown, so do not change PWM setup just to obtain it. Existing video or sound may provide approximate blade-pass frequency with aliasing, Doppler and other motor overlap, not direct per-motor validated RPM. Thrust requires a calibrated measurement or inference given mass and acceleration, with physical assumptions. User requests no purchases. https://docs.px4.io/v1.18/en/peripherals/dshot

## Record

The files are named in the text above.

## Leads to

[[projects/drone/findings/finding-189-altitude-mode-flights-18-through-34|finding 189]].
