---
title: >-
  S18: Give Gazebo runs versioned scenarios and isolated output directories
category: projects
tags: [drone, problem, simulator]
node: problem
id: S18
area: simulator
status: done
track: software
sources:
  - "conversation"
created: 2026-12-13T03:17:19Z
updated: 2026-12-13T03:25:52Z
summary: >-
  Give Gazebo runs versioned scenarios and isolated output directories
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# S18: Give Gazebo runs versioned scenarios and isolated output directories

## Problem and evidence

[[projects/drone/rounds/R032-reproduce-gazebo-outcomes-and-audit-truth-joins|R032]] can compare historical attempts. A future run still needs a machine-readable scenario contract and an attempt record from launch through scoring.

## Fix

Implement the scenario, launcher and compare portions of [[projects/drone/plan/gazebo-simulation-execution|G1]]. Reuse the existing Gazebo and PX4 launchers. Start with manifest validation and a dry-run test.

## Test and pass mark

Validate profile, world, actor and version metadata. Refuse reused output directories. Capture failed attempts and only clean up processes started for the run. Demonstrate a matched comparison from identical scenarios and flag mismatching provenance.

## History

- 2026-12-12 — [[projects/drone/rounds/R033-add-versioned-scenarios-and-isolated-gazebo-attempts|R033]] verified schema, manifest comparison, two live captures and scoped process cleanup. [[projects/drone/problems/S19-establish-matched-gazebo-baselines-with-camera-aware|S19]] carries the baseline suite and camera-aware scoring.

- 2026-12-12 — Opened as the follow-on to S17.
