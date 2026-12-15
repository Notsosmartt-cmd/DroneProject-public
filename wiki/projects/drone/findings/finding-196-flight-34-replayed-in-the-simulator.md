---
title: >-
  Finding 196: Flight 34 replayed in the simulator, ESC read-out options and the indoor position source
category: projects
tags: [drone, finding, audit]
node: finding
id: 196
number: 196
status: recorded
sources:
  - "conversation"
created: 2026-12-15T15:49:51Z
updated: 2026-12-15T15:49:51Z
summary: >-
  Flight 34 replayed in the simulator, ESC read-out options and the indoor position source
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 196: Flight 34 replayed in the simulator, ESC read-out options and the indoor position source

*Moved here unchanged on 2026-12-15 from [[projects/drone/findings/finding-189-altitude-mode-flights-18-through-34|finding 189]], which had grown past one page. The times and files are as written then; nothing was measured again.*

## What was found

### Replay, ESC passthrough and indoor positioning follow-up

2026-12-14 22:34 EST. Research checked PX4 current main ESC 4way documentation https://docs.px4.io/main/en/peripherals/esc_configuration_4way and installed v1.18 serial passthrough documentation https://docs.px4.io/v1.18/en/uart/serial_passthrough . Current main esc_4way only present on configured boards, acts as configuration server and can stop output drivers. Installed log ver_sw is 935addf1d6bec6e955b155494a52e7eb4b750eb3. Matching checkout does not contain src/drivers/esc_4way, and px4/fmu-v6c/default.px4board does not declare CONFIG_DRIVERS_ESC_4WAY or SERIALPASSTHROUGH. The checkout contains serialpassthrough source, but source existence alone does not establish compiled availability. The v1.18 page says no ready-made common configurator bridge. No physical firmware update, passthrough session, ESC read, write or query this turn. QGC minimized and could not be inspected via the available CUA binding. Therefore live command status and ESC identity, firmware and telemetry capability remain unknown. Recheck with esc_4way status or help in QGC MAVLink Console once QGC is restored and connected. ESC traffic/configurator itself requires disarmed vehicle, removed props, powered ESCs, correct firmware and interface. A timeout cannot identify an ESC. See https://docs.px4.io/v1.18/en/peripherals/dshot for bidirectional support caveats.

Log 34 stick replay: 32.7 s manual_control_setpoint, replay34_prepare.py extracts pitch/roll/throttle/yaw. PX4 935addf1d6, Altitude mode, isolated network PID mount namespace, vehicle is a Gazebo simulated QAV250, no real connection. Existing physical model 730 g, assumed four 10-degree forward rotors, with Flight 13 controller profile, selected vertical settings checked against log 34. The simulator uses board rotation 0 because simulated IMU aligned with simulated frame, while physical log has SENS_BOARD_ROT 4. Recorded arm and simulation arm were aligned to first logged sample, without physical takeoff/contact initial state or latency perfectly matched. Stick mean absolute difference 0.035–0.053 normalized due to 5 Hz original logging and scheduling. Real local estimated height and velocity compared against simulated truth, so estimator bias and actual path uncertain. Assumed model does not reproduce actual video environment, battery sag, IMU discrepancy, power or ground contact. End triggered simulation-only force-disarm. Sim mode 1 active, 4 seen outside replay. No physical control.

Case baseline: sim maximum relative height 0.89 m, real local estimate 2.40 m. 12–22 s mean thrust command 0.47 sim vs 0.62 real; simulated up velocity -0.08 m/s vs real estimated -0.14. 26–30 s heights 0.01 vs 1.46 m, up 0.00 vs -0.15. Thrust coefficient 0.8 of baseline: max sim height 0.25 m, motor mean 0.51 in 12–22 s. Voltage surrogate: constant speed cap scaled by 10.5/11.5, sim max height 0.87, motor mean 0.47. This is an illustrative speed cap, not measured voltage-to-speed model, and does not model changing battery voltage. None reproduced late climb. Cases individually in replay34_baseline, replay34_thrust_low, replay34_voltage_surrogate with full sim ULogs, input CSV, SDF and compare.csv. replay34_score.py and replay34_plot.py reproduce report and graph replay34_comparison.png. One run each is exploratory, not calibration. Real-versus-sim throttle mismatch must be considered. The powered region does not reproduce logged contact history and retains idealized horizontal position.

Indoor position: px4 docs https://docs.px4.io/main/en/ros/external_position_estimation and https://docs.px4.io/main/en/computer_vision/visual_inertial_odometry discuss MAVLink external vision, PX4 fusion and quality. Local node/src/vision/ground_flow.cpp tracks ground, node/src/main.cpp builds source from attitude and relative altitude plus assumed gf_height_offset_m 0.24, gf_send_odometry default false, node/src/link/px4_link.cpp sends velocity-only ODOMETRY. Existing wiki finding 124 reported idealized velocity bridge with simulated noise, not actual camera VIO, where 4/5 noisy 30 Hz cases lasted 100 s. Camera ground flow scale depends on ground height and texture, camera extrinsics and synchronized attitude. Accuracy and Pi throughput with actual AI camera and indoor carpet remain unverified; person-derived height assumes person visible. VIO may use camera and Pixhawk IMU, monocular visual-only scale is ambiguous. No evidence that this is currently fused or tested on the current aircraft, and no proof position mode can safely hold indoors. Next conduct offline recordings and SITL tests of actual pipeline with GPS denied, timestamp jitter and dropped images, then disarmed carried test before any fusion write or physical autonomous flight. User does not want added hardware.

## Record

The files are named in the text above.

## Leads to

[[projects/drone/findings/finding-189-altitude-mode-flights-18-through-34|finding 189]].
