---
title: >-
  Finding 189: Altitude mode flights 18 through 34 show climb despite descent requests and kill switch reversals
category: projects
tags: [drone, finding, audit]
node: finding
id: 189
number: 189
status: recorded
sources:
  - "data/flight-review-2026-12-14/report.html"
created: 2026-12-14T21:05:51Z
updated: 2026-12-14T21:09:04Z
summary: >-
  Altitude mode flights 18 through 34 show climb despite descent requests and kill switch reversals
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-14
---

# Finding 189: Altitude mode flights 18 through 34 show climb despite descent requests and kill switch reversals

## What was found

The aircraft achieved repeated climbs in Altitude mode. Holding height remains unresolved. Defer further indoor flights and automated launches. The strongest evidence against a purely pilot-input explanation comes from Sixth log 34. The earlier Stabilized diagnosis in [[projects/drone/findings/finding-182-thirdmanualflight-shows-a-throttle-reduction-before]] does not explain all of these flights.

- FourthManualFlight, 12:06:34 EST, 196.07 s, logs 18–23. Low movement and tipping on carpet through 22. The apparent takeoff detections alone overcount real flights. After changing location, 23 visibly climbs across tile at 178–183 s. Relative height estimate +1.14 m. Kill at 183.59 s precedes peak shock by 1.24 s. Tile alone cannot explain improvement because inputs, time and location also changed.
- FifthManualFlight, 12:43:49 EST, 266.81 s, logs 24–30. A dog passes through the flight area in 24. Floor-level spin in 25–26. At 118.2 s in 26, roll was about −23°, yaw target +108°/s versus measured −336°/s. Ground contact and constrained attitude make motor attribution unreliable. In 27 stick falls from 73% to 36% by 157.3 s and descent starts before kill. In 28 the stick reaches bottom before kill. Logs 29–30 climb until near kill. Log 30 reaches +3.03 m estimated relative height, with a visible climb toward the staircase. Kill at 238.99 s precedes the strongest shock by 1.08 s.
- SixthManualFlight, 15:40:52 EST, 137.48 s, logs 31–34. Low traverse in 31, clear rise in 32, sudden lateral movement in 33. In 34 the drone rises past the sofa toward the top of the frame and disappears above it around 123 s. See Sixth/final.jpg from 109 s, one frame per second. No view of final contact. From 111–124 s stick median 39.4%, maximum 47.8%, trajectory requests hold or descent in 98.5% of samples. Local position controller velocity targets also average downward in successive three-second windows. Median normalized thrust request magnitude 0.619. Estimated vertical velocity implies 1.81 m descent over that interval. From 120–132 s local height rises 2.52 m and barometer altitude rises 2.77 m while integrating vertical velocity implies 1.60 m descent. Separate state corrections can produce disagreement. The camera confirms the earlier direction, not metric height or movement outside frame. No local z reset or primary estimator switch, barometer fusion active, no GNSS velocity fusion, barometer test ratio below 0.02 in 34. Accelerometer clipping increments reported near 130.1 s after a 35 m/s² transient near 129.3 s. Too late to explain the initial discrepancy. Investigate vibration, pressure disturbance and estimator bias. No single sensor failure proven.

## Switch and battery evidence

- In 24, 28 and 34 kill was released before disarm. Manual control switch topic in 28 shows 73 ms first activation and in 34 74 ms. In 34 kill on at 132.218 s, off 132.292 s, back on 133.896 s. Commander agrees. Output instance 1 channel 0 showed 1733 µs at 132.32 s and 1000 µs at 134.01 s. Rapid roll around 132.8 s and peak shock 113 m/s² at 133.13 s. The earlier transient predates kill. No proof of switch bounce, operator intent, actual RPM or impact location. Sparse raw RC misses the short pulse. Never treat kill as a landing command. See [PX4 emergency switches](https://docs.px4.io/main/en/config/safety#kill-switch).
- Minimum pre-kill pack readings by session 10.64, 11.15 and 10.02 V. Log 31 emergency at video 20.40 s with 10.58 V, 4% and only 7.1 mAh counted. Unlike [[projects/drone/findings/finding-188-live-battery-estimate-exceeded-configured-capacity]], this cannot be explained by exceeding 1800 mAh. Log 34 low at 127.93 s, emergency after final kill. No observed mode change, vehicle failsafe flag or evidence of a battery-triggered shutdown. Pack identity, true cell voltages and current accuracy unknown.

## Record

2026-12-14 16:02–16:09 EST. Used QGroundControl Onboard Logs download to Documents/QGroundControl/Logs. Selected all, including earlier logs. Copied only new 18–34 into G:/DroneProject/data/flight-review-2026-12-14/{Fourth,Fifth,Sixth}. Byte comparison, SHA-256 manifest, no ULog corruption flags or reported dropouts. No parameter writes, reboot, erasure or motor tests. Each log reports nav_state 1, no valid XY or bottom range, SENS_BOARD_ROT 4, forward axis X ~0.174, BAT1_V_FILT 0.20 and EKF2_HGT_REF 0. Rotor command is not RPM or thrust. No defensible weight estimate from these runs.

Open [local review](file:///G:/DroneProject/data/flight-review-2026-12-14/report.html). Each folder includes source.json with MOV path and hash, ULogs, telemetry CSV, plots, events.csv, contact sheets and audio. Use tools/flight_evidence/.venv Python from review directory. analysis.py uses local QGC files. FFmpeg mono 16 kHz WAV and one frame per second tiled 5 by 5. audio.py, sync.py, info.py, detail.py, sensors.py, audit.py and report.py reproduce derived evidence. Video seconds = boot seconds minus 99.75, 27.90 and 53.65 respectively. Matched command envelope to 660–2580 Hz audio power on 50 ms grid, correlation 0.70, 0.74, 0.83. Allow several tenths of a second. Onboard relative timing is independent of audio. Visual review of selected frames, no speech model. 20 ms plots carry prior samples forward. Use native timestamps for switch timing and clipping. File listing times are later than starts.

## Leads to

1. With propulsion unpowered, check transmitter switch output versus PX4 manual_control_switches at sufficient sample rate. Confirm maintained state and investigate reversals without arming.
2. Inspect impact damage and mounts. Verify pack and power monitor independently under controlled conditions. Keep warnings enabled.
3. Prioritize independent height reference, compare both IMUs, barometer, vertical innovations, thrust and measured motion in controlled testing. Replay the discrepancy in simulation before any gain or hover-thrust change. Avoid fitting to the 0.619 request from this unstable climb. See [PX4 estimator guidance](https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf).
4. [Altitude mode](https://docs.px4.io/main/en/flight_modes_mc/altitude) permits lateral drift. A valid indoor position source is needed for position hold. Do not infer reliable hover from the takeoff flag.

## Follow-ups

- [[projects/drone/findings/finding-195-simulated-take-offs-and-mass-sweeps|finding 195]]: two simulated automatic take-offs, the hover estimates in logs 30 and 34, the comparison across flights 18 to 34 and the mass and thrust sweeps (2026-12-14, 16:20 to 22:08 EST).
- [[projects/drone/findings/finding-196-flight-34-replayed-in-the-simulator|finding 196]]: flight 34's sticks replayed in the simulator, ESC read-out options and the indoor position source (2026-12-14, 22:34 EST).
- Read again on 2026-12-15 with a height from the video: [[projects/drone/findings/finding-191-measured-from-the-video-the-autopilot|finding 191]], [[projects/drone/findings/finding-192-the-barometer-reads-1-to-3|finding 192]].
