---
title: >-
  Checks before the next manual flight and before automated hover
category: projects
tags: [drone, plan]
node: plan
id: second-flight-checks
status: superseded
superseded_by: "H12"
sources:
  - "conversation:2026-12-12"
  - "data/flight-review-2026-12-12-1333/report.html"
  - "data/flight-review-2026-12-12-1333/mount_audit.json"
  - "tools/one_button/one_button_test.py"
created: 2026-12-12T19:21:00Z
updated: 2026-12-14T03:42:42Z
summary: >-
  Post-impact checks for board alignment, radio, power and yaw. Separate simulation tests for hover readiness and failed transitions.
provenance:
  extracted: 0.35
  inferred: 0.6
  ambiguous: 0.05
base_confidence: 0.8
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Checks after SecondManualFlight

**Superseded 2026-12-18** (the owner): no check for crash damage and no manual flight first. The next flight is the automatic take-off: [[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]].

## After ThirdManualFlight

2026-12-13T22:42:42-05:00 — [[projects/drone/findings/finding-184-gps-height-reset-and-voltage-filter|Sensor audit]] and [[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|Altitude tests]] supersede the earlier readiness summary.

- [x] Trace Flight 13 reset, replay voltage filtering and compare the model across logs 11 and 13.
- [ ] Verify steady power-module voltage once using a simultaneous independent reference. Resolve recurring spikes. No more charger photos needed.
- [ ] Verify stationary height through GPS acquisition, then verify stable height and control with clearance for forward movement. Avoid a confined Altitude-mode attempt. The simulator did not establish safe clearance.
- [ ] Resolve residual yaw and verify horizontal positioning before one-button hover. No additional RC, level or ESC calibration indicated by this audit.

**2026-12-13 18:59 EST historical status** See [[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|flight finding]] and [[projects/drone/findings/finding-181-phase-2-calibration-session-and-live|calibration record]] for evidence and timestamps. Level Horizon is complete and readings near level after reboot. Yaw radio endpoints corrected; axis direction, motor mapping, individual low-speed response and mode/kill indications checked as recorded; owner inspected mounts and propellers. ESC calibration sequence completed, but actual ESC endpoint storage and loaded thrust remain unverified. Owner reported a single approximately −10° phone measurement on a motor mount and authorized assuming all four tilt forward equally; rotor-axis parameters were updated and verified after reboot with a full rollback backup. This geometry remains an assumption and the change has not been flight validated. The prior opposite-yaw event and thrust margins remain unresolved. No simultaneous independent present battery-voltage comparison or loaded power validation completed; an earlier QGC voltage reading was 11.35 V and percentage was unreliable. Owner deferred compass calibration. Motor removed for measurement requires reinstallation; current reinstallation and battery charge status are not documented here. The estimated Gazebo comparison was not an exact flight replay and cannot clear the yaw issue. Original unchecked items below are historical, not the authoritative completion status; do not repeat completed tests without a specific reason.

**2026-12-13 13:20 EST status clarification:** The checkboxes below are the original proposed checklist and do not reflect all subsequent work. See [[projects/drone/findings/finding-181-phase-2-calibration-session-and-live|the phase 2 record]] for completed accelerometer, gyro, radio, attitude-direction and persistence checks, and the owner's propeller, motor and mount inspection. Yaw 180° was already set; yaw radio endpoints were corrected. Independently referenced level, simultaneous power-sensor comparison and the cause of the observed yaw saturation remain unresolved. The compass check remains deferred at the owner's request. No evidence establishes that changes have fixed flight; an earlier conversational recommendation for an immediate hover did not adequately reflect these outstanding findings. No PID, hover-thrust, battery scaling or motor settings were changed in this phase.

**Flight remains on hold.** The last climb ended with a hard impact and inversion. The main throttle drop was received before impact. The opposite yaw during log 8 remains unexplained. Start with [[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|the synchronized evidence]] and [[projects/drone/findings/finding-161-the-backward-pixhawk-used-yaw-180|the mounting audit]]. The checklist below is proposed. Check boxes only with new evidence.

## Calibration order and decision record

2026-12-13 phase 1 — QGroundControl's first export was stale and exactly matched the December 11 export. Tools > Refresh obtained newer values. The refreshed export has all 1,207 parameters and matches log 11 except flight UUID and accumulated flight time, which increased. The 110 orientation, sensor-ID, output, radio and tuning settings match log 11. The first export differs in 12 sensor offsets and two counters. Use `data/flight-review-2026-12-12-1333/pixhawk-phase1-refreshed-2026-12-13.params` as the pre-calibration backup. The earlier `pixhawk-phase1-2026-12-13.params` is stale and must not be used as the current backup. Full comparison `phase1-refreshed-diff.json` is in the same folder. No parameter writes or calibrations were performed. QGC reported GNSS signal jammed during this indoor session; this is an observed warning, not a diagnosis.

1. Inspect the mount after impact. Keep the props removed. Save the live QGC parameter export before editing. Confirm the current rear-facing, upright installation and Yaw 180° (4). Keep sensor compensation in PX4. A second yaw reversal in RC, motor assignments or companion software would invalidate the frame convention.
2. Verify the attitude signs and repeated level readings below. If the board shifted, secure it first. Use QGC Sensors for any required gyro and accelerometer calibration, then Level Horizon with the motor plane independently level. Recheck signs and level after reboot. Do not subtract the logged floor angle by hand.
3. Check the separate compass against physical heading. Recalibrate away from magnetic interference if the installation changed significantly or the heading test fails. Check CH3 and CH4 independently, then correct transmitter issues and use Radio calibration to capture real endpoints. Confirm center and full travel again.
4. Correct voltage or current scaling only with simultaneous reference readings. Save a second export after reboot and review the differences. Leave ESC ranges, PID gains and hover thrust unchanged unless separate tests support a change.

2026-12-12 follow-up — Windows identified PX4 FMU v6C.x on COM3. Direct readback was denied while QGroundControl was running. The audit covers archived settings. Current export, physical verification and calibration remain pending. No live settings changed.

## Local software checks

- [x] Audit logs 8–11. The 110 selected settings match the earlier backups. Eight layout and ID checks passed per log. The correct rear-facing board setting was already present.
- [ ] Export current parameters from the physical vehicle before changing anything. Close any simulator connection first. Run the command below from the repository root, replacing the example file name. Investigate every missing or changed field. Preserve before and after exports. A clean comparison can still contain the old CH4 problem.
- [ ] Check the radio input during a controlled throttle-only sweep. Record the transmitter and QGC monitors together or capture the raw RC channels. Check both yaw endpoints, yaw center and all other axes, including after releasing the arming gesture. Resolve transmitter coupling before calibrating PX4. Save the result after a reboot.
- [ ] In simulation, compare the real generic airframe settings and the estimated QAV250 profile using the same inputs and model. Compare yaw error, rate oscillation and sustained saturation. Vary ground friction, initial tilt, motor asymmetry and mass separately. Reproduce the log 8 spin and log 11 throttle drop separately. Document runs that cannot reproduce either. Do not transfer estimated geometry or gains to hardware from this comparison.

```powershell
& tools/flight_evidence/.venv/Scripts/python.exe data/flight-review-2026-12-12-1333/mount_audit.py '.\current.params'
```

## Hands-on checks before another manual flight

These belong to [[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]] and the [[projects/drone/plan/work-order-hardware|hardware work order]]. Work through them in order. Stop on a discrepancy.

- [ ] **Power disconnected.** Remove propellers. Inspect each prop, motor bell and shaft, motor mount, frame, wiring, battery and connector for strike damage. Replace damaged or suspect parts. Confirm the Pixhawk mount is secure, upright, square to the frame and free of cable tension. Verify the battery and payload cannot shift. A flick test cannot quantify thrust.
- [ ] **Attitude.** Leave the propellers off and flight battery disconnected. Connect the Pixhawk by USB and use the camera end as forward. Support the motor plane level independently of the feet, with no cable pulling. Read numerical roll/pitch in QGC. Both should settle near zero and repeat after reboot. Nose up gives positive pitch, right side down gives positive roll, a clockwise turn from above increases heading through the 360° wrap. Check opposite motions too. If the frame is truly level but readings are consistently biased, inspect mounting, resolve sensor warnings, then run Level Horizon and repeat. Recalibrate affected sensors if moved or checks fail. Do not trim the radio to compensate.
- [ ] **Heading.** Away from steel and current-carrying leads, compare the actual nose to a reliable reference at four quarter turns. Check correct direction, approximate agreement, return to the initial heading and no large jumps. Investigate interference, module orientation and compass calibration if this fails. Do not copy the board rotation into the compass.
- [ ] **Radio.** On the transmitter and QGC, throttle alone moves CH3 while yaw CH4 stays centered. Full yaw travel maps correctly both ways with no early saturation. Confirm mode, kill and manual override indications. Verify the intended loss response and range for the test site with the vehicle disarmed. Use [[projects/drone/problems/H4-failsafe-and-range-checks-are-owed|H4]]. The previous close-range event is not evidence of a new outage.
- [ ] **Power.** Compare simultaneous pack voltage with an independent instrument and per-cell readings. Check disconnected current offset and an independently measured safe load. Resolve the earlier 13.10 V indications, repeated alarms, unstable readings or excessive sag before flight. Correct scaling only against known measurements. Historical charger photos cannot calibrate a different load.
- [ ] **Motor response.** Propellers remain off. With a clear bench and the frame secured, use QGC Actuators to verify physical corners and direction one at a time from above. M1 front right CCW, M2 rear left CCW, M3 front left CW, M4 rear right CW. Check consistent starts, stops and lack of roughness. Confirm the selected propulsion outputs correspond to the same physical motors. Disconnect power before touching the aircraft or checking prop handedness and fit. If yaw response or loaded symmetry remains suspect, use a guarded instrumented stand or qualified inspection. Never run a loaded propeller test on a desk or held aircraft.
- [ ] **Decision.** Require documented checks, resolved yaw and power concerns and a clear test area with people and pets outside it. Practice independent throttle and yaw control in simulation. Keep the next supervised manual check separate from automation. Abort on unintended rotation, tilt, drift or a warning. Review the new log before progressing.

## Separate acceptance tests for automated hover

- [ ] Keep [[projects/drone/problems/S16-one-button-test-reports-hover-before-reaching|S16]] open until the simulator rejects early Hold, false airborne flags, invalid or stale position, startup failure, no climb, saturation, estimator drift and missing lock. Stop progression on timeout. Log each outcome. A failed simulator start is an unrun scenario.
- [ ] For the nominal 2 m simulation only, test a continuous 2 s window within ±0.2 m, vertical speed below 0.2 m/s and horizontal speed below 0.25 m/s, limited tilt, bounded lateral drift and healthy control. Reset on violations. Score against simulator truth. These are initial test criteria.
- [ ] Validate local position, horizontal velocity and an independent height reference on the aircraft. Demonstrate stable controlled hover and review the log before physical automation. Require separate authorization for movement after detection. Never infer hover throttle from the brief climb.

## Evidence to leave for the next agent

Use a new dated folder for each session. Save parameter exports and diff, firmware and vehicle ID, level fixture photo, angle and heading readings, CH3/CH4 sweep, motor check table, simultaneous voltage readings, new ULogs and video. Record pass, fail or unrun per item with a file path. Preserve the original logs. Consult [[references/secondmanualflight-px4-mode-requirements|PX4 references]] before any calibration.
