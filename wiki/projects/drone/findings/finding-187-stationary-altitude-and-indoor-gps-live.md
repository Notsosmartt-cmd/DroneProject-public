---
title: >-
  Finding 187: Stationary altitude and indoor GPS live check
category: projects
tags: [drone, finding, audit]
node: finding
id: 187
number: 187
status: recorded
sources:
  - "conversation"
created: 2026-12-14T04:41:28Z
updated: 2026-12-14T04:41:28Z
summary: >-
  Stationary altitude and indoor GPS live check
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-14
---

# Finding 187: Stationary altitude and indoor GPS live check

## What was found

## Record

## Leads to

2026-12-13 approximately 23:40–23:41 EST. User requested stationary check. QGroundControl connected, disarmed and Not Ready. Initial GPS indicator 8 satellites HDOP 1.5, then 4 satellites HDOP 11.9 and VDOP 13.5 with 3D lock. Later 4 satellites with changing HDOP. Overall status showed GPS fix too low, no valid position estimate, no valid global position estimate and no manual control input. A prior message reported GPS horizontal position error too high. GPS_RAW_INT fix_type 3 and satellites_visible 4 at one snapshot. Indoor 3D lock alone does not establish estimator readiness. GPS acquisition transition was not observed because QGC already had a lock at start.

MAVLink Inspector ALTITUDE samples at boot timestamps 3041.99, 3045.89 and 3056.59 seconds reported local altitude 7.7076, 7.6959 and 7.7669 m respectively, a 0.071 m range across these three snapshots in 14.6 s. Monotonic/AMSL 13.8695, 13.9514, 13.8854 m. Terrain altitude and bottom clearance NaN. Values are referenced estimates, not measured distance above the table. No continuous record or observed GPS acquisition transition, so this is a brief stability check, not proof of in-flight altitude performance. QGC left in Fly view. No parameter or calibration changes.

For power module comparison use a multimeter or previously measured battery with the M4AC in standby, then promptly measure the same battery via QGC with battery connected to drone. M4AC uses both leads to automatically begin charging, so do not connect its main output while checking and do not connect the charger to the battery while the battery is connected to the drone. This sequential comparison is approximate. A simultaneous multimeter measurement is preferred for calibration. See [[projects/drone/findings/finding-186-voltage-filter-and-barometer-reference-applied|configuration record]].
