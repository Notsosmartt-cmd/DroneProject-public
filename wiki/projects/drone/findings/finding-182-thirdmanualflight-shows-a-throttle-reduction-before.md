---
title: >-
  Finding 182: ThirdManualFlight shows a throttle reduction before descent and forward specific force
category: projects
tags: [drone, finding, audit]
node: finding
id: 182
number: 182
status: recorded
sources:
  - "ThirdManualFlight.MOV"
  - "data/flight-review-2026-12-13-2142/report.html"
created: 2026-12-14T03:09:18Z
updated: 2026-12-14T03:42:42Z
summary: >-
  ThirdManualFlight shows a throttle reduction before descent and forward specific force
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-14
---

# Finding 182: ThirdManualFlight shows a throttle reduction before descent and forward specific force

## What was found

The clearest lift was log 13 at video 03:11–03:12.6. In Stabilized the throttle stick reached 54.8%, then 40% at +2.45 s and 37.2% at +2.64 s. Estimated climb rate went from +0.74 to negative by +2.8 s. The first impact at +3.50 s preceded kill at +4.80 s. The pilot reduced thrust before descent. Intent is unknown. Unlike [[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop]], throttle stayed above zero. There is no controlled evidence that calibration alone improved handling.

- In +2.1–3.4 s, measured roll stayed within 2°, yaw rate within 15°/s and torque was achievable. Motor requests ranged 0.27–0.61. No RPM feedback. Log 16 still shows opposite yaw near the floor at +6.24 s (+45 requested vs −106°/s actual). Floor contact confounds diagnosis.
- Mean body specific force atan2(mean X, −mean Z) was 11.1° forward during that interval. Nose peaked near 19° after a target near 11°. Forward acceleration reversed from −1.24 to +1.07 m/s² as the nose lowered. Pitch was centered during a second forward surge after contact. This supports the effect of forward mounts without proving all four angles or a defective motor.
- Upward velocity integration suggests ~0.35–0.37 m, approximate only. Bottom range invalid. Log 13 reported delta_z −2.86 m when GPS established the reference. Adjacent z samples differed by only 9 cm. See [[projects/drone/findings/finding-184-gps-height-reset-and-voltage-filter|reset audit]]. Log 16 heading reset after kill. No mode change or sampled failsafe in 12–17.

## Record

2026-12-13 EST, read-only MAVLink download after QGC connection stalled. Reopened QGC. No settings written. Source ThirdManualFlight.MOV and data/flight-review-2026-12-13-2142/ contain report.html, timeline.png, log_12.ulg through log_17.ulg, hashes, CSV and scripts. See download.txt for directory times, which run later than log starts. Use video seconds ≈ PX4 boot seconds + 25.45 (allow ~0.2 s). Six 650–2590 Hz audio decays and first impact cross-check. Video starts for logs 12–17 are 119.01, 189.11, 211.59, 248.43, 291.07 and 305.93 s. Use analysis.py then show.py, sync.py, plot.py, height.py and compare.py in the evidence directory with the flight_evidence venv. Ignore commands after kill. The original video was sampled at 4 fps, peak at 10 fps.

## Leads to

All 1,207 shared initial parameters checked against the post-reboot export. Rotor vectors remained (0.17365, 0, −0.98481), board rotation 4. Besides flight counters, CAL_BARO0_OFF changed between logs 13 and 14 and CAL_MAG0 offsets by 17. Cause unknown. Check static height stability and battery voltage against a simultaneous meter before altitude assistance. Logs 14/15 report overvoltage, 3S configured at 4.05 V charged per cell. No evidence of battery cutoff in 13. Avoid indoor retries, verify mount directions, investigate residual yaw away from floor contact and defer automatic launch.
Reviewed 2026-12-13T22:11:33.5779243-05:00

