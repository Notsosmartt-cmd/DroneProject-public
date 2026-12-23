---
title: >-
  F25: The height correction stops at 2 m and the real barometer went further
category: projects
tags: [drone, problem, follow]
node: problem
id: F25
area: follow
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-20T17:42:44Z
updated: 2026-12-20T17:42:44Z
summary: >-
  The height correction stops at 2 m and the real barometer went further
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# F25: The height correction stops at 2 m and the real barometer went further

## Problem and evidence

On the first real follow ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]) the barometer read 2.2 m too low at the landing. `VisualHeight` (`node/src/control/altitude_hold.hpp`, `max_bias_m` 2.0) corrects the height from the picture by 2.0 m at most. The limit was reached at 83 s and for good from about 104 s.

**Corrected 2026-12-20, afternoon:** this page first said the drone then stood too high. By the video it did not: 2.0 m, as asked. The picture height it wanted to follow was itself wrong by the camera angle ([[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]]), and the stop kept the drone from going lower than it should. With the angle put right the limit may still be too small: the barometer was wrong by 2.2 m.

## Fix

Not chosen. **Not before [[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]]:** a larger limit with the wrong angle would bring the drone down towards the wearer's head.

## Test and pass mark

After F27: in the simulator with a barometer drifting 3 m low and, in other flights, 3 m high: never under 1.0 m over the head, in the band as often as without the drift; the standard sets no worse.

## History

- 2026-12-20: found in the first real follow; corrected the same day after measuring the video.
