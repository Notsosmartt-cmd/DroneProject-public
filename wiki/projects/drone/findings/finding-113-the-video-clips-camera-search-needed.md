---
title: >-
  Finding 113: The video clips' camera search needed more air than the follow has
category: projects
tags: [drone, finding, audit]
node: finding
id: 113
number: 113
status: recorded
sources:
  - "conversation"
created: 2026-12-11T01:24:39Z
updated: 2026-12-11T01:24:39Z
summary: >-
  The video clips' camera search needed more air than the follow has
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 113: The video clips' camera search needed more air than the follow has

*2026-12-10 19:00-20:16, while rendering video test set 2 ([[projects/drone/problems/C6-a-second-video-test-set-with-the|C6]]).*

## What was found

Three faults kept video test set 2 from placing its clips, all before any frame was rendered:

1. **A rule set for the old follow.** `env_video.py` rejected any camera place with less than 2.0 m between the camera and the ground below it. Set 1 flew the camera 5 m up; set 2 flies the goal follow at exactly 2.0 m over the person's feet, so wherever the ground rose at all the place was rejected. Desert Highway found no place in 6,000 tries for two clips; Summer Garden ruled out about 10 places a minute. With 1.2 m the desert back-hold clip planned in one try and five clips planned in 20 minutes.
2. **A file cut off by the PC's stop at 03:18:** the back-hold clip's search progress was 25 NUL bytes, and every later plan failed reading it; a damaged file now restarts the search.
3. **`video_queue.py` under `python -I`** cannot import its neighbour `render_queue.py` (the same fault as `prepare_v3.py` earlier that day, problem P5).

The close-crossing clip was moved from Desert Highway to Summer Garden before the rule was found; nothing had been rendered, so the set is unchanged as a test.

## Record

- Logs: `sim/shirt_render/synthetic_data/videotest_v2_2026-12-10_goal_follow/logs/`; the fix in `env_video.py` (`_find_place`, "at least 1.2 m of air under the camera").

## Leads to

[[projects/drone/problems/D8-the-goal-follow-clips-find-no-camera|D8]] (done once all eight clips plan); a rule written for one follow geometry should be checked when the profile changes (the flight profile, `sim/flight_profile.json`).
