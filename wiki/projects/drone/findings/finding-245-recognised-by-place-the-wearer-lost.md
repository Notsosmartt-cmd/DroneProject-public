---
title: >-
  Finding 245: Recognised by place the wearer lost all trust and was dropped behind walls
category: projects
tags: [drone, finding, audit]
node: finding
id: 245
number: 245
status: recorded
sources:
  - "conversation"
created: 2026-12-19T01:07:10Z
updated: 2026-12-19T01:07:10Z
summary: >-
  Six of eight with shoulders. Both misses: the wearer, recognised by place behind a wall, began at no trust and was dropped in plain view, and the height slipped. All 216 such recognitions were right; 12 of 20 is now carried on.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 245: Recognised by place the wearer lost all trust and was dropped behind walls

## What was found

The first flights with shoulders ([[projects/drone/findings/finding-244-a-pose-model-finds-the-shoulders|finding 244]], `shirt_node_first35`), 2026-12-18. **The shoulders did their part; two wall flights sank because the drone let go of a wearer who stood in plain view.**

**1. The flights.** Two trials, 2 of 2 (`low12p`, not judged), then `low12`: **6 of 8, mark 8, not met**; `line12` not flown. All eight steady after one disturbed try.

| | lowest | nearest | |
|---|---|---|---|
| low_1 to low_6 | 1.72 to 1.82 m | 1.71 m | met |
| **low_7** (wall 1.2 m) | **1.00 m** | 2.23 m | lost for good |
| **low_8** (wall 0.9 m, then a crouch) | **1.36 m** | 2.10 m | lost for 9 s |

**2. The shoulders on the simulator's figure** (trials and low_1 to low_6): distance from them in 84 to 99% of the following; width found 0.94 to 0.98 of the true one, also crouched and behind a wall; of some 44 side-on readings none was let through. In both misses the height believed was within 0.25 m of the true one as long as they were followed.

**3. Why they were let go.** When the legs vanish the box halves at once and the tracker starts a new track. The node takes it by place ("nobody else it could be") but started its evidence at 0, where the old one stood at 19.5 of 20. Half hidden, the shirt check says "can't tell" with a lean to "not target" (0.31 and 0.40 against 0.02 and 0.08 in low_7): minus 6 after 4 s, dropped. Nobody followed, nothing measures the height, and the simulated autopilot's slipped by a metre in 15 s. The first trial's wall flight lost them for 16 s the same way.

**4. Is being taken by place right?** In 835 flights it happened 216 times, and all 216 were the wearer by the simulator's own positions. Their trust carried on, with the same answers replayed:

| Trust carried on, at most | let go of them |
|---|---|
| 0 (as flown) | 15 of 216 |
| 4 | 8 |
| 8 | 7 |
| **12** | **5** |
| 20 | 4 |

**Built:** `find_by_place_trust` = 12 (`LockParams::adopt_trust_max`, 0 by default), `shirt_node_first36`, 1,165 checks, 0 failed. None is carried on from a track dropped for "not target". The price: a clear stranger taken by mistake is let go after about 3 s instead of 1.

**What this does not show:** these worlds hold one other person, in another top; being taken by place among several people is not tried. A wearer lost for another reason still leaves the height to the autopilot.

Next: `low13` (8 of 8), then `line13` (11 of 12), on first36.

## Record

- Cases `tools/one_button/cases/low12p.json`, `low12.json`, `low13.json`, `line13.json`; flights in `sim/flights/takeoff/`. Shoulders against the truth: `tools/one_button/shoulder_found.py`.
- The first count of the 216 called 125 unclear: the drone's own position wanders by metres. Those were done again on the simulator's positions.

## Leads to

[[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], [[projects/drone/findings/finding-244-a-pose-model-finds-the-shoulders|finding 244]]
