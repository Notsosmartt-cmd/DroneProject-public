---
title: >-
  Finding 124: PX4 flies the follow on a vision velocity with GPS off if the velocity is fast and fresh
category: projects
tags: [drone, finding, audit]
node: finding
id: 124
number: 124
status: recorded
sources:
  - "conversation"
created: 2026-12-11T16:24:48Z
updated: 2026-12-11T16:24:48Z
summary: >-
  PX4 flies the follow on a vision velocity with GPS off, not yet reliably
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 124: PX4 flies the follow on a vision velocity with GPS off if the velocity is fast and fresh

*2026-12-11 10:33-11:24, ground-flow test 6, first step ([[projects/drone/plan/ground-flow-velocity-proposal|the proposal]], problem F9). The 2.5 m follow (adopted stack, the config's limits, the barometer drift on), GPS fusion switched off 10 s after arming (`EKF2_GPS_CTRL` 0). In its place PX4 was fed the drone's true velocity with ground-flow's measured error (0.03 m/s noise) as MAVLink ODOMETRY, fused with `EKF2_EV_CTRL` 4 (`tools/ground_flow/ev_velocity_bridge.py`). This stands in for the estimator before it is built into the node.*

## What was found

| set | runs | result |
|---|---|---|
| GPS off, nothing in its place (`nogps_follow`) | 3 | none reached Offboard: PX4 fell to "blind land" |
| GPS off, vision velocity (`ev_follow`, round gf6e) | 3 | one lasted the 100 s (in band 55%, nearest 1.0 m); one stopped at 30 s after closing to 0.7 m and losing the wearer from the picture; one stopped 1.5 s after engaging (the wearer lost) |
| for comparison, GPS on with the same drift (R022 `nogps_one`, R025) | 2-3 | every run lasted, in band 77-81% |

1. **PX4 fuses the velocity and keeps a valid position on it alone:** 5 s after GPS was switched off its estimator reported vision velocity in use, horizontal position and velocity valid, no dead reckoning.
2. **The follow is worse than with GPS:** in band 55% against 77-81%, and two of three runs lost the wearer. Not yet known whether that comes from the velocity's noise, from position drift (PX4 now integrates velocity for position), or from the slow height drift; three runs are too few.
3. Four faults in my own setup cost three reruns: the bridge was started under `python3 -I` (no `pymavlink`), then sent MAVLink 1 (no ODOMETRY), then used the node's MAVLink port (PX4 locks a link onto its first sender; now port 18570); and a run-time "GPS off" was kept by PX4 into the next start (the chain now pins `EKF2_GPS_CTRL` and `EKF2_EV_CTRL` at every start).

## Five runs each (round gf6g, 11:25-11:52)

| velocity fed to PX4 | runs lasting the 100 s | time under 1.8 m / over 3.2 m |
|---|---|---|
| perfect (noise 0), 10 a second from a 0.1 s difference | 4 of 5 | 5-6% / 24-47% |
| ground-flow's error (0.03 m/s) | 2 of 5 | 4-6% / 32-49% |
| GPS on, for comparison (R024, R025) | 3 of 3 | 5-7% / about 14% |

The noise costs runs; but even a perfect velocity trails the wearer twice as often as GPS does. Next: the velocity sent 30 a second from one frame's difference, to see whether the bridge's lag (about 50 ms of averaging, 10 updates a second) is the cause.

## The velocity's rate and freshness decide it (round gf6h, 11:53-12:24)

| velocity fed to PX4 | runs lasting the 100 s | over 3.2 m |
|---|---|---|
| perfect, 10 a second from a 0.1 s difference (gf6g) | 4 of 5 | 24-47% |
| **perfect, 30 a second from one frame's difference** | **5 of 5** | **13-25%** |
| ground-flow's error, 10 a second (gf6g) | 2 of 5 | 32-49% |
| **ground-flow's error, 30 a second** | **4 of 5** (one lost at the start) | **15-24%** |
| GPS on (R024, R025) | 3 of 3 | about 14% |

With the velocity sent 30 times a second from the latest frame pair, PX4 with GPS off flies the follow nearly as well as with GPS, noise included. So the estimator must report a fresh velocity every frame, not one centred 0.15 s back as a 0.3 s chained span gives (finding 120); and test 1 wants the long span against turn errors. The way through both: track over the long span, but report the velocity at its newest end (the slope of the fitted track at the last frame), with the gyro's turn removed frame by frame.

## Record

- `tools/audit/results/2026-12-10/chain_gf6e/` (and the failed `chain_gf6*` attempts); WSL `~/node_logs/chain_20261210_gf6e/`, the run folder's `estimator_after.txt` (PX4's estimator flags), `ev_bridge.csv` (what was sent).

## Leads to

More runs with the bridge (5 per case), reading where the follow loses the band (position drift against the person, or the velocity's noise), and the same with the noise at 0 to separate the two; then the estimator in the node in the bridge's place. [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].
