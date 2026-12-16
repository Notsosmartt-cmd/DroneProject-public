---
title: >-
  L17: The lock flips many times a second between two tracks of the same person
category: projects
tags: [drone, problem, lock]
node: problem
id: L17
area: lock
status: found
track: software
found_in: L16
sources:
  - "conversation"
created: 2026-12-16T15:35:48Z
updated: 2026-12-16T15:35:48Z
summary: >-
  The lock flips many times a second between two tracks of the same person
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# L17: The lock flips many times a second between two tracks of the same person

## Problem and evidence

In the real clips the lock passed from one track to another because the first was "empty" 127 times in 20 minutes: 66 on the playground, 27 and 12 in two mall clips, 22 in the park ([[projects/drone/findings/finding-217-on-the-real-clips-the-lock|finding 217]]). Looked at in three places:

- **Two boxes on the wearer**, the whole body and the upper half (playground, 30 s: 89 x 199 and 69 x 94 px at the same place). Both earn evidence. Each time one is missed in a picture the lock goes to the other, and back.
- **Two tracks, both unseen** (mall, 86 s): the lock goes back and forth between them in each picture.

Each swap makes the follow forget its distances (`follow.reset()` on a new track), and the half-size box gives a distance about twice too great. In the simulator the detector puts one box on the figure, so no flight has shown it.

## Fix

Not decided. In order: never replace an empty track by one that is itself unseen in this picture; treat a box that lies inside the locked one as the same person, not as another track; go back to the whole body when it is seen again.

## Test and pass mark

`bash tools/audit/real_lock.sh NAME BUILD`: swaps under 10 in all clips, the share on the wearer not lower, the seconds on somebody else not more. Then the crossing flights unchanged. The clips are one day, so the rule is chosen by reason, not tuned on them.

## History

- Found 2026-12-16 while L16 was run. Not weighed against the list yet.
- 2026-12-16, 11:50: 26 settings compared ([[projects/drone/findings/finding-218-the-lock-stops-flickering-when-it|finding 218]]). Chosen: the lock passes only to a track in view, after 0.5 s without a box. 127 swaps to 26, the wearer followed as much as before, others 23 s instead of 26. In the code (off by default); it goes into the config files when the crossing flights are as good as without it.
