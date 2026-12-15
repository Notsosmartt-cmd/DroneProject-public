---
title: >-
  L10: A person crossing in front breaks the target's track, and the lock does not pass to the new track
category: projects
tags: [drone, problem, lock]
node: problem
id: L10
area: lock
status: done
lane: Gazebo
track: software
sources:
  - "local: tools/audit/results/2026-12-10/chain_r009/"
created: 2026-12-10T06:06:33Z
updated: 2026-12-10T07:21:06Z
summary: >-
  A person crossing in front covers the target for under a second; the tracker's track for the target breaks and a new one starts with no evidence, so the lock is lost and the node stops. It ended 2 of 5 runs in round R009.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L10: A person crossing in front breaks the target's track, and the lock does not pass to the new track

**Status:** done (the tracker's cover guard, round R010) · **Area:** lock · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

When the second person walks between the drone and the target and covers them (92% covered, under a second), the tracker's box for the target shrinks to a fragment and then coasts away with no detection. The target comes out at the same place, and the tracker starts a new track for them with no evidence. The lock stays on the dead track until it is lost (3 s), the new track reads "can't tell" while the target's back is turned, and the node stops. [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]]: this ended 2 of 5 runs (after 55 s and 20 s) under the per-second rule; under the per-frame rule the same crossings dropped the lock for "not target" ([[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]], 6 of 18 crossings).

## Fix

In the lock: when the locked track has had no detection since another track overlapped it, and a new track appears over the locked track's last matched box (same place, same size) as the boxes part, pass the lock and its evidence to the new track, unless the classifier calls it "not target". In the tracker: do not match a track to a box under 60% of its height while another track overlaps it (keep coasting in place instead).

## Test and pass mark

Gazebo, the hover-and-turn set of [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]] (5 runs of 125 s, 25 crossings or more): no run ended by a crossing; no wrong follow over 1 s. Then the follow course's crossing at 2.5 m.

## History

- Opened 2026-12-10 from round R009 (finding 88).
- 2026-12-10: closed by round R010 ([[projects/drone/findings/finding-089-with-the-tracker-waiting-through-a|finding 89]]). With the cover guard in the tracker no run ended at a crossing (0 of 42; 2 of 28 before), and the hover set passes 4 of 5. The lock-side handover written under Fix was not needed and is not built. The follow course's second run still ends at 45 s, but on the dead stop at 1.1 m (F2, F3), not on a broken track.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Goes with [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]] (the tracker swapping two people's numbers) and [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]] (the 3 s stop).
