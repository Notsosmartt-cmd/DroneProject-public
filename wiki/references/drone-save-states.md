---
title: The drone's save states, labelled 1 to 4
category: references
tags: [drone, rollback, state]
sources:
  - "local: data/save-states/README.md"
created: 2026-12-21T09:40:00Z
updated: 2026-12-21T09:40:00Z
summary: >-
  Where each saved state of the real drone is kept, what it holds, how it flew and how to roll back to it; the index for agents before any change or rollback
provenance:
  extracted: 0.9
  inferred: 0.1
  ambiguous: 0.0
base_confidence: 0.9
lifecycle: draft
lifecycle_changed: 2026-12-21
---

# The drone's save states

The full index with the commands is `data/save-states/README.md`; each state has its own folder there, on the Pi in `~/save_states/` (with `rollback.sh`) and on B: in `DroneProject-SaveStates`. The owner asked for them on 2026-12-20 and 2026-12-21: a named state before every change to the drone, labelled, so an agent can go back.

| # | Name | What it is | How it flew |
|---|---|---|---|
| 1 | `first-follows-2026-12-20` | as first flown, nothing changed | steady follow but far (about 4.4 m) and at head height ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]], [[projects/drone/findings/finding-280-the-second-real-follow-a-feeder|finding 280]]) |
| 2 | `before-angle-fix-2026-12-20` | 1 plus the 60 s search and the battery setting | not flown as such |
| 3 | `angle-fix-flown-2026-12-20` | 2 plus the camera-angle fix and the box shift | over the head, distance right ([[projects/drone/findings/finding-283-the-first-real-follow-with-the|finding 283]]) |
| 4 | `system-log-2026-12-20` | 3 plus the video standard and the system log; the set flown last | loses the wearer under the picture near by, climbs and searches ([[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]]) |

Later states are added to the index as they are made. Before loading anything: a new state. After any rollback: `python tools/pi_bench/known_good.py data/known-good-<state>`.
