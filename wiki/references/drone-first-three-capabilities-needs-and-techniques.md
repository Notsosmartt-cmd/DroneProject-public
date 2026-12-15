---
title: >-
  Follow, house patrol, and patrol-and-find: what each still needs and which techniques each uses (a reading of the roadmap and the work orders, 2026-12-10)
category: references
tags: [drone, roadmap, follow, patrol, search, techniques, assessment]
sources:
  - conversation:2026-12-10
  - "local: STATUS.md, docs/STAGED_PLAN.md (Stages 1 to 5, checkpoints 2 and 3), docs/SIM_PLAN.md (phases 9 to 12), the two work orders"
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  The first three capabilities all fly in the open with GPS assisting PX4, so none waits on the camera-velocity proposals. Follow needs the build finished and the open follow and lock problems closed; house patrol needs a patrol state in the node, the fence-progress lap and Remote ID; patrol-and-find needs the search states, a still hidden figure in the simulator and a data version for far and crouched targets. The camera-velocity work runs beside them, logged first and fused only once it agrees with GPS.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Follow, house patrol, patrol-and-find: needs and techniques

> A reading of `docs/STAGED_PLAN.md`, `STATUS.md` and the work orders on 2026-12-10, on the owner's question. **Not a plan and not the status:** the steps and exits stay in the roadmap, the open work in [[projects/drone/plan/work-order-software]] and [[projects/drone/plan/work-order-hardware]]. Feasibility: [[references/drone-roadmap-feasibility-assessment]].

**The owner's position (2026-12-10):** some GPS assist is fine; the ground-flow, VIO and camera-plus-IMU proposals are still to be explored. So GPS stays in PX4's estimate for these three, and the camera estimates run beside it.

## 1. Fly and follow (checkpoint 1, Stages 1 to 5)

**Still needed, hardware:**
- Two props of the other direction (H1).
- The serial lead from the Pi to the Pixhawk (H3).
- The camera, its 25 degree mount, the Pi's plate and the GPS mount (H5).
- Weights, ESC rating and a tethered hover (H2).
- Failsafe and range checks (H4).
- Prop guards (F7).
- The lens, tilt and the wearer's height measured (F6).
- Height settings from the first hover log (H9).
- The remaining small purchases, the FAA TRUST test and registration, a flying site's yes.
- Hand-flying practice (H7), then Stage 3's eight learning flights.

**Still needed, software:**
- The open follow and lock problems (F1 to F4, F8, L2 to L4).
- Wrong accepts under the 2% limit (D3).
- The camera's own detector timed once the camera is here (S6).

**Techniques:**
- **Finding the person:** a small person detector (YOLO11n) on the camera's own chip, or on the Pi.
- **Keeping the same person:** a box tracker.
- **Knowing it is the shirt:** a shirt classifier with a colour check, and the lock rule that builds evidence over time and remembers through back views and short hides.
- **Steering:** yaw rate from the sideways error in the picture; forward speed from the person's range, from where the feet meet the ground checked against box height; height held on the barometer, with height from the picture as an option.
- **Flying:** velocity commands 10 to 20 times a second over MAVLink in PX4's Offboard mode; PX4 holds position with GPS, IMU, barometer and compass.
- **Safety:** zero speed after 0.5 s without the target, stop sending after 3 s so PX4 holds; a 40 m fence; the pilot's Offboard switch.

## 2. Patrol the building (checkpoint 2)

**In place:** the tool that turns the boundary file into a route and a fence; the site world; PX4 has flown the 107 m lap in the simulator.

**Still needed, software:**
- A patrol state in the node (none yet).
- The lap's progress measured along the fence line, and the soft boundary.
- A look-round turn at each corner.
- The simulator runs: wind, GPS error, a push across the fence, low battery mid-lap.

**Still needed, hardware:**
- The building measured for the simulator's block (H8).
- A look for wires and branches at patrol height.
- Remote ID and the airspace check for the address.
- The real GPS error from flights, which sets the margin.
- A timed hover, which sets how many laps fit.

**Techniques:**
- **The boundary:** the polygon from the owner's map file, loaded as PX4's fence (the backstop) and read by the node (the soft boundary and the lap's ruler).
- **The route:** the same polygon set in by a margin, flown as position or velocity commands with the camera facing along it.
- **Done:** progress along the fence passes the start; a lap count, time and battery limit behind it; PX4's Return on low battery.

## 3. Patrol the building and find (checkpoint 3 joined to 2)

**Still needed, software:**
- States in the node: patrol, sighting, locked, follow, lost, resume, return.
- In the simulator, a figure that stands still at a random place, some behind boxes, with a decoy.
- The detector's first-hold distance measured, which sets the inset and the look-round spacing.
- Scoring over many runs: found or not, time to find, share of the lawn seen, wrong locks.

**Still needed, with the owner's yes:** a data version for what a search sees (the wearer small and far, still, sitting or crouched, half hidden, entering at the frame's edge) and a second video test set with sweep clips.

**Still needed, hardware:** a helper hiding in the shirt; three finds in a row in the field.

**Techniques:** everything from 1 and 2, joined by the state machine. A sighting becomes a lock only by the existing lock rule; a lock hands over to the follow; a lost target means hover, look round, then resume the lap where progress along the fence says it stopped.

## Where the camera-velocity proposals fit

None of the three waits on them. They run beside:

1. **In the simulator now:** the ground-flow tests and PX4 fed a vision velocity ([[projects/drone/plan/ground-flow-velocity-proposal]], [[projects/drone/plan/gps-fence-only-design]]).
2. **In shadow on real flights:** from Stage 3's learning flights on, the Pi logs the ground-flow and VINS-Mono velocities beside GPS, changing nothing in the flight.
3. **As an assist:** fused with GPS once they agree with it.
4. **Alone, with GPS on the fence only:** tried on the building patrol in the open, where GPS is there to compare against, before any checkpoint under the trees depends on it.

## History

- 2026-12-10: page made on the owner's question.
