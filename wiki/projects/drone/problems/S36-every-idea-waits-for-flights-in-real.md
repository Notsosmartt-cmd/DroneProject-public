---
title: >-
  S36: Every idea waits for flights in real time: no fast simulator of the follow logic
category: projects
tags: [drone, problem, simulator]
node: problem
id: S36
area: simulator
status: in-progress
track: software
found_in: R043
sources:
  - "conversation"
created: 2026-12-19T07:03:35Z
updated: 2026-12-19T07:04:15Z
summary: >-
  A fast simulator that runs the node's own code on a clock of its own, with a simple drone and a camera that answers from geometry and recorded errors. The owner's go 2026-12-19. Gazebo then confirms.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# S36: Every idea waits for flights in real time: no fast simulator of the follow logic

## Problem and evidence

Gazebo flies in real time: 49 flights an hour with four at once ([[projects/drone/findings/finding-252-how-fast-the-simulator-testing-went|finding 252]]), and a set of 8 or 12 says little about how often a program is good ([[projects/drone/findings/finding-253-a-passed-set-of-8-or|finding 253]]). Replays are quick, but the recorded drone does not react to the new program. Gazebo itself cannot simply be sped up: the node runs on the real clock and needs every picture drawn.

## Fix

The owner's go, 2026-12-19: build it. The node's own `main.cpp`, pipeline, tracker, lock and control code, not a line changed, with three things put in their place when it is built:
- **the clock:** one of its own, one thread at a time, so the same case gives the same flight every time;
- **PX4:** a simple drone behind the same calls, its answer to a command fitted to the Gazebo flights' logs;
- **the camera and the models:** the person's box, shirt answers and shoulders worked out from where everybody stands, plus errors drawn from recorded flights in the same situation (feet cut off, behind a wall, crouching, side on).

It does not replace Gazebo: it finds the cases that go wrong and compares programs on many flights; Gazebo confirms. It knows only the errors that were recorded, so a new model, figure or kind of scene still needs Gazebo first.

## Test and pass mark

Before it is believed: programs whose Gazebo results are known are flown on it with the same cases, and it must put them in the same order and show the same kind of faults. Flights used for that are not among those its errors were taken from.

## History

- 2026-12-19: found while looking at why testing is slow; prior work in [[references/drone-faster-simulation-testing-research]].
