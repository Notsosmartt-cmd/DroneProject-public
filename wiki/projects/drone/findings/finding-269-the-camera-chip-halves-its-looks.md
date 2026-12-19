---
title: >-
  Finding 269: The camera chip halves its looks above 14 pictures a second and two flight videos cost the follow nothing
category: projects
tags: [drone, finding, audit]
node: finding
id: 269
number: 269
status: recorded
sources:
  - "conversation"
created: 2026-12-19T16:53:24Z
updated: 2026-12-19T16:53:24Z
summary: >-
  Above 14 pictures a second the camera's chip answers for only every second to fifth picture: 8.7 looks a second at 15, 6.9 at 30. So the flight videos run at 14. Both videos together: looks 14.0 a second as without them, the Pi 46% busy instead of 32%, 44 degrees.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 269: The camera chip halves its looks above 14 pictures a second and two flight videos cost the follow nothing

## What was found

The owner, 2026-12-19: two videos of every flight, a clear one (30 pictures a second expected) and one with the boxes, in little space, from every take-off on, automatic or by hand.

**The camera's rate** (25 s each, the turned detector on the chip):

| Asked | 14 | 15 | 20 | 24 | 28 | 30 |
|---|---|---|---|---|---|---|
| Pictures a second | 14.0 | 14.9 | 20.0 | 24.0 | 28.0 | 30.0 |
| **Looks for people a second** | **14.0** | 8.7 | 10.0 | 8.0 | 7.0 | 6.9 |

One camera feeds both, so a clear video at 30 would halve what the follow sees. It stays at 14, the rate every follow was tested at.

**The recorder** (`node/src/vision/flight_recorder.*`, `flight_videos` in `pi-follow.txt`): starts when the motors are armed, whoever armed them, ends 5 s after they stop. `clear.ts` 960 x 1280 and `detect.ts` 480 x 640, H.264 by the Pi's own encoder chip, at most 5 and 1.5 Mbit/s, in processes of their own at low priority; when an encoder is late, pictures are left out of the video, never out of the follow.

| | Without | With both videos |
|---|---|---|
| Looks a second, longest gap | 14.0, 0.081 s | 14.0, 0.076 s |
| Turns of the control loop in 60 s, longest | 1200, 0.060 s | 1200, 0.218 s (once) |
| The whole Pi busy | 32% | 46% |

- Six minutes as it starts on the drone: 14.00 looks a second, longest gap 0.083 s, 44 degrees, never throttled; 89 and 14 MB, so about 17 MB a minute indoors. At the full rate it is 49 MB a minute, 200 MB for a 4 minute flight; 15 GB are free.
- Cut off as by a pulled battery (kill -9 on everything): both files play to the cut, 24.8 s of about 25.

## Not shown

Pictures of people outdoors, the Pi on the drone's battery, and shaking.

## Record

- The Pi, 2026-12-19, 11:23 to 11:53, adapter power.
