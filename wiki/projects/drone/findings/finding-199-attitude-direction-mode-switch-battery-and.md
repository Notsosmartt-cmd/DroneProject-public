---
title: >-
  Finding 199: Attitude direction, mode switch, battery and Level Horizon checks of 13 December
category: projects
tags: [drone, finding, audit]
node: finding
id: 199
number: 199
status: recorded
sources:
  - "conversation"
created: 2026-12-15T15:49:53Z
updated: 2026-12-15T15:49:53Z
summary: >-
  Attitude direction, mode switch, battery and Level Horizon checks of 13 December
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 199: Attitude direction, mode switch, battery and Level Horizon checks of 13 December

*Moved here unchanged on 2026-12-15 from [[projects/drone/findings/finding-181-phase-2-calibration-session-and-live|finding 181]], which had grown past one page. The times and files are as written then; nothing was measured again.*

## What was found

2026-12-13 — Started the post-calibration attitude-direction check. Live QGC ATTITUDE stream updated at 100 Hz. Resting baseline approximately roll −0.0375 rad (−2.1°), pitch −0.016 rad (−0.9°); the frame was not independently leveled and its position may differ from the earlier baseline. Nose-up response awaits the owner's movement. No Level Horizon calibration or parameter changes were performed.

2026-12-13 — Owner reported holding the camera/front end raised. Live ATTITUDE pitch was +0.5283 rad (+30.3°), up from the resting −0.9°. This passes the nose-up pitch direction check relative to the owner's identified front. It does not establish level accuracy or other axes.

2026-12-13 — Owner reported raising “the left side.” QGC ATTITUDE roll showed −0.4217 rad (−24.2°), pitch −0.0568 rad (−3.3°). The reference for “left” is not yet established. Aircraft-left raised should produce positive roll, while aircraft-right raised should produce negative roll. Resolve whether left meant observer-left or aircraft-left before passing or failing the test. No configuration changed.

2026-12-13 — Owner repeated the left-side-up test, describing it as the drone's left while facing the front. QGC roll was −0.4099 rad (−23.5°). That sign would be reversed if the raised side is aircraft-left, with the camera end forward. The wording can also mean standing in front facing the drone, so confirm the raised motor using the established motor-number diagram before changing settings. Roll test remains unresolved.

2026-12-13 — Owner clarified that motors 1 and 4 were raised. These are the aircraft-right motors. The −0.4099 rad (−23.5°) reading therefore matches the expected negative roll sign. Aircraft-right-up direction passes. The earlier left/right wording was from the observer's viewpoint. The opposite roll direction and level reference remain unchecked in this session. No orientation parameter changed.

2026-12-13 — Owner reported raising motors 2 and 3, aircraft-left side. QGC ATTITUDE roll was +0.3675 rad (+21.1°), matching the expected positive sign. Both roll directions and nose-up pitch direction now pass. These checks do not validate physical level, compass, motor thrust or flight readiness.

2026-12-13 — Owner requested deferring heading/compass checks until later or after further manual flights. QGC HEARTBEAT showed base_mode 81, with armed bit clear. Agent rebooted the Pixhawk through QGC. QGC initially reported an incomplete parameter list, then the agent requested Refresh and exported `data/flight-review-2026-12-12-1333/pixhawk-post-reboot-2026-12-13.params`. All 1,207 exported values matched the immediately pre-reboot `pixhawk-after-stick-check-2026-12-13.params` within absolute tolerance 0.000001 and relative tolerance 0.0000001. Diff `data/flight-review-2026-12-12-1333/post-reboot-diff-2026-12-13.json` is empty. This verifies the exported settings persisted, not sensor accuracy or readiness to fly. No heading calibration or other parameter changes were made.

2026-12-13 — QGC Flight Modes page shows channel 6 mapped to flight mode, with Stabilized selected in slot 1, Altitude in slot 4 and Position in slot 6. Emergency kill maps to channel 5. This is a configuration read, not a complete physical switch test. QGC battery panel showed no voltage (--- V); the pack's physical state and current charge are not established by that display. Requested the owner hold the mode switch at its middle position for a live check. No arm or output test performed.

2026-12-13 12:20 EST — Owner reports flight-mode switch at its middle position. QGC Flight Modes highlighted slot 4, Altitude, and showed channel 6 near center. This verifies requested switch selection, not actual active mode or in-flight performance. The other end remains to be checked. Propulsion battery was not required for this USB-powered selection check.

2026-12-13 — Owner moved the flight-mode switch to the other end. QGC highlighted slot 6, Position, with channel 6 high. Together with the earlier slot 1 Stabilized observation and middle slot 4 Altitude, the requested selections have been observed on the setup page. The actual active mode can be denied or changed by PX4 when navigation prerequisites are unavailable.

2026-12-13 — Owner returned the mode switch to Stabilized and engaged the kill switch. QGC Flight Modes highlighted slot 1 Stabilized and the Emergency Kill channel 5 label, with channel 5 high. This verifies the QGC switch indication while disarmed; motors-off response while armed was not tested. No switch calibration or parameters changed. The owner asked to prioritize the control and positioning investigation.

2026-12-13 about 12:40–12:42 EST — Owner reported the charger estimated above 90% and connected the pack. Before a reboot QGC displayed 25%, 12.28 V and 1,350 mAh consumed. MAVLink BATTERY_STATUS showed 12.271–12.323 V, current 0–0.04 A at observed instants and consumed 1,351 mAh. The Pixhawk had been USB-powered before battery connection. Agent rebooted the disarmed vehicle while the battery remained connected. QGC then displayed 100%, 12.28 V and 0 mAh consumed. This supports an accumulated-estimate artifact as the explanation for the disparity, not proof of why the counter accumulated or of actual pack capacity. Configured capacity 1800 mAh, full cell voltage 4.05 V, empty 3.60 V, three cells. QGC's 100% is not proof of fully charged cells. Charger cell values for this measurement and voltage calibration comparison are still needed. No battery parameters changed. QGC briefly reported an incomplete parameter list following reboot, and its configuration summary subsequently reappeared.

2026-12-13 — Owner says they normally charge at 1 A with a 4.20 V-per-cell target and asked to use the existing photographs. The December 11 charger photograph in [[projects/drone/findings/finding-127-first-flight-battery-telemetry-showed-voltage|finding 127]] shows 4.117, 4.118 and 4.119 V, totaling 12.354 V at 92% estimated. This is 0.074 V above the December 13 QGC 12.28 V reading, about 0.6% of the historical total. Different times and loading prevent interpreting the difference as sensor error or current cell balance. A 4.20 V charger target does not by itself establish the pack reached that voltage.

2026-12-13 — Follow-up while connected after restart: QGC displayed 100%, 12.25 V and 6 mAh consumed. This is an observed estimate only; current sensing and cell balance remain independently unverified. No motor test or parameter change occurred. Aircraft was shown Not Ready with kill engaged earlier; do not treat charge display as flight clearance.

2026-12-13 13:18 EST — Owner reports the propellers and motors feel fine and the Pixhawk and battery mounts are good following inspection. This is the owner's physical assessment; the agent did not inspect the aircraft, measure balance or verify thrust. No new calibration, motor test or parameter change was made. The earlier unexplained yaw/spin and motor-output saturation remain unresolved; see the flight analysis. Heading calibration remains deferred at the owner's request.

2026-12-13 15:10 EST — Opened QGC Analyze > MAVLink Inspector > ATTITUDE; live message rate approximately 96 Hz. Initial roll −0.00177 rad (−0.10°), pitch −0.0590 rad (−3.38°); physical aircraft level was not established, so these are not calibration errors. QGC showed connected, Not Ready, battery 11.35 V / 39% at an earlier observed instant; charge estimate and voltage accuracy remain unverified. No calibration or parameter changes made. Independent leveling and subsequent readings are pending.

2026-12-13 16:21 EST — Owner reports drone level and stationary. Live QGC MAVLink Inspector ATTITUDE at 100 Hz showed roll +0.004030 rad (+0.23°) and pitch −0.057720 rad (−3.31°). The owner's method and exact frame reference were not specified. The pitch discrepancy is potentially meaningful if the motor plane was independently leveled, but this single reading does not establish its cause. No Level Horizon calibration, parameter changes or reboot were performed.

2026-12-13 16:24 EST — Owner reports using a phone level on the drone frame and requests Level Horizon setup. QGC Sensors > Level Horizon confirmation dialog is open, instructing the operator to place the vehicle in its level flight position and leave it still. OK has not been pressed; no calibration or parameter change has been made. Existing pre-calibration backup: `data/flight-review-2026-12-12-1333/pixhawk-post-reboot-2026-12-13.params`; current correspondence to that snapshot has not been reverified. PX4 procedure: https://docs.px4.io/main/en/config/level_horizon_calibration.

2026-12-13 16:24 EST — Owner reports completing Level Horizon with the frame checked using a phone level. At follow-up QGC showed `[cal] calibration started: 2 level` and `[cal] calibration done: level`; the exact completion second was not observed. Live QGC ATTITUDE at approximately 96 Hz then showed roll +0.0002445 rad (+0.014°) and pitch +0.0003838 rad (+0.022°), compared with the earlier owner-reported level reading +0.23° roll and −3.31° pitch. These are individual readings, not a quantified accuracy or in-flight test. No full post-calibration parameter export, parameter diff or reboot persistence verification has been performed. Board yaw orientation was not changed by the agent. Earlier unexplained yaw saturation remains unresolved.

2026-12-13 16:27 EST — Refreshed QGC parameters and exported `data/flight-review-2026-12-12-1333/pixhawk-after-level-before-reboot-2026-12-13.params`. HEARTBEAT base_mode 81 confirmed the armed bit clear before QGC Tools > Reboot Vehicle. QGC initially reported an incomplete parameter list after reconnection; refreshed it and exported `data/flight-review-2026-12-12-1333/pixhawk-after-level-post-reboot-2026-12-13.params`. Each export and the earlier `pixhawk-post-reboot-2026-12-13.params` contain 1,207 parameter names. Comparing the earlier snapshot with the post-level pre-reboot export found two differences: SENS_BOARD_X_OFF 0.06637687→0.3665585 and SENS_BOARD_Y_OFF 2.6264675→−0.5059833. There were no differences between the pre- and post-reboot exports with absolute tolerance 1e-6 and relative tolerance 1e-7. Comparison: `data/flight-review-2026-12-12-1333/level-horizon-parameter-comparison-2026-12-13.json`. Live ATTITUDE after reboot, at ~96 Hz and boot time 40 s, showed roll −0.004684 rad (−0.27°), pitch −0.002638 rad (−0.15°); physical position assumed unchanged, not independently rechecked by agent. This supports persistence of the level adjustment, not in-flight performance. No other configuration change or motor test was performed. Opposite yaw and output saturation from flight log 8 remain unexplained; compass check remains deferred.

## Record

The files are named in the text above.

## Leads to

[[projects/drone/findings/finding-181-phase-2-calibration-session-and-live|finding 181]].
