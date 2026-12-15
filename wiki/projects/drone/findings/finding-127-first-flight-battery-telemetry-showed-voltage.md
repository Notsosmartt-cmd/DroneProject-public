---
title: >-
  Finding 127: First flight battery telemetry showed voltage spikes
category: projects
tags: [drone, finding, audit]
node: finding
id: 127
number: 127
status: recorded
sources:
  - "conversation"
created: 2026-12-11T18:12:46Z
updated: 2026-12-11T18:12:46Z
summary: >-
  First flight battery telemetry showed voltage spikes
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---


# Finding 127: First flight battery telemetry showed voltage spikes

## What was found

In the longer December 11 ULog, the Pixhawk reported 10.83–13.12 V, up to 11.64 A and about 59 mAh increase in its discharged-charge estimate during the 42.60 s log. The values are sampled power-module estimates, not independent voltage, current, per-cell, capacity or thrust measurements. Four over-voltage messages occurred during the attempt; no active vehicle failsafe was reported in its vehicle status. The short ULog reported about 11.18–12.78 V.

During the later powered, disarmed table check, QGroundControl displayed 12.39 V, 58%, charge state OK and 754 mAh consumed. That cumulative display cannot be attributed to the flight and must not be confused with the logged 59 mAh change. Earlier construction notes record a 12.506 V charger reference followed by a PM02 voltage-divider adjustment; that earlier check was not a simultaneous verification of the flight readings. The flight's voltage excursions could include sensor noise, calibration issues or actual electrical effects; their cause is not established. The owner has a ToolkitRC charger that can report individual cell voltage.

The owner's charger photographs show a ToolkitRC M4AC in standby with the balance lead attached, three cells at 4.117/4.118/4.119 V (12.354 V sum, 0.002 V maximum spread), and an estimated 92%. The first photograph reads 4.117/4.117/4.119 V, an adjacent snapshot 0.001 V different on cell 2. The display showed 0.00 A and 0 mAh; the main XT60 lead was unplugged, so the large 0.09 V output display is not the pack voltage. The label photograph shows 1800 mAh. Attachment timestamps are December 11; actual capture time is not confirmed. Original photographs are preserved at [2026-12-11_battery-charger-standby.jpg](../build-photos/2026-12-11_battery-charger-standby.jpg), [2026-12-11_battery-label-and-connections.jpg](../build-photos/2026-12-11_battery-label-and-connections.jpg), and [2026-12-11_battery-cell-voltages.jpg](../build-photos/2026-12-11_battery-cell-voltages.jpg). Their file hashes match the supplied originals.

The 12.354 V cell sum is approximately 0.036 V below a separately observed QGC 12.39 V reading; the times and loading were not identical. This supports approximate resting voltage agreement and close balance at that earlier moment, but is not a simultaneous calibration test and does not measure cell performance under load, ESC ratings or thrust. It cannot establish current charge, since charge and power state may have changed. The later connected QGC reading was 11.489 V and about 50% estimated; no simultaneous cell reading was taken. Do not change voltage calibration or attribute the flight problem to the battery based on these comparisons alone. ^[inferred]

## Record

- `G:/DroneProject/data/first-flight-review/log_6_2026-12-11-12-45-30.ulg` and `log_7_2026-12-11-12-46-18.ulg`.
- `G:/DroneProject/data/first-flight-review/flight-data.png`, `long-attempt-sampled.csv`, `report.md`.
- Prior calibration: [[projects/drone/drone-build-tracker|build tracker]], December 7 power-module notes.

## Leads to

The existing charger photos already provide an earlier cell-balance and approximate resting-voltage check; do not request the same information again as though it were missing. If a current preflight cell reading or a precise voltage calibration is later needed, use a fresh same-pack reading at the relevant time and comparable load. The prior photos are sufficient for the historical review. The disconnected-state current and consumption counter have since proved unreliable; a current-sensor calibration would require an independent reference under known load. Avoid treating a percentage estimate or the brief spikes as a diagnosis. [[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]].
