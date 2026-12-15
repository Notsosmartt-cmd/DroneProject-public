---
title: Gazebo evaluation and in-house simulation plan
category: projects
tags: [drone, plan]
node: plan
id: gazebo-simulation-execution
status: current
sources: ["conversation:2026-12-12"]
created: 2026-12-12
updated: 2026-12-12
summary: Gazebo evaluation and in-house simulation plan with evidence, deliverables and acceptance tests for the next agent.
base_confidence: 0.8
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Gazebo evaluation and in-house simulation plan

**Recommendation.** Retain Gazebo Harmonic and PX4 SITL as the physics and autopilot reference. Build a small project-owned scenario runner, truth recorder and offline scorer around them. First prove that two agents can reproduce the same scores from saved runs. A new renderer or dynamics engine needs separate evidence.

The existing-run reader reproduced the baseline in [[projects/drone/rounds/R032-reproduce-gazebo-outcomes-and-audit-truth-joins|R032]]. The versioned scenario and isolated runner passed paired capture and cleanup in [[projects/drone/rounds/R033-add-versioned-scenarios-and-isolated-gazebo-attempts|R033]]. Start new visibility cases from the matched portrait reference in [[projects/drone/rounds/R035-compare-the-as-built-camera-with-the|R035]]. The operational commands are in `tools/sim_lab/README.md`.

## Evidence and limits

Read [[projects/drone/findings/finding-168-all-ten-cross5-runs-finished-but|168]] for the December 12 re-score, [[projects/drone/findings/finding-163-the-follow-flies-as-well-with|163]] for the camera comparison and [[projects/drone/findings/finding-109-gazebo-cannot-rank-shirt-classifiers|109]] for the classifier comparison. Existing strengths include textured worlds, MPFB actors, repeatable paths, a camera profile and saved truth. The integration tests can conceal differences in model accuracy. Choose classifiers through [[projects/drone/plan/synthetic-quality-execution|the offline plan]].

The rolled runs approximated detector timing with the upright detector. They do not establish chip equivalence. The stock aircraft has different dynamics from the estimated QAV250. S7 still needs measured evidence. The earlier GPS error experiment R022 and later GPS on/off runs used different conditions. Keep nominal GPS, injected errors and alternative velocity sources distinct.

## G0. Reproduce before changing the simulator

From the repository root run these read-only checks. Compare the results with finding 168. Record command, code revision, dirty files, inputs and hashes. Never rerun a writer against an existing run name.

```powershell
wsl.exe -d Ubuntu-24.04 -- gz sim --versions
python -I tools/flight_profile.py --check
python -I tools/one_button/ready.py
python -I tools/audit/course_score.py cross5
python -I tools/audit/gap_score.py cross5
```

Build a regression fixture around the saved `sim/flights/places/cross5/` logs and `tools/audit/results/follow_places/` CSVs. Require 10 completed runs, 2 positive visibility windows and the same reported extrema to saved precision. Include an incomplete run and a never-started run. Flag missing truth instead of assigning zero. Keep existing scorers as compatibility references.

## G1. Build the in-house layer

Proposed files under `tools/sim_lab/`. Keep existing launchers and add adapters. Begin with offline input only.

| Component | Contract | Acceptance |
|---|---|---|
| `scenario.py` and versioned JSON | Unique case, seed, units, coordinate frame, software revision, world and asset hashes, vehicle, camera profile, actor IDs and motion, sensor perturbations, clock, duration and expected events | Reject conflicting units, missing actors, stale assets and reused run paths. Resolve values from `sim/flight_profile.json`. |
| `read_run.py` | Load flight.json.gz, vision, node, flow and result files. Join frame IDs to capture, receive and simulation times. Retain all startup attempts and missing intervals. | Fixture tests cover duplicate IDs, clock reset, dropped frames, early stop and no truth. Two reads produce identical event tables. |
| `score.py` | Emit rows per run and event. Report start, completion, time visible, interruptions, identity errors, horizontal and vertical separation, obstacle contact, latency and real-time factor. | Preserve legacy columns separately. Signed forward distance must never be presented as physical clearance. Report numerator, denominator and exclusions. |
| `gazebo.py` | Wrap `sim/gazebo/run_sim.sh`, `tools/follow_places.py` and the chain scripts in isolated simulation runs. Use unique directories, capture environment and log startup failures. | No hardware connection. A failed launch, missing score or timeout survives in the manifest. Cleanup only the processes owned by the run. |
| `compare.py` | Pair runs by scenario, seed and simulator version. Export CSV, timelines and a short Markdown comparison. | Refuse mixed profiles or model revisions unless named as the experimental variable. No silently dropped failures. |

Add geometry checks for side-by-side actors, an overhead pass and two overlapping image boxes. The current wrong-time measure uses horizontal box position with tolerance. Flag ambiguous associations and compare against actor IDs and visible masks when available. Keep truth out of inputs to the controller. Derive image size and actor height from the case, replacing hard-coded assumptions in new scoring. Compare swept vehicle volume with terrain, people and overhead objects. A missing collision shape means unverified clearance.

## G2. Re-establish a baseline

Use [[projects/drone/plan/iteration-loop|one simulator change per round]]. Run heavy work through `tools/heavy_guard.py` on the Gazebo lane. Capture WSL, PX4, Gazebo, Mesa, selected GPU, camera and model hashes, actual frame cadence and memory use. After a simulator change repeat baselines on that build before comparing controllers. Keep physical tests separate.

| Suite | First comparison | Measurements |
|---|---|---|
| Startup | Existing readiness cases, then nominal and unavailable localization | Count attempts, readiness, false readiness, timeouts and aborted runs. Add steady biased position versus truth. |
| Camera | Reproduce chip14 and rolled with their original timing, then compare measured response and delay separately | Rotation round trip, projection error, stale frames and latency percentiles. Distinguish software proxy and recorded camera output. |
| Movement | Existing normal, face, far and cross courses in `sim/gazebo/course_worlds.py` | Completion, band time, complete and restricted framing windows, loss duration and minimum 3D clearance. |
| Visibility | Single post, rail, tree canopy, then a crossing actor and visually similar clothing | Verify entry and exit times against truth. Report missed detections, identity switches and recovery separately. Include a target-absent control. |
| Environment | Flat calm reference, then terrain, wind, GPS bias, delay or dropout one at a time | Compare estimate with truth, collisions, drift, timing and failed starts. Run combined stress cases only after individual effects are known. |

Use recorded case counts for reproduction. For new comparisons start with five matched seeds per condition, then repeat the existing ten-run crossing and look-alike checks for finalists. Keep the same path, model and timing within a pair. Treat this as screening. Any collision, wrong-person event, false-ready event, crash or unexplained missing interval requires an event trace before acceptance. Keep the existing course-specific marks and show full-window figures alongside them.

## G3. Decide what to build next

1. If offline scoring and Gazebo agree on event order and geometry, keep the wrapper. Share only scenario descriptions, asset IDs, units and visibility definitions with Blender. No flight playback in Blender.
2. If a repeatable visual mismatch survives matched assets, light, camera and timing, prototype one independent image generator on a fixed scene. Compare projected landmarks, masked area, frame age and cost against Gazebo and real references. Adopt only if it reduces the documented discrepancy without losing timing or truth alignment.
3. If runtime is the limiting factor, prototype a deterministic kinematic replay for geometry and scorer tests. Compare it with recorded Gazebo trajectories. Keep it outside physics acceptance tests.
4. Consider replacing physics only after measured independent flight data shows a repeatable residual beyond the current model's uncertainty. Check calibration, timing and vehicle selection first. Require a separate design and validation review. Without that evidence keep S7 explicitly unvalidated.

**Handoff.** Each round leaves a case manifest, immutable inputs, attempt log, event table, paired summary, failed examples, runtime and a wiki decision. Put outputs in `tools/audit/results/<date>/<round>/` and large raw logs in a new local flight folder. First deliverable is G0 plus the offline reader and scorer. No new flight is needed to validate that work.
