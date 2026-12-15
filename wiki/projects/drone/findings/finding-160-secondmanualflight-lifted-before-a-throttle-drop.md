---
title: >-
  Finding 160: SecondManualFlight lifted before a throttle drop and impact
category: projects
tags: [drone, finding, audit]
node: finding
id: 160
number: 160
status: recorded
sources:
  - "conversation"
  - "data/flight-review-2026-12-12-1333/report.html"
  - "data/flight-review-2026-12-12-1333/mount_audit.json"
when: 2026-12-12
created: 2026-12-12T19:01:21Z
updated: 2026-12-12T19:22:00Z
summary: >-
  Log 11 records a throttle reduction before impact. Log 8 shows opposite yaw and saturation. The replay, audit and next-flight checklist distinguish the two problems.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 160: SecondManualFlight lifted before a throttle drop and impact

## What was found

Four Stabilized runs. Log 8 spun opposite the requested yaw while M2 was at maximum and M4 at minimum. In movie seconds 30.89–37.89 the controller could meet torque demand in 0 of 35 allocation samples. The high M2 command also occurred in [[projects/drone/findings/finding-126-first-flight-motor-commands-and-yaw|the first review]]. Floor contact confounds diagnosis. Logs 9 and 10 reached 27.5% and 32% sampled throttle with no sustained climb.

Log 11 visibly lifted around 116.2–116.4 s. From 116.23–116.81 s, throttle samples were 52–57%, motor request medians 48/55/60/57%. At 116.92–117.26 s the collective command fell to the configured 8% minimum and the sampled throttle reached zero. Raw CH3 also reached its low endpoint. The recovery request peaked 45 ms before the 16 g shock at 117.49 s. The drone rolled over. Kill followed at 118.54 s. No preceding RC loss or failsafe was recorded. Input explains the descent with high confidence. Intent and motor health remain unknown.

Short double integration suggests roughly half a meter of rise. No steady hover or reliable mass or center of gravity can be derived. Local XY, horizontal speed validity and bottom range validity remained false. Estimated altitude drifted even on the floor. Do not reuse the climb percentage as hover thrust.

## Record

Measured 2026-12-12. See `data/flight-review-2026-12-12-1333/report.html` for synchronized playback, individual attempts, uncertainty and recommendations. `frames.py` used all 8,845 movie presentation times and frame differences, then selected images for direct review. `analysis.py` aligned the 117.4875 s audio transient to the main acceleration peak and propagated the boot-clock offset to all four logs. Each 50 ms tone window centered within 0.01 s of the corresponding arm time. Allow about 0.1 s between video and log observations. Reuse `sync.csv` and `aligned.csv` at native sample times. Related method in [[projects/drone/findings/finding-141-reusable-flight-evidence-timeline-and-vision|finding 141]].

## Motor photographs and sensitivity calculation

- [[projects/drone/findings/finding-197-the-motor-axes-were-set-to|finding 197]]: the 10 degree measurement on a motor mount, its simulation, and the eight PX4 settings changed and read back (2026-12-13, 17:34 to 18:56 EST).
- [[projects/drone/findings/finding-198-yaw-checks-of-13-december-motor|finding 198]]: the earlier entries of that day: motor mounts and photographs, the samples looked at again, three simulated yaw cases.

## Leads to

2026-12-13 16:30 EST — Ran the offline `mount_audit.py` against `pixhawk-after-level-post-reboot-2026-12-13.params` and saved `yaw-audit-current-2026-12-13.json`. All eight checks of the logged configuration passed against the documented motor geometry and construction mapping. The current selected parameters differ from log 8 only in RC4 endpoints and trim, and board X/Y level offsets; mapping, rotor torque signs and output assignment do not differ. This comparison tests stored configuration against documentation, not physical motor direction, prop thrust, or correctness of the documentation itself.

Independently summarized native samples for movie 30.89–37.89 s in `yaw-event-summary-2026-12-13.json`: median yaw-rate request +118.88°/s versus gyro Z −203.36°/s, motor 2 median command 100%, motor 4 0%, and all 35 allocator samples reported torque not achieved. These are controller commands and estimated states, not measured motor thrust or physical proof of floor clearance. Ground-contact and landed estimator flags were false in all seven sampled flags, but cannot rule out actual intermittent floor contact. Ground friction, insufficient or asymmetric thrust, and physical/configuration faults remain possible; this result identifies neither a failed ESC nor a specific motor as root cause. No new simulated yaw scenario or physical test was run. Low-speed prop-off motor checks and ESC calibration were completed previously; repeat only if a specific new discrepancy warrants it. Do not transfer simulation values to the real aircraft.

[[projects/drone/findings/finding-161-the-backward-pixhawk-used-yaw-180|Mounting and compass audit]] · [[projects/drone/plan/second-flight-checks|Checks and software tests before the next flight]]

[[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]] remains unresolved. Check impact damage, CH4 neutrality during CH3 movement and RC calibration (CH4 max 1784, observed 2005), yaw direction, loaded motor symmetry and overvoltage alerts. The props-off checks do not establish thrust. [[projects/drone/problems/S16-one-button-test-reports-hover-before-reaching|S16]] covers simulated readiness. No hardware settings changed.
