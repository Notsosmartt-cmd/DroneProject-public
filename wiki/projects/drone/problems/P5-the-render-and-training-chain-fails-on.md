---
title: >-
  P5: The render and training chain fails on its own scripts
category: projects
tags: [drone, problem, records]
node: problem
id: P5
area: records
status: done
track: software
found_in: 2026-12-10
sources:
  - "conversation"
created: 2026-12-11T00:28:18Z
updated: 2026-12-11T08:24:50Z
summary: >-
  The render and training chain fails on its own scripts
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# P5: The render and training chain fails on its own scripts

## Problem and evidence

On 2026-12-10 the render, training and flight chain stopped five times on its own scripts, each found only when a later step failed, costing about an hour in all: `prepare_v3.py` and `video_queue.py` run under `python -I` cannot import their neighbour modules; `render_queue.py` stops under 10 GB free and exits 0 with the batch unfinished; pool v3.5 was agreed but still registered as allowed for nothing, so training refused it; a lane script called a shell function inside the guard's new shell; a Python edit on Windows wrote a bash script with Windows line endings, which bash in WSL rejects.

## Fix

A dry run of every step of a chain on a few stills right after the first ones render (prepare, train one epoch, score, export, one Gazebo set) before the long steps start; `render_queue.py` exits non-zero when it stops early; scripts that import the people next door say so at the top; Python edits to `.sh` files write Linux line endings.

## Test and pass mark

The next chain runs from pilot render to Gazebo round with no step failing on the chain's own scripts.

## History

- 2026-12-10: entered from the version 3.5 chain (findings 106 and 107, rounds R021 and R022).
- 2026-12-11 03:30: two of the five causes fixed. `prepare_v3.py` and `video_queue.py` put their own folder on the path, so they run under `python -I` (checked: both now get past their imports). `render_queue.py` exits 3, not 0, when it stops for low memory with the batch unfinished. Also fixed during the chain: the guard's lane helper (scripts call the guard directly, not a shell function), the video search's clearance rule (finding 113) and the damaged progress and truth files left by the PC's stops. Left: the dry run of a whole chain on a few stills before its long steps.
- 2026-12-11 03:35: done. `tools/chain_dry_run.sh RECIPE [SIZE]` checks in about two minutes, with the real tools on the smallest input: Linux line endings in every bash script; the guard; the recipe builds (a pool not allowed for its split is refused, checked with version 3's recipe); the preparation and the queues import under `python -I`; one seed trains one epoch (`SCOREBOARD_DRY_RUN=1` in `tools/audit/scoreboard.py`, run name `<recipe>_<size>_dryrun`); the Pi answers for the export; the Gazebo gates. Passed on the version 3.5 pilot recipe. It runs after the first stills and their crops, before the long steps (`wiki/projects/drone/plan/iteration-loop.md`, station 2).
