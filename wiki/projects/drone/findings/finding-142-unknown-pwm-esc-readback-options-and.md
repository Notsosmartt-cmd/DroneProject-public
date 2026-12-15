---
title: >-
  Finding 142: Unknown PWM ESC readback options and rating limits
category: projects
tags: [drone, finding, audit]
node: finding
id: 142
number: 142
status: recorded
sources:
  - "conversation"
created: 2026-12-12T03:27:33Z
updated: 2026-12-12T03:27:33Z
summary: >-
  Unknown PWM ESC readback options and rating limits
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 142: Unknown PWM ESC readback options and rating limits

## What was found

PX4's PWM calibration sends a high/low sequence but has no response from a conventional PWM ESC confirming that it accepted or stored endpoints. Its completion message reports the flight controller's sequence, not ESC memory. The user heard unspecified beeps and QGroundControl reported completion; the motors then all started at the first actuator-test notch. This does not establish ESC firmware identity, ratings, stored endpoints, or acceptance. PX4 explicitly documents success messages despite failed or unsupported calibration: https://docs.px4.io/v1.18/en/advanced_config/esc_calibration.

Ordinary PWM flight commands use a control pulse rather than a status query. Some ESCs can communicate using a separate programming protocol over the signal wire, via compatible firmware and a passthrough or adapter; PWM alone does not rule out such a bootloader. Current PX4 main documentation describes `esc_4way` for certain AM32, Bluejay and BLHeli_S devices on supported boards/outputs, checkable with `esc_4way status`: https://docs.px4.io/main/en/peripherals/esc_configuration_4way. The actual Pixhawk's first-flight ULog records PX4 commit `935addf1d6bec6e955b155494a52e7eb4b750eb3`; the matching local checkout lacks `src/drivers/esc_4way` and `boards/px4/fmu-v6c/default.px4board` lacks its config entry. This strongly suggests the installed build cannot provide that newer passthrough; an actual shell `esc_4way status` would be a separate read-only confirmation. No configurator or firmware was changed in this research. ^[inferred]

Configurator identification depends on ESC firmware and bootloader, compatible host/passthrough, wiring and powered ESCs. A no-response result cannot alone identify or condemn an ESC. Vendor discussion of 8-bit BLHeli_S detection: https://speedybee.zendesk.com/hc/en-us/articles/9112944393627-How-to-confirm-if-a-BLHeli-S-Bluejay-ESC-can-be-recognized-properly. ArduPilot has another firmware-specific passthrough path: https://ardupilot.org/copter/docs/common-blheli32-passthru.html. Older SimonK examples can have different programming interfaces; do not infer this aircraft's firmware from age. Similar products exist but are unconfirmed: [[references/drone-qav250-esc-identification-and-calibration|ESC research]]. Do not flash or guess a firmware target; a mismatch can disable an ESC: https://oscarliang.com/bluejay-blheli-s/.

The operational signal range is not a current or battery-cell rating: the first-flight configuration uses PWM outputs AUX1–4 at 400 Hz, disarmed 1000 µs, running minimum 1100 µs and maximum 1900 µs. PX4 calibration sequence uses 2000/1000 µs. A meter or scope on the flight-controller output verifies pulses; it does not read ESC endpoints. A separate optical tachometer can compare prop-free motor response at matched commands, but cannot establish loaded thrust, ESC maximum current or endpoint memory. A proper protected thrust test with independently measured current can characterize a known motor/prop/ESC combination, not prove an unknown ESC's safe continuous rating. The Pixhawk battery monitor reports total pack current and had false USB-only current; it is not per-ESC telemetry or a trustworthy rating meter. Wattmeter placement: https://cdn.sparkfun.com/assets/parts/1/2/3/0/7/wu100v2_user_manual.pdf.

Other users report different beep sequences and receiver or configurator calibration procedures, but beep meaning is firmware-specific; a casual report of beeps is not proof of stored calibration. Example: https://oscarliang.com/how-to-calibrate-esc/; SimonK boot and beep behavior example, not identification: https://github.com/3drobotics/solo-esc-simonk. Physical chip markings, trusted seller documentation or read-only identification through a known-compatible adapter are stronger identity evidence. Disassembly, rewiring, uploading alternate autopilot firmware and flashing ESCs are not necessary merely to complete the research and have not been done.

## Record

- Matching source: WSL `~/PX4-Autopilot`, commit above; target `boards/px4/fmu-v6c/default.px4board` checked for `CONFIG_DRIVERS_ESC_4WAY`; no entry or driver source.
- Actual aircraft parameter snapshot: `data/first-flight-review/pixhawk-refreshed-2026-12-11.params`.
- User's photos: `wiki/projects/drone/build-photos/2026-11-21_184305_pdb-underside-esc-labels.jpg` and related construction photos.
- Related physical problem: [[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]].

## Leads to

[[references/drone-qav250-esc-identification-and-calibration|QAV250 ESC identification and calibration evidence]] · [[projects/drone/findings/finding-126-first-flight-motor-commands-and-yaw|first-flight motor output]].

2026-12-14. Read-only ESC telemetry audit of logs 23, 30, 32 and 34 using data/flight-review-2026-12-14/esc_readonly_audit.py. All have firmware 935addf1d6, PWM_AUX_TIM0 and TIM1 400, DSHOT_TEL_CFG 0, no ESC status or RPM topic in recorded ULogs. Absence of topic alone cannot establish device capabilities or even prove a topic was not published, since logging configuration controls collection. Prior source audit suggests esc_4way is unavailable in this installed build, live shell not checked this turn. No motors tested, no protocol or parameters changed. PX4 v1.18 DShot guide specifies bidirectional telemetry requires capable ESC firmware and flight controller timers/processor. https://docs.px4.io/v1.18/en/peripherals/dshot
