---
title: >-
  The work order: two lists, software and hardware
category: projects
tags: [drone, plan]
node: plan
id: work-order
status: current
replaces: "the single work order of 2026-12-09 (one list of software and hardware together)"
sources:
  - "conversation:2026-12-09"
created: 2026-12-10T04:41:43Z
updated: 2026-12-10T04:41:43Z
summary: >-
  The open work is two separate lists: software, which an agent can close alone, and hardware, which needs the owner's hands. An agent plans from the software list's Ready section only.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# The work order: two lists

**Status:** current. Back to the [[projects/drone/drone-project-overview|project hub]]. All problems: [[projects/drone/problems/problems|the problems index]].

The open work is kept as two separate lists (the owner's rule, 2026-12-09), so that a plan to close the open software work never stops on something that needs the owner's hands.

- **[[projects/drone/plan/work-order-software|the software work order]]**: simulation, data, the node, the Raspberry Pi's software, records. An agent can close these alone.
- **[[projects/drone/plan/work-order-hardware|the hardware work order]]**: anything that needs the drone, the camera, a tool, a purchase or a flight. The owner's hands.

## The rules

1. Every problem page says who can close it (`track: software` or `track: hardware`) and, if it waits for something, what (`blocked_by`).
2. **An agent plans only from the Ready section of the software list** (`python -I tools/wiki_nodes.py list --ready`). Nothing on the hardware list, and nothing under the software list's two waiting sections, goes into an agent's plan or a round.
3. **A software problem never depends on a hardware one to be worked.** If part of it needs the drone or the owner, split that part into a hardware problem (an H page) and let the software part go on with the simulated or published value. The software page then says what it assumed, and the hardware page says which software page to revisit when the real figure exists.
4. When hardware work finishes (a delivery, a measurement, a flight), the hardware page is set done and the software pages it unblocks move from the waiting section to Ready.
5. `python -I tools/wiki_nodes.py health` checks all of this: a hardware or blocked item in the Ready section is a warning.
