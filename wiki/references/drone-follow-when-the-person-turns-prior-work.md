---
title: >-
  When the followed person turns round: what others do
category: references
tags: [drone, follow, research, safety, prediction, px4]
sources:
  - "https://arxiv.org/html/2509.10796v3"
  - "https://arxiv.org/html/2510.17525v1"
  - "https://docs.px4.io/main/en/flight_modes_mc/follow_me.html"
  - "local: PX4-Autopilot v1.18 FlightTaskAutoFollowTarget"
  - "https://mdpi.com/2076-3417/9/3/361"
  - "https://pmc.ncbi.nlm.nih.gov/articles/PMC7363920/"
  - "https://mavicpilots.com/threads/active-track-can-someone-review-this-quick-clip-and-tell-me-what-i-did-wrong.20848"
  - "https://arxiv.org/html/2312.17215v1"
  - "https://arxiv.org/pdf/2409.15633v1"
  - "https://www.mobileye.com/technology/responsibility-sensitive-safety/"
  - "https://arxiv.org/html/2409.01768v1"
created: 2026-12-19T14:40:00Z
updated: 2026-12-19T14:40:00Z
summary: >-
  Read 2026-12-19. Nobody found who solves a turn towards a close follower outright. What others do: circle round instead of flying straight (PX4), keep room by speed (cars), predict where the person is out of view, read the shoulders, stay to one side (DJI users).
provenance:
  extracted: 0.65
  inferred: 0.3
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# When the followed person turns round: what others do

Looked up on 2026-12-19 for [[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]], at the owner's request. R: read (mostly in its web version, by a reading helper; figures were not readable); S: from search results only, so second-hand.

## The short answer
No source found that solves "the person turns and walks back at a follower 2.5 m away". Sharp turns and U-turns are named as hard for followers everywhere. Five remedies come back:

| Idea | Who | For our drone |
|---|---|---|
| **Predict them while out of view** and look there | drone avoidance with a step for people out of view (S, arXiv 2409.15633) | not done until now: it looked right round. First to try |
| **More room with more speed** | cars: the safe distance grows with speed, reaction time and braking; for oncoming traffic both sides count (S, the responsibility-sensitive model) | the braking rule counts their stopping dead, not their coming back |
| **Circle, do not fly straight** | PX4's own follow mode (R, source): moves round the target on a circle, limited in speed and jerk; ignores the target's heading when they go slower than 1 m/s; climbs at 0.5 m/s in an emergency | stepping aside is the beginning of it |
| **Read the body** | people's shoulders turn about 100 ms before their path does, the head about 240 ms (37 to 445) (R) | the shoulders are read already; the head would give some 0.1 s more |
| **Stay to one side** | DJI users: the drone loses whoever walks under it; fly beside the path, not over it (S, forum) | a side offset of some degrees; changes what the shirt check sees |

## Details worth keeping
- **Follow-Bench (R, arXiv 2509.10796):** ground robots, 16 kinds of walks, U-turns among them; following distance 1.5 m by default, 1.0 to 2.5 tried. Following from behind did better on success than from the side. Planners that plan ahead were safer, and their braking "compromises responsiveness to abrupt target maneuvers": the same trade as ours. Nothing on a person who comes back at the robot.
- **HumanMPC (R, arXiv 2510.17525):** a drone among people that only ever takes a step from which a collision can still be avoided, whatever the person does next: 100% safe runs, 84 to 88% for simpler distance rules. One real test, 3 m reference, never nearer than 2.4 m. Needs a depth camera and a Jetson Orin NX; people walking at the drone are not reported.
- **PX4 follow me (R):** default and least height 8 m, distance 8 m, meant for GPS. Not for 2.5 m.
- **Safety filters (S, arXiv 2312.17215 and others):** a last step that changes the follower's command as little as needed to keep the distance safe. Our braking rule is a simple one of these.
- **Comfort (S, arXiv 2409.01768, 18 people, 450 mm quadrotors):** nearer than 2 m is uncomfortable, 2 to 3 m moderate, over 3 m fine. The 2.5 m goal lies inside the middle band.

## Left out
Work about chasing or meeting other aircraft.
