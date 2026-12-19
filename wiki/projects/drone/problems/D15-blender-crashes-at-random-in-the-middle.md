---
title: >-
  D15: Blender crashes at random in the middle of a render run
category: projects
tags: [drone, problem, data]
node: problem
id: D15
area: data
status: waiting
track: software
found_in: version 3.6
blocked_by: "S9"
sources:
  - "conversation"
created: 2026-12-16T00:24:56Z
updated: 2026-12-19T13:44:39Z
summary: >-
  Blender crashes at random in the middle of a render run
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# D15: Blender crashes at random in the middle of a render run

**Status:** being tested by the renders of data version 3.7.

## Problem and evidence

A render process stops with `EXCEPTION_ACCESS_VIOLATION` after one to a few stills. The crash report of 2026-12-15 puts it inside Cycles (`BlenderSync::sync_object`, reading a property of an object that is not there), not in the project's code.

| Batch | Logs with the crash |
|---|---|
| v3.1 a | 33 of 155 |
| v3.3 pilot1, v3.4 pilot1, v3.5 pilot1 | 3 of 33, 2 of 14, 2 of 36 |
| v3.6 calib | 2 of 18 |

No picture is lost: the queue starts the run again and the same seeds finish. The cost is time. The stills before the crash have nothing in common (weather, shape, number of people, covered or not).

## Fix

None yet. Worth a look if a full batch is to run overnight: a newer Blender build, or the crash report sent to its makers by the owner.

## Test and pass mark

A batch of 600 stills with no crash in its logs.

## History

- Found 2026-12-15 while version 3.6's calibration batch was rendered. Present since version 3.1.
- 2026-12-15, later: seven crashes in version 3.6's pilot; and one run stopped on a name that changed between two reads, which points at the PC's memory ([[projects/drone/problems/S9-programs-crash-on-this-pc-under-load|S9]]) more than at Blender.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); its renders are the test of this one.
- 2026-12-18, 04:44: none in version 3.7's smoke test and calibration batch (182 stills); the first in its first batch at 04:43 (grassland, the second still of a run, two processes, 24 GB free). The same place in Blender (`BlenderSync::sync_object`, a property read through an empty pointer). The run's log ends with `RNA_pointer_get: Object.cycles not found` (the renderer's own settings of an object), but that line stands in only 6 of 52 earlier crashed logs (versions 3.1 to 3.6.2), so it is no steady sign. Version 3.6.2's first batch had 10 crashed logs of 159. The report is kept in `sim/shirt_render/runs/crashes/` (Blender overwrites its own). The queue started the run again.
- 2026-12-19: version 3.7's first batch (1,748 stills, 2026-12-18) ended 48 runs in a Blender crash, 2.7 for each 100 stills; every one was made again from its seeds and no picture was damaged. The cause stays with S9.
