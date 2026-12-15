---
title: PX4 flight mode and radio checks for SecondManualFlight
category: references
tags: [drone, px4]
sources:
  - "https://docs.px4.io/v1.18/en/config/flight_controller_orientation"
  - "https://docs.px4.io/v1.18/en/advanced_config/parameter_reference"
  - "https://docs.px4.io/v1.18/en/config/level_horizon_calibration"
  - "https://docs.px4.io/v1.18/en/config/compass"
  - "https://docs.px4.io/v1.18/en/config/actuators"
  - "https://docs.px4.io/v1.18/en/config/battery"
  - "https://docs.px4.io/v1.18/en/config/radio"
  - "https://docs.px4.io/v1.18/en/flight_modes_mc/takeoff"
  - "https://docs.px4.io/v1.18/en/flight_modes_mc/manual_stabilized"
  - "https://docs.px4.io/main/en/flight_modes_mc/takeoff"
  - "https://docs.px4.io/main/en/config/radio"
created: 2026-12-12T19:03:00Z
updated: 2026-12-12T19:22:00Z
summary: >-
  PX4 1.18 references for the board rotation, independent compass, radio, power, output tests and position requirements.
provenance:
  extracted: 0.95
  inferred: 0.05
  ambiguous: 0.0
base_confidence: 0.9
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# PX4 modes and radio checks

## Mounting checks

Read relevant sections of the following PX4 1.18 pages directly on 2026-12-12. These are partial readings for [[projects/drone/findings/finding-161-the-backward-pixhawk-used-yaw-180|the audit]] and [[projects/drone/plan/second-flight-checks|the checklist]].

- [Sensor orientation](https://docs.px4.io/v1.18/en/config/flight_controller_orientation) and [parameter definitions](https://docs.px4.io/v1.18/en/advanced_config/parameter_reference#SENS_BOARD_ROT) establish the aircraft coordinate frame, Yaw 180° value 4 and the internal sensor convention.
- [Level Horizon](https://docs.px4.io/v1.18/en/config/level_horizon_calibration) uses the level flight attitude. [Compass calibration](https://docs.px4.io/v1.18/en/config/compass) covers separate alignment and magnetic interference including USB.
- [Actuators](https://docs.px4.io/v1.18/en/config/actuators) requires propellers removed for output checks. [Power](https://docs.px4.io/v1.18/en/config/battery) uses independent measurements for sensor calibration.
- [Radio](https://docs.px4.io/v1.18/en/config/radio) and [Takeoff](https://docs.px4.io/v1.18/en/flight_modes_mc/takeoff) confirm the radio procedure and local position requirement for this firmware.

## Initial flight review

Reviewed the relevant sections directly in the three manufacturer documents on 2026-12-12. These are partial readings of the pages. The latter two use the main branch of the guide.

- [Stabilized](https://docs.px4.io/v1.18/en/flight_modes_mc/manual_stabilized) passes rescaled throttle to the allocator. The pilot must manage height.
- [Takeoff](https://docs.px4.io/main/en/flight_modes_mc/takeoff) requires valid local position. A mode selection alone says little about readiness.
- [Radio calibration](https://docs.px4.io/main/en/config/radio) describes the QGroundControl channel monitor and calibration procedure.

See [[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|finding 160]] and [[projects/drone/problems/S16-one-button-test-reports-hover-before-reaching|S16]].
