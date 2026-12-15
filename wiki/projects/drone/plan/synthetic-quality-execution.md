---
title: Synthetic data improvement plan
category: projects
tags: [drone, plan]
node: plan
id: synthetic-quality-execution
status: current
sources: ["conversation:2026-12-12"]
created: 2026-12-12
updated: 2026-12-12
summary: Synthetic data improvement plan with evidence, deliverables and acceptance tests for the next agent.
base_confidence: 0.8
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Synthetic data improvement plan

**First assignment.** Build a read-only coverage report and a paired scene specification from the existing files. Keep the current synthetic-only baseline frozen. This handoff supplements [[projects/drone/plan/data-version-3-6|the 3.6 proposal]]. D1 still awaits the owner's choice of bundle. No new pool, version, model or render run is authorized by this page. C10 remains deferred. Existing work can proceed through the inventory and design steps.

## 1. Establish what the model sees

The three existing base recipe views passed the split provenance check in [[projects/drone/findings/finding-169-saved-classifier-recipes-match-their-split|169]]. Reuse `tools/audit/recipe_split_audit.py` for unfiltered classifier views and inspect similarity candidates before classifying them as leaks.

Capture metadata puts all six clips with reviewed crops on the same day. Keep all 202 as one reference group. Use a newly captured day for an independent field evaluation. The audit command and source files are recorded in [[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|166]].

- Read [[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|166]], [[references/drone-real-footage-blender-review|the Blender review]] and [[projects/drone/findings/finding-167-the-version-3-5-scoreboard-used-155|167]]. Start with the saved IDs and checksums. Keep the 202 reviewed crops separate from 4,493 automatic proposals. Keep private images local. For 2642 rotate extracted frames as specified in 166. Never apply the old single-wearer importer to crowds.
- Write a proposed `tools/audit/real_render_coverage.py` that joins by video, second and box ID. Output local CSV and contact sheets for real and synthetic examples grouped by crop height, edge cut, pose, front/side/back, visible print, lighting and obstruction. Mark unknowns. Review the 41 uncertain-to-negative cases plus matched agreements without exposing predictions. Record disagreements separately. Use clips for timing and individual people for overlap. Never derive identity from a predicted class.
- Audit the actual recipe view and scoreboard entry for each control. Count separate stills, unique source sessions and distinct scenes alongside crops. Protect test scenes and skies, group related real recordings by day and venue, check exact and near duplicates. Treat footage used for design as development reference. No real-data training is planned.
- Deliver a missing-coverage table, paired images and a hypothesis per failure. Begin with the 2643 playground vs 2645 parking lot difference. Match size and view before attributing it to light, cloth or pose. Stop if joins, split provenance or image orientation are unresolved.

## 2. Specify controlled Blender tests

For each row below, use fixed body, motion phase, camera, scene and random seed except for the factor being tested. Save baseline and candidate colour, depth, visible-person and print masks, detector boxes, padded crops, label reasons, rejected examples and seconds per frame. Use the same pose and deformation in every pass. Paths below start at `sim/shirt_render/`.

| Order | Change and implementation | Check before advancing |
|---|---|---|
| 1. Framing and labels | In `camera_model.py`, `viewpoints.py` and `env_render.py` compare current landscape framing with C24 portrait at matched angular size. Include near views and separate left, right, top and bottom controls. Vertical cuts dominated across five matched Gazebo seeds in [[projects/drone/findings/finding-172-saved-render-framing-underrepresents-the-edges|172]]. Separately replay 30 vs 80 px back rules on the same masks. | Show retained class counts and misses by edge and view. Check the label at actual classifier resolution. Keep 14/155 validation distinction visible. |
| 2. Solid cover | Build a post, rail, slide edge and trunk in the scene composer. Move each between camera and actor through clear, partial, full and clear views. Use 2643 and 2648 for reference. | Inspect visible pixels of each sleeve and heart separately. A fully hidden print must leave no visible print pixels. Count detector misses separately from dropped crops. |
| 3. Bodies and motion | In `people.py`, `poses.py` and `env_video.py` compare MPFB proportions, shoulder rotation, hand contact and hair cover. Use 2645 turns and 2643 bends. Check foot plants, weight transfer, elbow twisting, stair contact and transitions frame by frame. | Record planted-foot drift, cloth penetration and contact errors. Reject worsening motion. Vary body and hair independently of clothing across classes. |
| 4. Cloth and textures | Preserve the original measured garment and lettering. Compare flatter colour maps against baked folds, then add elbow and waist corrective shapes. Compare with a short cached cloth simulation before choosing a cheaper approximation. Share material changes across matching tops. | Check sleeve seam, print stretch, cuffs and hem against 2645 at model size. Repeat blank-shirt and alternate-print controls to catch fabric shortcuts. |
| 5. Lighting | Pair 2642 tree shadows, 2645 dusk and 2646 indoor bounce with Cycles sun, sky, area lights and floor reflectance. Apply the measured camera response once, independently of lighting. | Compare shadow edges, clipped highlights and local print contrast at matched sizes. Keep phone exposure separate from camera calibration. |
| 6. People crossing | Use 2642 at 90–135 s to specify a separate evaluation sequence with foreground and background paths. Log per-person visibility and who owns each print. | Report overlap in reference and detected boxes, unmatched targets and exclusions above 20%. [[projects/drone/findings/finding-178-a-foreground-look-alike-can-remove|178]] found different outcomes for these counts under the same crossing. Training exclusions: the rule in [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]], row 8 of [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]], once the version is agreed. |

## 3. Pilot and decision

After bundle approval, follow [[projects/drone/plan/iteration-loop|the iteration loop]]. Record each proposed change and control in the new manifest, register the pool and add explicit generator support to `batch_sizes.py` (currently through v3.5). Use the RTX guard, smoke test, `check_id_pass.py`, calibration, standard pilot and separate validation batch. Run `tools/chain_dry_run.sh` after the first prepared images. Do not overwrite prior outputs.

1. Check labels, overlap exclusions and leakage using the audits in `docs/DATA_POOLS.md`. Reject any cross-split overlap or failed mask check. Track counts by class and condition, especially labels lost to ambiguity.
2. Compare the frozen v3.2 control and size-matched v3.3 and v3.5 pilots at 192 px over the same five seeds. Use `tools/audit/scoreboard.py` and `operating_point.py`. Choose thresholds on validation only. Report per-seed range, area under curve, recall at 2% and 5% wrong accepts and per-condition denominators. Isolate each change by paired render or recipe removal as applicable.
3. Apply the 3.6 proposal's marks, including threshold spread below 0.05 and alternate-print acceptance below 10%. Require better performance on the intended failure slice without losing the matched baseline on existing tests. If seed spread obscures the gain, record needs data. Report sparse groups without a pass claim.
4. Run the established video sets including set 2 through `tools/score_video_node.sh`, then [[projects/drone/plan/gazebo-simulation-execution|the simulator regression suite]] with the same models. Archive the manifest, scores, failure examples and cost under the round ID. Record adopted, rejected or needs data. Stop before a full batch unless the pilot clears the project's scaling rule.

Keep the broad v3.2 test as an operating-point check. On the saved v3.5 checkpoints, a threshold chosen only on validation lowered wrong accepts to 1.87% on the pilot test and 3.93% on the broad test. Recall also fell. The thresholds and denominators are recorded in [[projects/drone/findings/finding-173-a-validation-only-2-percent-cap|173]].

Report definite alternate-print negatives separately from ambiguous crops. At the capped threshold the broad test still accepted 46.5% of the definite alternate-print negatives. At 2–4 m, the pilot test has five such crops and the separate validation batch has nine definite targets among its 155 total targets. Count distinct stills and scenes in each near slice before using the pilot to judge C22 or near target retention. [[projects/drone/findings/finding-180-the-validation-cap-leaves-the-broad|180]].
