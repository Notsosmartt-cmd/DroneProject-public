---
title: >-
  R031: Audit real and rendered coverage and specify paired Blender scenes
category: projects
tags: [drone, round, data]
node: round
id: R031
seq: 31
kind: data
status: done
call: adopted
prev: "[[projects/drone/rounds/R030-target-answers-capped-after-a-doubt]]"
next: "[[projects/drone/rounds/R032-reproduce-gazebo-outcomes-and-audit-truth-joins]]"
sources:
  - "conversation"
created: 2026-12-13T03:14:35Z
updated: 2026-12-13T03:16:35Z
summary: >-
  Audit real and rendered coverage and specify paired Blender scenes
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R031: Audit real and rendered coverage and specify paired Blender scenes

## What changes and why

Add a reproducible audit of the reviewed phone crops and saved Blender crop indexes for D12. Specify controlled scenes that can distinguish rendering, visibility and labelling problems.

## How it is judged

Reconcile the reviewed IDs, hashes, source timestamps and box geometry. Count by label and size. Flag missing matches and retained stills spanning splits. Specify controls and rejection criteria for the first Blender comparisons.

## What ran

`tools/audit/real_render_coverage.py` compared v3.2 a, v3.3 pilot1, v3.5 pilot1 and v3.5 val1. The output contains all 53 ambiguous crops on a contact sheet without predictions. Inspect examples by stable ID before revising any labels. The assistant reviewed the sheet with knowledge of the original report, so this was not independent annotation.

## Results

202 reviewed IDs and hashes reconciled, with 4,493 additional proposals kept separate. All retained files existed and no retained scene/still crossed splits within its batch. This check does not establish cross-batch near-duplicate exclusion. Source recording sessions are unverified. The files stay reference-only.

| Synthetic batch | Retained crops | Stills with a retained crop | Rejected for overlap | Real crops without a same-label held-out size-band match |
|---|---:|---:|---:|---:|
| v3.2 a | 4,185 | 1,501 | 167 | 0 |
| v3.3 pilot1 | 1,521 | 550 | 40 | 55 |
| v3.5 pilot1 | 1,721 | 609 | 102 | 0 |
| v3.5 val1 | 1,549 | 564 | 79 | 202 (validation-only search has no test candidates) |

Size-band matches can reuse a rendered image. A match establishes neither pose nor visibility equivalence. The real audit leaves unknown pose, heading, light and obstruction explicit in the CSV. On the ambiguity sheet, 2642/0240 is clipped at the edge, 2643/0104 bends behind play equipment, and 2645/0030 faces away with arms spread. Mall crops include railing cover and motion blur. Borderline sleeve views such as 2645/0042 need another reviewer. These examples support separate controlled tests for clipping, geometry, pose and optical degradation.

| Paired scene | Fixed control | Independent change | Measurement and rejection |
|---|---|---|---|
| Playground rail, 2643/0104 | Same bent pose, ground, camera and colour pass | Add one opaque rail between camera and actor in clear, partial and full-cover positions | Save four colour/ID pairs. Require visible print to decrease as its covered area increases and reach zero at full cover. Reject if mask and RGB disagree. |
| Park edge, 2642/0240 | Same distance, pose, lighting and angular pixel scale | Shift horizontal framing a measured fraction of frame width, then repeat in portrait | Record visible sleeve area and detector proposal by shift. Reject mismatched pixel scale or any label based on an off-frame print. |
| Parking lot turn, 2645/0030 and /0042 | Same rig, motion phase, camera and light | Compare original rigged sleeve against corrective elbow deformation, then lock the geometry and test blur separately | Compare print-bearing area, penetration and classifier evidence at 192 px. Reject deformations with visible clipping, print stretching or colour/ID divergence. |
| Dappled shade, 2642/0367 | Same shirt, pose and exposure settings | Toggle a canopy shadow while preserving light direction | Measure local print contrast and clipped values. Reject a change if the effect depends on shifting exposure or camera response between the pair. |
| Foreground person, 2642 selected overlapping views around 90–135 s | Same target, path and camera | Include a separate crossing actor in an evaluation sequence | Report both actors’ visible masks and crop rejection at the existing overlap threshold. Keep C10 deferred for training. |

Use paired PNGs, a scene manifest with exact seed and a row per condition. The generator, training recipe and render version decision stay with D1.

## Call

Adopt the read-only audit and paired specifications as the pre-pilot inputs. The artifact establishes coverage and traceability. Pilot rendering and model evaluation remain separate work.

## Problems touched

[[projects/drone/problems/D12-compare-real-and-synthetic-coverage-before-the|D12]].

## Outputs

`sources/downloads/real_coverage_r031/` contains `summary.json`, `coverage.csv`, `size_matches.csv`, `reviewed_verified.csv`, `paired_examples.jpg` and `uncertain_blind.jpg`. The contact sheets contain private images and stay local.
