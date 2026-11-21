---
title: >-
  Flight firmware and companion-computer control
category: concepts
tags: [drone, ardupilot, px4, betaflight, mavlink]
sources:
  - conversation:2026-11-11
  - https://ardupilot.org/copter/docs/common-autopilots.html
  - https://ardupilot.org/dev/docs/copter-commands-in-guided-mode.html
  - https://docs.px4.io/main/en/ros2/offboard_control.html
created: 2026-11-11T00:00:00Z
updated: 2026-11-11T00:00:00Z
summary: >-
  How Betaflight, INAV, ArduPilot and PX4 differ for a build where a Raspberry Pi commands the aircraft, which small boards run ArduPilot, and the setup tools a beginner needs.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.75
lifecycle: draft
lifecycle_changed: 2026-11-11
---

# Flight firmware and companion-computer control

> Source: ArduPilot and PX4 documentation, the Betaflight and INAV wikis and forum threads, read 2026-11-11. The ArduPilot hardware list was also read from a saved copy of the page.

The flight controller runs the firmware that stabilizes the aircraft. In the owner's design a Raspberry Pi (the companion computer) runs the detector and your C++ code, and sends the flight controller high-level commands over MAVLink. The firmware decides what commands it will accept.

## The four firmwares

| Firmware | Built for | Can a Pi command it? | Fit for this build |
|---|---|---|---|
| **Betaflight** | Acro freestyle and racing | Only by overriding RC channels over MSP (MSP_SET_RAW_RC at 25-50 Hz). No position, velocity or waypoint commands. Its MAVLink is telemetry only (GitHub issue) | Poor. Your code would imitate stick inputs with no onboard navigation to command |
| **INAV** | Fixed-wing and GPS multirotor with missions | MSP RC override. Its MAVLink is a partial subset and sources disagree on how much it accepts | Verify before committing (unverified) |
| **ArduPilot Copter** | General multirotors, with Guided mode | Guided mode accepts position, global-position and attitude targets (SET_POSITION_TARGET_LOCAL_NED, SET_ATTITUDE_TARGET) | Best fit; also has its own simulator |
| **PX4** | Research and professional multirotors | Offboard mode takes setpoints. The ROS 2 example streams at about 10 Hz. MAVSDK has C++ offboard velocity examples | Good fit; the standard X500 platform has a PX4 simulation model |

## How the Pi talks to ArduPilot
- Wire the flight controller's TELEM2 (or a free serial port) to a Pi UART. Use MAVLink 2 at 921600 baud, with mavlink-router or MAVProxy.
- Do not power the Pi from the telemetry port.
- In Guided mode the vehicle stops following a command after about 3 seconds without a new one, so re-send about once a second. GUIDED_NOGPS accepts attitude targets only.

## How the Pi talks to PX4
- Offboard mode needs a steady setpoint stream before and during the mode.
- PX4's own docs warn that offboard control is dangerous, so keep a way to take back manual control.

## Which small boards run ArduPilot Copter
From the ArduPilot hardware list:
- **SpeedyBee F405 V3/V4:** listed. No built-in compass, and only SERIAL3 is free for a user device.
- **Matek H743 Wing/Mini/Slim/WLite** and the **Matek F405 TE family:** listed.
- **Holybro Kakute H7 V1/V2:** listed. PX4 also supports them.
- **Holybro Kakute H7 Mini and Matek F405-SE:** discontinued, "not recommended for new projects".
- **Holybro Pixhawk 6C / 6C Mini:** listed under open hardware.
- Because of flash limits most F4-based boards lack some features.
- An ArduPilot forum thread (March 2024) suggests zero-solder Pixhawk-style boards from Holybro, CubePilot and others for beginners. Most FPV-style boards need soldering, but no source confirms this (unverified).

## Tools a beginner needs
- **Mission Planner:** Windows only; ArduPilot's docs use it for setup and tuning.
- **QGroundControl:** cross-platform, supports ArduPilot and PX4; its log viewer opens .bin, .ulg and .tlog files.
- **Log viewers:** ArduPilot's UAV LogViewer and PX4 Flight Review. In a first read, check vibration, battery and altitude.
- **Betaflight Configurator and Blackbox Explorer:** only on the Betaflight path.
- **Learn first:** sensor calibration, flight modes, failsafes, arming, reading a log and basic tuning. ArduPilot's "First Flight" and "Initial Tuning Flight" pages cover these.

## Related
- [[concepts/drone-categories-and-fpv-basics]]
- [[references/drone-onboard-ai-and-companion-computers]]
- [[references/drone-parts-and-no-solder-assembly]]
- [[projects/drone/drone-project-overview]]

## Sources
- [ArduPilot: choosing an autopilot](https://ardupilot.org/copter/docs/common-autopilots.html)
- [ArduPilot: SpeedyBee F4 V3/V4](https://ardupilot.org/copter/docs/common-speedybeef4-v3.html)
- [ArduPilot: Matek H743 family](https://ardupilot.org/copter/docs/common-matekh743-wing.html)
- [ArduPilot: Raspberry Pi via MAVLink](https://ardupilot.org/dev/docs/raspberry-pi-via-mavlink.html)
- [ArduPilot: Copter commands in Guided mode](https://ardupilot.org/dev/docs/copter-commands-in-guided-mode.html)
- [ArduPilot: SITL simulator](https://ardupilot.org/dev/docs/sitl-simulator-software-in-the-loop.html)
- [PX4: ROS 2 offboard control](https://docs.px4.io/main/en/ros2/offboard_control.html)
- [PX4: Kakute H7](https://docs.px4.io/main/en/flight_controller/kakuteh7)
- [MAVSDK C++ examples](https://mavsdk.mavlink.io/main/en/cpp/examples)
- [Betaflight: MSP companion computer control](https://betaflight.com/docs/wiki/guides/current/MSP-Companion-Computer-Control)
- [INAV: remote management, control and telemetry](https://github.com/iNavFlight/inav/wiki/INAV-Remote-Management,-Control-and-Telemetry)
- [QGroundControl log viewer](https://docs.qgroundcontrol.com/master/en/qgc-user-guide/analyze_view/log_viewer.html)
- [ArduPilot forum: hardware to avoid](https://discuss.ardupilot.org/t/hardware-to-avoid-when-building-your-first-multirotor/114014)
