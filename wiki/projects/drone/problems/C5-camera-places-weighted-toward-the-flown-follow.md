---
title: >-
  C5: Camera places weighted toward the flown follow geometry
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C5
area: data-candidate
status: dropped
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-075-the-training-stills-hold-few-views]]"
    type: derived_from
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
blocked_by: ""
taken_into: "3.5, 3.6"
verdict_for: "3.5, 3.6"
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-17T15:29:19Z
summary: >-
  Viewpoints weighted toward the flown follow geometry (7-12 m, camera about 5 m up, the person walking away; finding 75 said 2-4 m, corrected by finding 79)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C5: Camera places weighted toward the flown follow geometry

**Status:** dropped (no effect in 3.5; 3.6.2 went back to the grid; verdict 2026-12-17) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version · **Who:** software (an agent can close it); waits for D1

## Candidate

Viewpoints weighted toward the flown follow geometry (7-12 m, camera about 5 m up, the person walking away; finding 75 said 2-4 m, corrected by finding 79)

## Evidence

Found 2026-12-09 18:10. finding 75: 9% of version 3.2's crops are from that geometry, 14 target back views

## Tested so far

export written and run (`tools/flown_viewpoints.py`, finding 79): on the 17 earlier follow runs, 7.1-11.6 m (5-95%), camera 4.7-5.6 m up, the back 80% of the time; `tools/audit/results/2026-12-09/flown_viewpoints_*.json`. The closed-loop runs with the classifier never followed long enough (0-31 s) to add to it
- 2026-12-17 ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]): the real wearer is mostly 200 to 550 px; 17% of version 3.6's crops are and 26% of version 3.2's. Carried on as [[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]] (row 3 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]]).

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: export ready; no generator reads it yet).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Dropped.** Half the camera places from the flown table made no difference on the still tests in version 3.5 (finding 118); version 3.6.2 went back to the even grid for the far and front views it had lost. The follow's own view is now [[projects/drone/problems/C26-no-close-views-of-the-wearer-from|C26]] (close, from behind; [[projects/drone/plan/data-version-3-7|3.7]] row 2), which asks for it directly.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-075-the-training-stills-hold-few-views|finding 75]], [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
