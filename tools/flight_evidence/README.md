# Local video + Pixhawk evidence review

This workflow adapts the motion-event and event-timeline ideas in OpenClawStreamClipper for a quadcopter. It reads files only; it does not connect to, arm, calibrate, or change the aircraft. Source video and ULog remain unchanged. Motion detection imports `scripts/lib/visual_sense.py` from the user's clipper checkout; it is not vendored. The original project has an MIT license in `G:/OpenClawStreamClipper/LICENSE`.

## Setup on this machine

The prepared `tools/flight_evidence/.venv` uses the machine's Python 3.12 system packages plus a locally installed `pyulog`. `ffmpeg` and `ffprobe` must be on PATH. If moving to another machine or rebuilding the environment:

```powershell
python -m venv tools/flight_evidence/.venv
& tools/flight_evidence/.venv/Scripts/python.exe -m pip install -r tools/flight_evidence/requirements.txt
```

Pass `--clipper-root` if the clipper checkout is elsewhere. The tool imports that checkout's Python code; use a trusted copy. Outputs go only to a new or empty directory; the tool refuses to overwrite a prior run.

## New flight

```powershell
& tools/flight_evidence/.venv/Scripts/python.exe tools/flight_evidence/review.py `
  --video 'G:/path/flight.MOV' --ulog 'G:/path/flight.ulg' `
  --out 'G:/path/new-review'
```

This intentionally leaves video and log events on separate clocks. Do not assume the clip and log begin together. To align them, identify an event visible/audible in video and present in the log, cross-check other independent features, then rerun into a new directory with `--offset N`, where **video time = log-relative time + N seconds**. Pass `--offset-uncertainty 0.3` or a justified alternative to set the *sensitivity sweep*, not a confidence interval. Record the evidence and uncertainty in your review. A vague acoustic change alone does not prove a kill event.

Optional arguments: `--crop X Y WIDTH HEIGHT` crops native decoded frames for contact sheets (the motion detector still scans the whole input); `--event 33.7` can be repeated for manually chosen video seconds; `--max-motion 12` controls sheets for the strongest motion proposals; `--clipper-root PATH` locates the trusted checkout. `--qav250-corners` opts into the documented QAV250 motor geometry only when the physical configuration matches. Without it, no motor-specific corner ranking is produced.

Outputs: `review.json` (source absolute paths and SHA-256, metadata, log/motion events, optional comparisons and assumptions); `events.csv`; `timeline.png`; `frames/` (five timestamp-labeled stills around each selected event); `audio.wav` when available. The graph masks internal motor commands after kill/disarm when armed-state data are available. If armed-state data are absent, do not interpret a graph as proof a motor was running. Review uses the most recent sample in each topic rather than claiming samples are simultaneous; crop/seek timestamps and log-to-video offsets are approximate.

A frame-change peak is a candidate, not proof of collision. A controller command or PWM output is not measured RPM, thrust, or blade contact. The corner calculation models four ideal equal-arm rotor centers in body-FRD coordinates transformed by logged attitude onto level ground; it cannot resolve prop-tip/floor clearance, unequal hardware, inaccurate attitude, or a stalled motor. Source image detail, alignment sensitivity and the owner-confirmed front and physical mapping must be checked. Never diagnose a failed motor based only on output saturation.

## Optional local vision-model opinion

Run only against a trusted local LM Studio server. Supply consecutive event times and a crop in source-frame pixels:

```powershell
& tools/flight_evidence/.venv/Scripts/python.exe tools/flight_evidence/vision.py `
  --video 'G:/path/flight.MOV' --model 'qwen/qwen4-35b-a3b' `
  --crop 60 1350 450 450 --reasoning-effort none --time 33.2 --time 33.5 --time 33.7 --time 33.9 --time 34.1 `
  --out 'G:/path/new-review/qwen-33.json'
```

Use `--image-size` (default 480 px) and `--max-tokens` to fit the model context; `--reasoning-effort none` is useful for Qwen when images leave little context. The local server receives separate labeled JPEG frames and a neutral prompt, not a video or log. The saved JSON includes request metadata and response; compare claims to the original frames and log evidence. Use the same sampled times, crop and prompt to compare models. The model can hallucinate contact, debris, direction or timing; do not treat it as a sensor. `--url` permits localhost only. Models may require loading through LM Studio; do not unload a model another user loaded.

## Verified example

`data/first-flight-review/reusable-review-v2/` is the first-flight run with supplied candidate offset 7.7 s, sensitivity ±0.3 s, confirmed historical QAV250 mapping, and extra events 33.7 and 40.3 s. `reusable-review-unaligned/` demonstrates no alignment is fabricated when omitted. The detailed original review and audio anchoring are in `data/first-flight-review/video-review/review.md`. The original log/source alignment is provisional; it is not a general default for future videos.
