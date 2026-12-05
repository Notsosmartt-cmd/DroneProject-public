# Video test set 1: clip scenarios

One JSON per clip (docs/VIDEO_TEST_PLAN.md, step 2), read by video_motion.plan_clip and env_video.py.

- `scene`: an environment folder (test-only scenes for scored clips; City only for a control set); `fps`, `seconds`, `seed`.
- `weather`: a weather.py kind; clips with the same seed and people (walk_away / walk_away_fog, group / group_rain) differ only in weather.
- `camera`: `mode` follow / hover / orbit, `distance_m`, `height_m`, `bearing_deg` (0: drone on the -Y side of the target), `lag_s`,
  `max_speed`, `max_acc`, `wobble_m`, `orbit_deg_s`, `watch` (whom the camera follows; default the target), `aim` (track, or fixed: the camera holds its first aim).
- `people`: `id`, `role` (target, blue_long_exact, blue_long, navy_long, blue_short, color), `body` (cast name), `start` [x, y],
  `face` (camera, away or degrees), `plan`: a list of `{"walk_to": [x, y]}` and `{"stand": seconds, "face": ...}`.
- `props`: simple occluders placed in the scenario frame, e.g. `{"kind": "post", "at": [x, y], "radius": r, "height": h}`.
- Coordinates: metres in the scenario's own frame; the drone starts on the -Y side looking toward +Y. env_video.py finds a
  place in the scene where every path and the camera fit and turns the frame to it.
- `tests`: what the clip is for.

Changing a file here changes the test: make a new set (videotest_v2) instead, so model results stay comparable.
