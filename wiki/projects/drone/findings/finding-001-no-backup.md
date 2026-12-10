---
title: >-
  Finding 1: No backup
category: projects
tags: [drone, finding, audit]
node: finding
id: 1
number: 1
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  No backup
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 1: No backup

*Section of the audit: A. Work at risk.*

## What was found

**No backup.** The repo has no git remote. The last commit is 2026-12-05 00:08. Everything since exists only in the working tree: all of `node/src/vision/` (the detector, tracker, identity check and lock), `vision_replay`, `frame_sender`, the video test code (`env_video.py`, `video_eval.py`, `video_queue.py`, `video_finish.py`, `video_compare.py`), the phase 6-8 test scripts and the build tracker. [[references/drone-data-versions]] records at least five whole-PC crashes on 2026-12-04 and 2026-12-05.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
