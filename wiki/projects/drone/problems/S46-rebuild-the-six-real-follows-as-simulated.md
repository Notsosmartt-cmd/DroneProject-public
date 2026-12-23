---
title: >-
  S46: Rebuild the six real follows as simulated flights, and make both simulators pass them as an exam
category: projects
tags: [drone, problem, simulator]
node: problem
id: S46
area: simulator
status: open
track: software
sources:
  - "conversation"
created: 2026-12-22T00:35:23Z
updated: 2026-12-22T00:35:23Z
summary: >-
  Rebuild the six real follows as simulated flights, and make both simulators pass them as an exam
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-22
---

# S46: Rebuild the six real follows as simulated flights, and make both simulators pass them as an exam

## Problem and evidence

The owner asked on 2026-12-21 that every real follow be rebuilt here as a simulated flight. This page is the hand-off to the simulation session.

**Why.** A simulator's verdict on a change counts only if it first reproduces the real flights. The fast simulator did not reproduce flight 40, the owner's best follow ([[projects/drone/problems/S45-the-fast-simulator-does-not-reproduce-flight|S45]]): it gave 3.22 m, 1.40 m up and 40% held, against 4.44 m, 1.85 m and 97% on the drone. So its verdict on "flight 1's geometry on the corrected code" (3.2 m at 1.8 m up against 4 m) cannot yet be trusted. The simulated walks are also easier than the real ones ([[projects/drone/problems/S41-the-simulated-walks-never-go-faster-than|S41]], [[projects/drone/problems/S42-the-simulated-second-person-stands-still-4|S42]], [[projects/drone/problems/S43-neither-simulator-slows-the-picture-rate-with|S43]], [[projects/drone/problems/S44-the-fast-simulator-knows-the-shirt-check|S44]]; [[projects/drone/findings/finding-290-what-the-six-real-follows-measure|finding 290]]). With the six real walks as cases, every future change can be judged on the owner's own walks before it flies.

**The six follows**

All times are on the Pi's clock: Pi time = log time + clock offset; video time 0 = Pi time "video". The follow is the window from Offboard on to off. Settings come from [[references/drone-save-states|the save states]] (`data/save-states/<name>/pi-follow.txt`).

| Flight | Folder in `sim/flights/real/` | Run log | PX4 log | Clock offset | Video at | Follow window | Settings (save state) | Conditions |
|---|---|---|---|---|---|---|---|---|
| 40 | `field_2026-12-20_follow` | `run_20261219_211732` | `log_40.ulg` | +42.49 | 46.84 | 62.85-156.85 | 1 `first-follows-2026-12-20` (camera_pitch_deg -11.62, no box shift, no long search: [[projects/drone/problems/F28-the-drone-gives-up-looking-after-6|F28]]) | round the building; nobody else |
| 41 | `field_2026-12-20_pole` | `run_20261219_213742` | `log_41.ulg` | +74.08 | 80.15 | 95.34-128.54 | 1 | others about; a feeder pole (`pole_place.py`, place within about 0.5-1 m) |
| 42 | `field_2026-12-20_fix` | `run_20261219_235048` | `log_42.ulg` | -0.66 | 10.45 | 20.20-39.20 | 3 `angle-fix-flown-2026-12-20` (0.98, box shift, find_again_s 60), 2.5 m | low sun, nobody close |
| 43 | `field_2026-12-21_fix2` | `run_20261220_012735` | `log_43.ulg` | +94.13 | 100.62 | 114.97-195.97 | 3/4 (as 42; state 4 adds only the video overlay and system log), 2.5 m | others about; the tennis court |
| 44 | `field_2026-12-21_far` | `run_20261220_084512` | `log_44.ulg` | +24.18 | 28.97 | 45.40-167.40 | 5 `follow-4m-2026-12-21` (4.0 m) | a second person beside the wearer; low sun |
| 45 | `field_2026-12-21_far` | `run_20261220_084813` | `log_45.ulg` | -3.69 | 12.80 | 17.02-100.02 | 5 | the second person; into a low sun; half battery |

**What is already measured** (in `data/flight-review-2026-12-20/`; data files beside each flight, private):
- `clock.py` writes `attitude*.npz` (t, pitch, roll) and `path*.npz` (t, n, e, z, vn, ve, vz, yaw: PX4 local metres from the take-off spot, NED, Pi clock). No GPS position is used or written.
- `measure_video.py` writes `video_measured*.npz`: pts, and per picture the **largest** person's box (YOLO11n at 1280) and 17 joints (YOLO11n-pose). The video is 960 wide by 1280 tall, after the 90-degree turn.
- The true distance and the height over the feet come from the box's feet and head rows (`metrics.py`, `review_44_45.py`): wearer 1.80 m, fy 979.8, lens +1.0 degree against the Pixhawk's level. Use only pictures with the whole person in view (ankle joints found, box bottom under 1265 px).
- `real_follow_figures.json`: the exam figures per flight (held, losses a minute and their lengths, climbs, true distance and height, people in view, picture rate by people, shirt scores by size, battery).
- `metrics_flight40-43.json` and `timeline_flight40-43.md`: second-by-second accounts. `true_place.py`, `true_place_41.py` and `true_place_42.py` have the distance and height for 40-42.

## Fix

**1. The wearer's path, flights 40-45.** For each picture with the wearer, locked in the run log and the box matched on the PC within 40 px:
- Bearing from the nose: atan((cx - 480) / 979.8), right positive. This is the convention of `pole_place.py`: column = 480 + F * right / ahead.
- Heading: PX4 yaw (`path*.npz`) at the picture's capture time, about 0.10 s before it reached the Pi (`camera_delay_s` 0.095). Allow a small mount turn: the camera sits slightly turned left, so fit it.
- Distance: the true distance above.
- Place: the camera at 0.08 m ahead of the body centre, plus the distance along the yaw plus bearing. That gives north and east metres from the take-off spot.
- Check: flight 41's pole place (`pole_place.py`) uses the same geometry; the camera turn fitted there should agree.
- Gaps while the wearer was out of view: join with a straight line at the speed before and after, marked as filled in.
- Before the follow: the wearer stands where the first sighting puts them, facing the drone (the field card).

Smooth over about 0.5 s and keep the timing. The real pace varies, with stops and up to about 2 m/s.

**2. Timed walks in both simulators.** `takeoff_case.py` (line 88 on) and the fast simulator's walker take one speed plus stops. Add per-point times, e.g. `"times": [...]` beside `"path"`, so the walker is at each point at that second. Do the same in `tools/fast_sim/world.cpp`. Keep the old form working.

**3. The second person** (flights 41, 43, 44, 45).
- `video_measured*.npz` holds only the largest person, so run a new pass with tracking (ultralytics `track`, ByteTrack) that keeps every person's box and id.
- Place them by their feet row with the same geometry; a 1.75 m height is acceptable.
- They are known only while in view. Outside it, hold them still where last seen, and say so.
- They go in as `"other": {"path": ..., "times": ...}`.

**4. The cases.**
- One case file per flight, with the drone's settings of that day from its save state.
- In Gazebo: `camera_tilt` 9.4 (the lens at its real place), `SIM_DETECTOR_TURNED=1` (the chip's high boxes). For flight 40/41 no `camera_box_shift`, and `find_again_s` 0 and `escape_unseen_s` 0 as the drone had then. Build `shirt_node_boxshift` or later, with the follow logic as on the drone.
- The node code on the drone is the working tree of branch `gazebo-sim` (uncommitted P11/P12 changes, which only add the overlay and logs). Your branch `follow-fixes` holds changes not on the drone, so keep them off for the exam.
- Take-off: the real take-off spot is the origin; the heading is PX4's yaw at take-off.
- Wind: estimate it from the lean in steady hover (about 1 m/s a degree is a rough start), or leave it at the case default and say so.
- Flight 41 gets a pole at the fitted place.
- Ground: the parks are not flat. The ground under the wearer is about the drone's height over take-off less the true height over the feet; record that profile even if Gazebo stays flat.

**5. The exam** (write its tolerances before flying it). For each flight, several seeds in Gazebo and many in the fast simulator, against `real_follow_figures.json`. A proposal:
- held within 10 points
- true distance middle within 0.5 m
- true height middle within 0.25 m
- losses a minute within 30%
- climbs a minute within 1
- the longest loss in the same band (under 2 s, 2-10 s, over 10 s)

A simulator passes on a flight when the seeds' middle meets all of them. Flight 40 is the one that matters most ([[projects/drone/problems/S45-the-fast-simulator-does-not-reproduce-flight|S45]]). What a simulator cannot reproduce gets named, not tuned away:
- light and sun (flight 45)
- the real person's look: Gazebo's figure is easier to recognise ([[projects/drone/problems/S44-the-fast-simulator-knows-the-shirt-check|S44]])
- the slower Pi with more people ([[projects/drone/problems/S43-neither-simulator-slows-the-picture-rate-with|S43]])

**6. Then.** Every follow change is flown on the six as well as the usual sets. The verdict "better than flight 1" is then made on flight 40's own walk.

**What is not part of this.** Recognition problems ([[projects/drone/problems/L21-with-a-second-person-close-by-the|L21]] second person, [[projects/drone/problems/L23-facing-into-a-low-sun-the-wearer|L23]] low sun) are better tested by replaying the real recorded pictures and tracks (`run_*_vision.csv`: each person's box, track and shirt score per picture). Those replays are open-loop: the drone cannot move differently.

**Rules that apply**
- **Private:** flight 40 went round the building. A path in metres from the take-off spot holds no GPS position but shows the lawn's shape. Keep the rebuilt paths and case files in a git-ignored folder (e.g. `sim/flights/real/rebuilt/`; `sim/flights/` is ignored), add them to `data/private_files.json` (`python -I tools/private_files.py --add`, then `--copy`), never commit them, never publish pictures.
- Every heavy job through `tools/heavy_guard.py`, flights through `takeoff_set.sh` several sets at once, the fast simulator first, Gazebo for the verdict.
- Nothing goes onto the drone; speeds stay as they are.
- One thing per page: results as findings, rounds as rounds.

## Test and pass mark

- Done when the six cases exist (private), both simulators fly them, and a finding reports each simulator against each flight by the tolerances above, written before flying.
- Flight 40 in Gazebo is the first gate: the comparison of 3.2 m and 4 m rests on it.

## History

- 2026-12-21: asked for by the owner ("write an in depth hand off and give it to the other agents thats doing simulations"); written from [[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]], [[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]], [[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]], [[projects/drone/findings/finding-290-what-the-six-real-follows-measure|finding 290]] and [[projects/drone/problems/S45-the-fast-simulator-does-not-reproduce-flight|S45]]. The Gazebo test of flight 1's geometry (`gf1_*`, `g32_*`, `g40_*`; marks `tools/audit/results/2026-12-20/f1_geometry_marks.txt`) is flying (started by the flight-review session, 76c4de03, which will send its scores); its `gf1_*` arm is the first check of whether Gazebo reproduces flight 40 from a generic walk.
- 2026-12-21, 19:55 (taken up by the simulation session): timed walks in both simulators (`takeoff_case.py` person `times` and `start_s`, case key `follow_at_s`; fast simulator `walk_at`; old cases unchanged); the six walks rebuilt (`data/flight-review-2026-12-20/rebuild_walk.py`, private output in `sim/flights/real/rebuilt/`): the camera's turn fitted on flight 40 at 4 degrees left (picture 0.05 s old), agreeing with F14's about 5, and used for all six; distance from feet and head 66-87%, else from the torso's length; only the box the drone was locked on. Flight 40: 3% filled, pace middle 0.65, 90% 1.40, most 2.0 m/s. Flights 43-45 have 34-55% filled, mostly the time those drones spent without the wearer. The exam (`tools/one_button/real_exam.py`) has the marks above, written before flying, and counts the real flight 40 as finding 290 does (97% held, 3.8 losses and 0.6 climbs a minute).
  First fast-simulator exam of flight 40 (48 flights) failed: the simulated drone lost the wearer after about 21 s and gave up after the 6 s search; held 77%, losses 7.7 a minute, climbs 3.5. The cause is the start, not the follow: the fast simulator's take-offs are recorded Gazebo flights with Follow switched on just off the ground (about 1.1 m), where flight 40 hovered at 2.2 m and closed in at once. The exam cases now take off to 2.2 m and switch Follow on in that hover at the simulator's second 50; Gazebo flies them first, and its flights become the fast simulator's starts. The second person: a tracking pass over the four videos with others in them (`track_people.py`).
- 2026-12-21, 20:56: Gazebo does not reproduce flight 40 from a generic walk either: flight 1's settings kept 2.6 m true, read right ([[projects/drone/findings/finding-291-in-gazebo-flight-1s-geometry-at|finding 291]]).
