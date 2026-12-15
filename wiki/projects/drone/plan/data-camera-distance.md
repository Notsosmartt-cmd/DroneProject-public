---
title: >-
  Camera distance in the training data
category: projects
tags: [drone, plan, data]
node: plan
id: data-camera-distance
sources:
  - "local: tools/audit/distance_report.py"
  - "local: tools/audit/results/2026-12-10/distance_v32_v33.txt"
created: 2026-12-10T13:48:04Z
updated: 2026-12-10T13:48:04Z
summary: >-
  The owner's decision (2026-12-10): training stills keep a range of camera distances, weighted toward the follow's own geometry, and every data version reports its camera distances against the follow and its scores by distance.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Camera distance in the training data

**Status:** current (the owner's decision, 2026-12-10). Back to the [[projects/drone/drone-project-overview|project hub]]. Related: [[projects/drone/plan/follow-goal|the follow goal]] (2.5 m behind at 2 m up), [[projects/drone/plan/data-version-3-5|data version 3.5]].

## The decision

- **The camera distance in the stills is variable, weighted toward the follow.** Not only the follow distance: in Gazebo the person was 1.1 m away at a dead stop, 2.7-2.8 m most of the time, 4-4.6 m after a turn-back and up to 35 m at the start; the height wanders with the barometer; the later checkpoints (boundary patrol, search, trees) see the wearer small and far. One fixed geometry would also let a model lean on size and framing instead of the shirt.
- **Weighted toward where the drone actually is:** from version 3.5, half the camera places come from the table of what the drone flew in Gazebo at the goal (`sim/shirt_render/flown_v35.json`, rebuilt by `flown_table.py` when the follow changes), the other half from the viewpoint grid with its near band (1.5-28 m, 1.5-13 m up, every 30 degrees of facing).
- **The goal itself:** 2.5 m behind at 2 m up, which is 3.2 m from the camera and a person about 570 px tall through the AI Camera.

## What is tracked, every data version

`python -I tools/audit/distance_report.py OUT.txt <pool>/<batch> --model <scoreboard name> <size>` reports, for each batch:

1. the share of the wearer's crops in each band of distance from the camera (0-2, 2-3, 3-4, 4-6, 6-10, 10-20, 20 m+) beside the share of follow time the drone spent there, and the camera height the same way;
2. the wearer's back views by distance (the follow sees the back about 80% of the time);
3. each model on the test split by distance band: the wearer called target / not target / can't tell, and everyone else called target.

The report goes in the version's MANIFEST results and in a finding; the rule is in `docs/DATA_POOLS.md` ("When a new version is made").

## Where it stands

| Data | Follow time at 2-4 m from the camera | Wearer's crops at 2-4 m | Wearer's crops at 10 m and farther |
|---|---|---|---|
| the follow (Gazebo, the goal) | 74% | - | - |
| version 3.2 batch a (the classifier flying now) | - | 2 of 877 (0.2%) | 70% |
| version 3.3 pilot | - | 0 of 332 | 79% |
| version 3.5 pilot (rendering) | - | to be measured | to be measured |

So the classifier flying now has never been trained or tested at the follow's distance; it holds the close follow because it answers "can't tell" from behind, and the torso crop confirms the back there. On the test split it reads the wearer 53-78% of the time from 4 to 20 m (`tools/audit/results/2026-12-10/distance_v32_v33.txt`).

## Open

- [[projects/drone/problems/C23-near-camera-places-are-measured-to-the|C23]]: the near places are measured to the group, so the wearer stands 3.3-4.8 m away in stills meant to be 2.5-3 m.
- [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]]: the near views themselves (version 3.5 row 1), [[projects/drone/problems/C5-camera-places-weighted-toward-the-flown-follow|C5]]: the flown places (row 2).
