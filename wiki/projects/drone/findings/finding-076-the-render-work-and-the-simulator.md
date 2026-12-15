---
title: >-
  Finding 76: The render work and the simulator work collide on shared resources and learn each other's fixes late; they should share interfaces, not merge
category: projects
tags: [drone, finding, audit]
node: finding
id: 76
number: 76
status: recorded
when: 2026-12-09 18:20
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T08:26:30Z
summary: >-
  The render work and the simulator work collide on shared resources and learn each other's fixes late; they should share interfaces, not merge
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 76: The render work and the simulator work collide on shared resources and learn each other's fixes late; they should share interfaces, not merge

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

*Times corrected 2026-12-10 (problem P2): an evaluation with no output file of its own, so its time cannot be checked against one; the findings it draws on (68, 75) carry checked times.*

## What was found

**The render work and the simulator work collide on shared resources and learn each other's fixes late; they should share interfaces, not merge** (2026-12-09 18:20; evaluation from this day's record). What happened:

- (a) the AMD card is Gazebo's card (finding 68); an AMD render ran beside Gazebo at 10:10-10:40, Gazebo's driver failed and WSL refused every command from about 10:10 to 10:40; the render queue already declines to start AMD work while Gazebo runs, but Gazebo's start does not look for an AMD render, so the scene session had to ask by message to have the AMD process dropped.
- (b) Memory: WSL holds 24-30 GB while the simulator runs, so a fourth render process and Gazebo do not fit together (finding 65).
- (c) The Cycles persistent-data crash was known on the simulator side (the flight-playback renders crashed until it was turned off; comment in `env_video.py`) but not on the data side: the version 3.3 pilot crashed five times at 13:55-14:01 and the version 3.4 pilot three times at 16:04-16:06 before the same fix was applied (`batch_sizes.py`, from version 3.3 on).
- (d) The other way it worked: the scene session found the tipped-back heads in its flight render (finding 66).
- (e) Gazebo's lock checks use the colour identity on Gazebo's own people, so the trained classifier is scored only on the Blender video test; the flight playback (roadmap step 13) is the one place where flown motion and the classifier meet.
- (f) Finding 75: the stills do not follow where the drone flies. Recommended, not adopted: keep two sessions with their own files (`sim/shirt_render/` for the stills;
  - `sim/gazebo/`, `node/` for the simulator), and join them by four things: a marker file the render queue writes while an AMD process runs and `run_sim.sh` reads before starting (the reverse of the check the queue has); one list of render and simulator crashes with their workarounds that both read before rendering; a flown viewpoint file exported from Gazebo runs (range, height, the person's facing, speed) that the stills' camera search can weight toward (candidate 5); and the flight playback scored with the classifier after each data version and each flight-logic change, with its failures (lost locks, swaps, wrong follows) entered as candidates.
  - A confirm manoeuvre would need both sides at once: the back-view label rule (candidate 2) makes the classifier answer "can't tell" from behind instead of "not target", which is the answer such a manoeuvre would act on. One merged session would end the collisions by running one thing at a time, at the cost of the parallel work; the collisions above are fixed by the marker file and the shared crash list.
  - **Sequential testing against two concurrent sessions (2026-12-09 19:00, the owner's question; inference from this record, not measured).** Running one agent that tests in sequence (pilot render, training, the still and video scores, then the same classifier on flown paths, then the flown viewpoints and the flights' failures written back as candidates) is expected to improve the data iterations, because each step can then use the one before it: the faults that came late today (heads, finding 66; the flown geometry, finding 75; a classifier scored only off the flight loop, part (e)) sit on the links between the two kinds of work, not inside either.
  - A version would be judged on whether the lock stays on the target along flown paths, which is what the stills stand for; versions 3.2 against 3.1 (mixed) and the 3.3 pilot (level) were judged on crops and scripted video only. Running all the work in that one sequence is not expected to help: most of the simulator work (scene copies, geofence, GPS, patrol) and of the render work (generator and label code) does not need the other side, and would wait. So: two development sessions as now, and one sequential test chain run at the points where they meet, after every data pilot and after every change to the lock, follow or a confirm manoeuvre.
  - Limits: the flight playback is open loop (the flown path does not react to the classifier), and a closed Gazebo loop with the classifier would test Gazebo's people, which it was not trained on. **Three ways to put the classifier in the loop (2026-12-09 19:30).** (1) Closed loop in Gazebo: the node runs the classifier on Gazebo's own camera frames; fast, but Gazebo's people are not the ones it learned. (2) Flight playback (roadmap step 13): fly in Gazebo, then render the recorded drone and people paths in Blender and run the classifier and lock on those frames afterwards; the people are right, but the path does not react to what the classifier says.
  - (3) Closed loop with Blender's pictures: Gazebo and PX4 pause each camera frame while Blender renders it from the drone's pose. The rendering costs the same as playing the flight back (the scene session measured 44 s a frame at full quality and 11 s at half size with a quarter of the grass, about 2026-12-09 19:15), so at the node's 7.7 frames a second a minute of flight is about 1.4 to 5.6 hours of one process (estimate).
  - It needs things that do not exist: a Blender process that keeps the scene loaded and renders on request, a bridge that steps Gazebo frame by frame, and a node that takes its time from the simulator (it uses the wall clock, `std::chrono::steady_clock`, so a paused world would look like late frames and decaying evidence). **One session with background jobs:** an agent can run renders, training and simulator sets as background jobs with watchdogs (`render_batch.sh` already resumes after low-memory stops) and carry the chain on when each ends, so the chain does not need a second session.
  - The machine sets the pace (one NVIDIA card for renders and training, the AMD card for Gazebo), not the number of agents; a second session adds a second agent's attention for independent coding, and a narrower context that is summarized less often. **Decided by the owner (2026-12-09 19:45):** no Blender flight playback (option 2); Blender renders the training data and Gazebo, with good-enough assets and people ported from the renders, tunes the logic (option 1). One session owns the sequential test chain with background jobs (roadmap step 13 rewritten); the scene-copy session was asked to finish its running tasks and log its work in the wiki for the next agent.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
