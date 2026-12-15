---
title: >-
  Finding 197: The motor axes were set to 10 degrees forward in PX4 on 13 December
category: projects
tags: [drone, finding, audit]
node: finding
id: 197
number: 197
status: recorded
sources:
  - "conversation"
created: 2026-12-15T15:49:53Z
updated: 2026-12-15T15:49:53Z
summary: >-
  The motor axes were set to 10 degrees forward in PX4 on 13 December
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 197: The motor axes were set to 10 degrees forward in PX4 on 13 December

*Moved here unchanged on 2026-12-15 from [[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|finding 160]], which had grown past one page. The times and files are as written then; nothing was measured again.*

## What was found

2026-12-13 18:56 EST — After the 10° axis update and Pixhawk reboot, QGC initially reported an incomplete parameter list. Refreshed and exported `data/flight-review-2026-12-12-1333/pixhawk-after-tilt10-post-reboot-2026-12-13.params`; all 1,207 parameters matched the immediately pre-reboot post-change export within absolute 1e-6 and relative 1e-7. Empty comparison `tilt10-post-reboot-diff.json`. This confirms persistence of the requested axes, not that the physical angle or direction is correct or flight safe. Rollback is prepared as `rollback-tilt10-2026-12-13.params` with the original eight axis values, or use full `pixhawk-before-tilt10-2026-12-13.params`; apply only deliberately, refresh and verify. No motor tests or additional calibration were performed.

2026-12-13 18:55 EST — Owner reconnected Pixhawk via USB and explicitly authorized the trial using the assumption that all motor axes tilt forward 10°. QGC heartbeat base_mode 29 had armed bit clear. Refreshed and saved the live 1,207-parameter `data/flight-review-2026-12-12-1333/pixhawk-before-tilt10-2026-12-13.params`. Prepared targeted `apply-tilt10-2026-12-13.params` and `rollback-tilt10-2026-12-13.params`, each with eight entries. QGC reviewed and applied the eight entries: CA_ROTOR0–3_AX 0→0.17364818; CA_ROTOR0–3_AZ −1→−0.9848077; AY remains 0. Export `pixhawk-after-tilt10-before-reboot-2026-12-13.params` and `tilt10-before-after-diff.json`: exactly eight differences across 1,207 parameters. SENS_BOARD_ROT and Level Horizon not changed. QGC reboot command issued; post-reboot reconnection and readback pending at this entry. User assumption of equal forward tilt remains a physical assumption, not independently verified. The change alters allocation, not centered-stick hover target, and has not been validated in flight. The prior yaw spin remains unexplained.

2026-12-13 17:40 EST — Owner authorized a trial of the assumed equal 10° forward motor axes, with fresh backup, verification, rollback and documentation. QGroundControl MAVLink Inspector displayed `Requires a connected vehicle` at the time of inspection, so no live backup, writes or reboot were performed. Existing latest known post-Level-Horizon snapshot `data/flight-review-2026-12-12-1333/pixhawk-after-level-post-reboot-2026-12-13.params` contains 1,207 parameters but was not confirmed to reflect current state. Await USB reconnection, then refresh and save a distinct live backup, verify disarmed and target identity, apply only the four rotor-axis vectors for the owner's explicitly stated common-forward assumption, save a distinct post-change snapshot and diff, reboot and verify. The simulation-tested illustrative body-FRD vector is (+0.173648, 0, −0.984808); physical direction has not been independently established by the agent. Level Horizon, board rotation, motor mapping and other settings are separate. The change does not command a compensating hover attitude and does not establish a fix for the earlier yaw spin.

2026-12-13 17:34 EST — Owner requested 10° simulation based on phone-on-motor-mount measurement. Generated an isolated QAV250 SDF with four rotor link poses pitched +10° and ran PX4/Gazebo in private network and PID namespaces, with the original project model and real Pixhawk untouched. Gazebo Sim 8 motor-model source applies thrust along the rotor link's rotated +Z axis: https://github.com/gazebosim/gz-sim/blob/gz-sim8/src/systems/multicopter_motor_model/MulticopterMotorModel.cc. This supports the intended modeled force direction, but no independent in-simulator vector measurement was obtained. Rotor angles, all-up mass, motor/prop thrust, and real frame geometry are assumptions; one motor mount was measured and other mounts are not yet verified. For identical simulated throttle 0.53 and positive yaw 0.45, analyzed the first 0.7 s of confirmed yaw input while NAV_STATE=15 Stabilized, using simulated ground truth. `baseline_530` (vertical simulated motors/vertical allocator): median height 4.53 m, horizontal speed 0.24 m/s, target/gyro yaw +28.50/+29.53 deg/s. `forward10_vertical_530` (10° simulated motors/vertical allocator): height 3.76 m, horizontal speed 5.35 m/s, +28.52/+29.74 deg/s. `forward10_tilt_530` (10° simulated motors and 10° allocator axes): height 3.52 m, horizontal speed 5.22 m/s, +28.05/+25.98 deg/s. Simulated pitch stayed near level in that interval. Single runs, differing starting trajectories, high speed, limited matched window and model assumptions preclude estimating actual drift, determining whether allocator changes improve flight, or diagnosing the real spin. Several trials later exceeded simulated 20 m geofence and changed modes; excluded those later portions. Trial used simulated force-arm only, never on hardware. Saved model generator `build_yaw_models.py`, isolated driver and launcher, ULogs `gazebo-yaw-{baseline_530,forward10_vertical_530,forward10_tilt_530}.ulg`, analyzer `analyze_tilt10.py`, JSON `gazebo-tilt10-comparison.json`. PX4 rotor-axis allocation changes mixer geometry; it does not by itself command the aircraft to pitch back for stationary hover with level-center Stabilized sticks. No Pixhawk parameters were edited. The previous 5° yaw tests were grounded, not hover tests.

## Record

The files are named in the text above.

## Leads to

[[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|finding 160]].
