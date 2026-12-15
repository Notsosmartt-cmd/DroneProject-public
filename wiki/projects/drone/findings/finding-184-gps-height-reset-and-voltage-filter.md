---
title: >-
  Finding 184: GPS height reset and voltage filter replay across ten logs
category: projects
tags: [drone, finding, audit]
node: finding
id: 184
number: 184
status: recorded
sources:
  - "data/flight-review-2026-12-13-2142/altitude/diagnostics.txt"
created: 2026-12-14T03:40:24Z
updated: 2026-12-14T03:42:42Z
summary: >-
  GPS height reset and voltage filter replay across ten logs
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-14
---

# Finding 184: GPS height reset and voltage filter replay across ten logs

## What was found

In [[projects/drone/findings/finding-182-thirdmanualflight-shows-a-throttle-reduction-before|Flight 13]], both EKFs set starting_gps_fusion and reset_hgt_to_gps (+3.70 and +3.78 s). Local down reset counter advanced at +3.74 s, after the +3.50 s impact. Reference altitude went from unavailable to +2.859 m and delta_z was −2.859 m. Adjacent z readings were −0.477 and −0.383 m, a 9 cm difference. No 2.86 m physical jump or barometer failure was observed. PX4 position control has reset handling.

All ten logs 8–17 had zero recorded barometer errors and no baro fault flag. Only 13 had a local z reset. Barometer calibration count changed 1 to 2 between 13 and 14, offset −576.17 to +1501.46 Pa, indicated altitude about −167 to +4 m. SENS_BAR_AUTOCAL was on. PX4 can save an offset on the ground after GNSS height fusion stabilizes. This is consistent with the change but the exact write was between logs. Pressure-derived altitude varied up to 4.59 m within a run, including motion and handling. Do not treat this span as altitude accuracy.

## Record

Power filter replay on the logged samples (~5 Hz) used alpha = dt/(tau+dt) per recording. Out of 18 readings above 12.7575 V, 13 remained with 0.05 s, 7 with 0.10 s and zero with 0.20 s. At 0.20 s the largest filtered-minus-recorded dip was 0.57 V. Faster ADC samples are missing. No proof of cell overcharge or proof of harmless noise. Do not raise limits or change the divider based on this replay.

See data/flight-review-2026-12-13-2142/altitude/ power.csv, pressure.csv, gps-event.txt, diagnostics.py and review.png. Firmware 935addf1d6, VehicleAirData.cpp, gnss_height_control.cpp, MulticopterPositionControl.cpp, analog_battery.cpp and AlphaFilter.hpp. [PX4 battery calibration](https://docs.px4.io/main/en/config/battery).

## Leads to

Keep current sensor calibration. Check voltage once against simultaneous independent pack voltage. If steady readings agree, investigate the loaded power path and transients before filtering. Use a stationary ground log through GNSS acquisition to verify stable height and reference changes. See [[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|Altitude simulation]].

Recorded 2026-12-13T22:42:42-05:00. No real aircraft writes.
