---
title: >-
  GPS for the fence only: the software design that carries patrol, hide and seek and obstacle braking on one camera (proposed, not agreed)
category: projects
tags: [drone, plan, gps-denied, vio, velocity, teach-and-repeat, obstacle-avoidance, patrol, hide-and-seek]
node: plan
id: gps-fence-only-design
status: current
sources:
  - "local: docs/STAGED_PLAN.md, checkpoints 2 to 7"
  - "local: wiki/references/drone-vio-with-the-ai-camera-shutter-imu-rate-and-px4-limits.md"
  - "local: wiki/references/drone-route-repeat-tags-and-place-recognition-without-gps.md"
  - "local: wiki/references/drone-gps-for-boundary-only.md"
  - "local: wiki/references/drone-monocular-obstacle-avoidance-for-this-build.md"
  - "local: wiki/projects/drone/plan/slam-proposal.md"
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  The determination of 2026-12-10: do not make a full SLAM position the thing the flight depends on. Fuse a camera velocity into PX4 and let each task use the least it needs: the follow and the find are steered by the picture, search and patrol run on dead reckoning with the drift accepted (no tags and no taught route, the owner's word) inside a soft boundary the node keeps from raw GPS, PX4's fence is the backstop, and one shared feature tracker also gives the braking cue. The camera's rolling shutter and timing are the main risk; thin twigs and an absolute position stay outside what software can give.
provenance:
  extracted: 0.35
  inferred: 0.6
  ambiguous: 0.05
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# GPS for the fence only: the proposed software design

**Status:** proposed; waits for the owner's yes. Back to the [[projects/drone/drone-project-overview|project hub]]. This page says how the existing checkpoints 2 to 7 of `docs/STAGED_PLAN.md` could be flown with GPS used only for the geofence. It adds no checkpoint, no sensor and no second roadmap, and it widens [[projects/drone/plan/slam-proposal]] (which covers only the position estimate). Evidence: [[references/drone-vio-with-the-ai-camera-shutter-imu-rate-and-px4-limits]], [[references/drone-route-repeat-tags-and-place-recognition-without-gps]], [[references/drone-gps-for-boundary-only]], [[references/drone-monocular-obstacle-avoidance-for-this-build]].

## The determination

**Do not make a drift-free position from SLAM the thing the flight depends on.** No source shows it working with a rolling-shutter Pi camera, and every report found of that combination failed. Instead give PX4 a **velocity** from the camera, and let each task use the least it needs:

| Task | What it really needs | What supplies it |
|---|---|---|
| Stay stable, Offboard, Hold | a velocity that does not drift | camera velocity fused into PX4 (`EKF2_EV_CTRL` 4, GPS fusion off); PX4's source keeps the local position valid on velocity alone |
| Follow, and the last part of hide and seek | where the person is in the picture | the detector, the shirt check and the tracker, as now |
| Search (5 look-round points in the search area) | position to a few metres over about 65 m | dead reckoning: PX4 integrates the velocity; at 1 to 3% of distance that is 1 to 2 m (estimate from VIO reports, unmeasured here) |
| House patrol (one lap), forest patrol | to stay inside the boundary and clear of objects; **not** the same line every lap (the owner, 2026-12-10) | dead reckoning with the drift accepted; the node reads raw GPS and turns back inward at a margin before PX4's fence would trip; the brake handles objects |
| Return home | the launch point, to within the drift | retrace the dead-reckoned path; the pilot lands it. Whether raw GPS may guide the last leg home is the owner's call |
| Height | height above ground | the barometer, with height from the picture (problem F4) |
| The boundary | a real-world position | **raw GPS, fence only** (`GF_SOURCE` 1), with a global origin set once at take-off |
| Braking for trunks | "something ahead is close" | growth of tracked features in the picture and ground-line range, into the node's brake; 0.5 m/s cap |

## The parts, in order of dependence

1. **The person detector moves onto the camera's chip** (problem S6, waiting on the camera). On the Pi it takes about 2.9 of 4 cores; nothing below fits beside it at full rate. Until then everything is developed with the detector slowed.
2. **One feature tracker on the Pi, used three ways.** Corner tracking between frames (measured by others at 36 to 52 FPS on a Pi 4 at 384 by 288) feeds the velocity estimate and the obstacle cue for braking. The person's box is masked out, because a moving person 2.5 m ahead would otherwise be tracked as scenery.
3. **The velocity estimate. Two candidates, scored side by side:**
   - **VINS-Mono** with its rolling-shutter model and online time-offset estimate on: the only system of ten checked that has both. It also gives a position, to be used only if it earns it.
   - **A ground-flow estimate written for this build:** the lower part of the picture is ground 2 to 6 m ahead; with the tilt from PX4's attitude and the height from the barometer, the image motion of ground points, with the turn removed using the gyro, gives metric velocity. It needs no IMU excitation for scale (a known weakness of monocular VIO at steady speed) and is far less sensitive to camera-IMU timing. It assumes roughly flat ground. **No source was found for this on a forward-tilted camera; it is this page's proposal and unproven.**
4. **PX4 settings:** vision velocity on, GPS fusion off, origin set by command, fence from raw GPS, IMU streamed at every sample (the External Vision link mode, or the node asks for the one message's rate). All read in the v1.18.0 source; none flown.
5. **No drift cancelling; a soft boundary instead.** Printed tags and teach-and-repeat are out (the owner, 2026-12-10), and loop closure and place recognition match poorly in woodland. So the patrol is not a fixed line: the route is flown on dead reckoning and allowed to slide, and the node keeps it in bounds by reading the raw GPS fix itself and steering back inward at a margin, so PX4's fence (a stop) is the backstop and not the usual event. This is still GPS used only for the boundary. **Where drift does matter:**
   - **Things the camera cannot see.** A fixed route can be planned clear of wires and thin branches; a sliding one cannot. At the building the patrol height should be above everything along the boundary band, or the band surveyed for wires. Under the trees the twig risk rests on the 0.5 m/s cap, the prop guards and the pilot.
   - **Narrow places.** The forest area's narrow neck is narrower than GPS error plus margin under trees (5.45 m rms in the simulator's preset), so a soft boundary will refuse it; the areas either side are flown separately.
   - **Scale error is drift too.** If the velocity reads 20% low the drone covers 20% more ground than it thinks; the boundary bounds this, nothing corrects it.
   - **Height.** Barometer drift is the one that can put the drone into the ground or the branches; it is separate from GPS (problem F4).
6. **Obstacle braking:** the swappable distance report and brake stage already described in the obstacle page, fed first by Gazebo's true depth, then by looming from the shared tracker and by ground-line range of trunk bases.
7. **A quality monitor in the node:** when tracked-feature count, estimate age or disagreement with the barometer and attitude passes a limit, the node stops and hands back. PX4 declares vision lost after 1 s without a good sample.

## Dead reckoning, and how a patrol knows it is finished

**Dead reckoning** is working out where you are from where you started, by adding up speed, heading and time, with no outside fix. Here PX4 adds up the camera velocity and the IMU, with the compass for heading. It is smooth and always available, and its error only grows: nothing tells it that it is wrong.

**The building patrol is a lap of the boundary, not a sweep of every square metre.** The building fills the middle of the area, the lawn is a band round it, and the camera looks 5 to 15 m ahead across a 66 degree view, so a lap set in from the boundary with a look-round turn at each corner sees the band. Sweeping every square metre would cost several times the battery, cannot cross the building, and means little when the position slides. What matters is what the camera has seen, so the simulator scores the share of the lawn band seen, not the ground overflown.

**Knowing the lap is done:**

| Way | How | Weakness |
|---|---|---|
| Legs by compass and distance | fly each side on its compass heading for its dead-reckoned length; done after the last side | the end point is off by the drift; corners creep lap after lap |
| **Progress along the fence (agreed by the owner, 2026-12-10)** | the node drops the raw GPS fix onto the boundary polygon: the distance to the line holds the inset, and the distance along the line is the lap's progress; the lap is done when progress passes the start point | uses GPS as the lap's ruler as well as its tripwire, which the owner counts as GPS for fencing only; GPS noise of 1 to 2 m in the open |
| Time and battery | a lap budget and the battery reserve end the patrol whatever else happens | a backstop, not a measure |

The second with the third as backstop is the choice: the lap cannot slide, because it is tied to the same line the fence is. The patrol ends after a set number of laps, at the battery reserve, or when the shirt is found.

## Software steps (an agent can close each alone)

These extend the SLAM proposal's steps; shared ones are named, not repeated.

| # | Step | Exit test (proposed) |
|---|---|---|
| 1 | **Feed PX4 a simulated camera velocity in Gazebo** (the SLAM proposal's step 2 and problem S8's first option, with three settings compared): velocity only; velocity and position; GPS kept with vision velocity added. Error model: scale error, bias, noise, delay, dropouts. The fence runs from raw GPS with the under-trees preset | Hold, Return and Offboard stay available in each setting; 10 follow runs stay in the height and distance bands; the fence trips on a breach; the drift of each setting is recorded as a finding |
| 2 | **Faults and the quality monitor** (the SLAM proposal's step 3) | every injected fault ends in a hover or a hand-back in 10 runs each |
| 3 | **Search and patrol on dead reckoning in Gazebo, with the soft boundary:** the search points and the building lap flown on the step 1 velocity model over many laps, drift and scale error turned up until the boundary is reached | the node turns back at the margin every time; PX4's fence never has to stop a run; ground covered and laps completed are recorded against the drift setting |
| 4 | **Time the shared tracker and both velocity candidates on the Pi 4** from recorded data, with the detector load running. Use a public rolling-shutter visual-inertial dataset (TUM's rolling-shutter set, from background knowledge; to be confirmed when fetched) rather than the global-shutter sets the SLAM proposal named | a table per candidate: frame time, cores used, velocity error against truth; pass is 10 Hz or more with a core to spare |
| 5 | **The brake on truth depth in Gazebo,** then looming from the shared tracker (obstacle page, steps 1 and 2) | 10 approaches all stopped; false stops counted |
| 6 | **Score both velocity candidates on pictures:** Gazebo worlds with a textured ground (a grass or leaf-litter image on the ground plane, since plain colours give a tracker nothing), true velocity from the simulator | velocity error against truth for each candidate at hover, 0.5 and 1.5 m/s, in turns, and with the walker in view and masked |

Steps 1 to 3, 5 and 6 need only Gazebo. Step 4 needs the Pi.

## The two velocity candidates in detail

**VINS-Mono** (Hong Kong University of Science and Technology, 2017; GPL-3.0). From background knowledge of its paper and repository, with the two rolling-shutter settings confirmed in its README:
- **Front end:** tracks about 150 corners from frame to frame.
- **IMU:** adds up the IMU readings between frames ("pre-integration").
- **Start-up:** needs a few seconds of varied motion to work out scale, gravity, speed and gyro bias.
- **Back end:** keeps a sliding window of about ten keyframes and solves for the poses and speeds that best fit both the tracked points and the IMU.
- **Optional:** loop closure. Settings for a rolling shutter (`rolling_shutter`, `rolling_shutter_tr` for the readout time) and for estimating the camera-IMU time offset (`estimate_td`) and mounting (`estimate_extrinsic`).
- **Output:** position, attitude and velocity in metres.
- **Evidence on a Pi 4:** flown at 10 Hz output with a global-shutter camera, using about half the CPU.
- **Weak points here:** scale is poorly observable at steady speed and in hover; it fails suddenly (diverges) rather than getting gradually worse; timing errors above about 30 ms broke it for others; it is built on ROS 1, so it runs as its own process beside the node.

**Ground-flow velocity** (its own proposal with tests: [[projects/drone/plan/ground-flow-velocity-proposal]]; prior work: [[references/drone-ground-plane-velocity-prior-work]]. Cars use the same idea to get scale from the known camera height; no drone was found doing it with a forward-tilted camera):
- **Geometry:** with the camera 2 m up and tilted 25 degrees down, the horizon sits at the top edge, so nearly the whole picture is ground. A ground point seen at an angle below the horizon is at a known distance: height divided by the sine of that angle.
- **Method:** track ground points between frames; subtract the image motion the drone's own turning causes, using the gyro; what is left is caused by movement, and since each point's distance is known, a least-squares fit over all the points gives the velocity in metres per second. Points that do not fit the ground (the person, trunks) are thrown out, and **those misfits are themselves the obstacle cue**: anything standing up from the ground moves faster in the picture than the ground behind it.
- **Size of the signal (my arithmetic, 640 pixels wide, 30 frames a second):** a ground point 3 m ahead moves about 2.5 pixels a frame at 1 m/s forward and about 4.6 at 1 m/s sideways; trackers resolve about a tenth of a pixel.
- **Strengths:** no start-up motion; hover reads as zero; scale comes from height, not from IMU excitation; a constant camera-IMU time offset largely cancels; a few hundred lines in the node, no ROS.
- **Weak points:** velocity scales with the height used, so a barometer error of 0.5 m at 2 m is a 25% speed error; slopes, steps and tall undergrowth break the flat-ground assumption; it gives velocity only (no position, no map); bare or blurred ground gives nothing; turning must be removed accurately (0.1 degree of leftover rotation reads as about 0.2 m/s sideways).

The two fail differently, so the node can run the light one always and compare the heavy one against it when it runs.

## Hardware list (the owner's hands; none blocks steps 1 to 5)

1. The camera's real timing: readout time, timestamp behaviour, exposure in daylight (problems H5, S6).
2. The IMU rate and clock-sync steadiness over the serial lead (problem H3), with the link in External Vision mode.
3. A soft camera mount; vibration on a 250 mm frame blurs a rolling shutter.
4. A look along the building boundary band for wires and thin branches at patrol height.
5. Carried walks, props off: the velocity estimate against GPS in the open, then under the trees.
6. First flights on vision velocity in the open, with GPS still logged for comparison and the pilot on the mode switch.

## What software cannot give

- **Thin twigs.** No single-camera method sees them. The 0.5 m/s cap, a route planned through the surveyed gaps, the prop guards and the mode switch carry that risk.
- **An absolute position.** Without GPS in the loop nothing stops drift; the patrol slides by an estimated 1 to 4 m a lap (more with a scale error) and the soft boundary contains it.
- **Flight in poor light,** over water or blank ground, or with the lens toward the sun.

## If the camera velocity fails

The fallback keeps the same design and puts GPS back into PX4's estimate with vision velocity added if it helps (step 1 measures that setting too). The roadmap's own fallback for the trees then holds: fly where GPS holds.

## Needs the owner's decision

- Whether to adopt this as the way checkpoints 2 to 7 are flown, in place of "GPS routes, camera position only where GPS fails".
- Whether raw GPS may guide the last leg home, or the return ends where dead reckoning puts it and the pilot lands.
- (Settled 2026-12-10: checkpoint 6 no longer teaches the forest route by carrying the drone; the route is planned on the map through the surveyed gaps and may slide inside the boundary. `docs/STAGED_PLAN.md` and `docs/SIM_PLAN.md` phases 15 and 16 are reworded.)

## Decided by the owner

- 2026-12-10: no printed tags, and no teach-and-repeat for the forest route. Similar environments are replicated in simulation to tune the drone's logic. Patrol drift is acceptable as long as the drone stays in bounds and does not hit anything.
- 2026-12-10: measuring a patrol lap's progress along the fence line from the raw GPS fix counts as GPS for fencing only. The building patrol is a lap of the boundary set in by a margin, finished when progress passes the start point, with a time and battery limit as backstop.

- 2026-12-10: some GPS assist is fine, and the ground-flow, VIO and camera-plus-IMU proposals are still to be explored. So the first three capabilities (follow, house patrol, patrol and find) keep GPS in PX4's estimate, and the camera velocity is developed beside them: in the simulator, then logged in shadow on real flights, then fused as an assist, then tried alone with GPS on the fence only ([[references/drone-first-three-capabilities-needs-and-techniques]]).

## History

- 2026-12-10: page made on the owner's request for the best software-only design that leaves GPS for the fence.
- 2026-12-10, later: tags and teach-and-repeat removed on the owner's word; the soft boundary, the places drift still matters, and the detail of the two velocity candidates added.
