---
title: >-
  Finding 126: First flight motor commands and yaw need ground-contact context
category: projects
tags: [drone, finding, audit]
node: finding
id: 126
number: 126
status: recorded
sources:
  - "conversation"
created: 2026-12-11T18:12:46Z
updated: 2026-12-11T18:12:46Z
summary: >-
  First flight motor commands and yaw need ground-contact context
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---


# Finding 126: First flight motor commands and yaw need ground-contact context

## What was found

In the longer December 11 ULog, throttle-stick input ranged up to 89% of travel. During roughly the first ten log seconds it was generally at or below 50%, apart from small sampling differences. At log +8 s yaw stick was essentially centered while the gyro showed approximately -119 degrees/s yaw; the aircraft was rotating, but ground contact and pilot inputs at other times confound the cause. Log times are relative to logging; a later approximate video alignment and its limits are documented below.

Motor 2's normalized controller command was at least 99% for about 33% of sampled points before the mode change and 100% of sampled points between +21.3 s and kill at +36.6 s. At +24 s, the four commands were approximately 20%, 100%, 36%, 26%. These are requested commands, not measured RPM or thrust; after kill the physical output signals were disarmed even though controller commands continued to be calculated. With tipping and propellers against the carpet, ground contact and controller corrections can cause or amplify the imbalance. The recording does not establish whether or when a particular prop was obstructed, nor that the motor is defective.

The December 7 construction test identified motors and the owner twice checked rotation with props removed, including tape markers. The longer ULog retained the same configuration: front-right Motor 1 CCW/AUX 2; rear-left Motor 2 CCW/AUX 3; front-left Motor 3 CW/AUX 4; rear-right Motor 4 CW/AUX 1, as previously reported viewed from above. These records establish configured mapping and earlier observations, not current actual RPM or whether each newly installed prop is on its matching motor. Basic attitude direction previously checked, board orientation in log Yaw 180. The owner reports the correct CW and CCW props were obtained and installed.

## Record

- Original ULog: `G:/DroneProject/data/first-flight-review/log_7_2026-12-11-12-46-18.ulg`.
- `G:/DroneProject/data/first-flight-review/long-attempt-sampled.csv` uses nearest logged samples at 0.2 s intervals; heading and gyro yaw derive from vehicle attitude and angular velocity. `flight-data.png` plots throttle, commands and voltage.
- Prior construction observations: [[projects/drone/drone-build-tracker|build tracker]]; motor and wiring map [[projects/drone/drone-electronics-map|electronics map]].

## Leads to

[[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]] tracks physical propeller placement, post-contact motor condition and the next test. [[projects/drone/findings/finding-125-first-manual-flight-lifted-briefly-and|Flight overview]].

## Video-to-log method and audio evidence

The original 47.46 s 1080×1920 video nominally at 59.94 fps was decoded locally with OpenCV. All 2,842 frames were processed for lower-scene frame-to-frame image differences; 0.5 s overviews and 0.1 s crops of the major leans were individually inspected. OpenCV's index-time overview used its average fps and crops use requested seek times, so frame timestamps are approximate; the analysis does not claim that every frame was visually interpreted. Full-resolution source and crops remain in `data/first-flight-review/video-review/`.

FFmpeg extracted the mono track to a 16 kHz WAV. SciPy calculated a spectrogram and 500–2000 Hz RMS envelope in 0.05 s windows; pyulog read the motor commands, physical output messages, kill flags and gyro from the ULog. The audio envelope/mean-motor-command correlation scan across offsets from 3 to 11 s peaked at 7.65–7.70 s, with r approximately 0.35. A separate coarse anchor: audio energy drops video 44.26–44.40 s, consistent with log 7 kill at +36.58 s and sampled output drop by +36.65 s; visual motion and gyro bursts also broadly agree. Thus `video time ≈ log 7 time + 7.7 s` is a candidate alignment, not proof at sub-frame accuracy or a uniquely identified audible kill click. Audio correlation, gyro and image motion are related observations, not independent statistical probabilities. The earlier log starts 15.5966 boot-clock seconds before log 7; under this candidate its kill precedes the video.

Local OpenAI Whisper small and medium.en produced conflicting versions of speech near the start; neither was independently heard or verified, so speech was not used to synchronize. Spectral analysis did not identify an individual propeller strike or provide per-motor RPM. The local CLAP project's music/speech model was examined but not run; it cannot by itself identify a specific motor hitting carpet. See `video-review/audio-spectrogram.png`, `candidate-audio-log-alignment.png`, `alignment-results.txt`, `stop-transition.txt`, `whisper-small.json`, `whisper-medium-en.json`, `audio_log_analysis.py`, and `align_audio.py`. The extracted recording is `video-review/flight-audio.wav`.

## Aircraft orientation and lowest-corner estimate

The owner designated the camera-hole plate as the aircraft front; the earlier powered identification recorded M1 front right, M2 rear left, M3 front left and M4 rear right, as viewed from above. Reference photos: [front camera plate](../build-photos/2026-12-06_201400_pixhawk-mounted-04.jpg) and [Pixhawk on frame](../build-photos/2026-12-06_201359_pixhawk-mounted-01.jpg); mapping: [[projects/drone/drone-electronics-map|electronics map]] and [[projects/drone/drone-build-tracker|build tracker]]. The flight log retained the output mapping and board yaw configuration. These references fix aircraft-relative positions only if the physical wiring and designated front remained unchanged; the photos do not individually label motors in flight.

To infer low corners without relying on image left/right after yaw, `video-review/corner_orientation.py` reads each logged `vehicle_attitude` quaternion (body forward/right/down to world north/east/down), transforms four ideal equal-arm points M1=(+1,+1,0), M2=(-1,-1,0), M3=(+1,-1,0), M4=(-1,+1,0), and ranks their world-down coordinates. This estimates relative rotor-center heights over a level floor, not prop-tip heights or actual contact. It assumes a rigid airframe, the previously checked board/front orientation, level carpet, equal X-frame offsets and a suitable nearby logged attitude. A sensitivity sweep of assumed video-minus-log offsets 7.50–7.90 s in 0.05 s steps is not a statistical confidence interval.

During the leans near video 33.5–33.9 and 40.3–40.6 s, all nine offset trials place the front-left rotor center M3 lowest, and the negative roll puts both left-side motors M3 and M2 lower than the right-side pair. In the central 7.70 s alignment, at 33.7 s the log's roll/pitch are about -27°/-5°, and at 40.3 s about -30°/-6°. M3 is the most useful candidate for physical inspection, with M2 also on the low side. This ranking is a model-derived inference, not an observation of which prop touched; small pitch offsets, attitude/alignment error, unequal mounting and carpet or propeller flex could change front-vs-rear ordering or contact. Source crops show low corners near the carpet but cannot distinguish blade contact or a stopped blade due to scale, motion blur, shutter aliasing and occlusion. High Motor 2 command is not evidence that M2 was the contacting motor. ^[inferred]

Reproducible script and raw output: `data/first-flight-review/video-review/corner_orientation.py`, `corner-orientation.txt`, `event-samples.txt`; image sequences `detail-33.2-34.2.jpg` and `detail-40.3-41.3.jpg`; detailed analysis `review.md`.

## OpenClawStreamClipper follow-up

The local `G:/OpenClawStreamClipper` repository extracts timestamped still frames and sends them with prompts to a local LM Studio vision model (`scripts/pipeline/stages/stage5.py`, `scripts/lib/stages/stage6_vision.py`); it does not automatically derive per-motor RPM or physical contact. Its `scripts/lib/visual_sense.py` samples and thresholds frame differences; `audio_sense.py` offers optional CLAP/PANNs sound-event labels; `event_timeline.py` combines timestamped text/audio/motion events. Default CLAP labels target stream-edit sounds and are uncalibrated for prop strikes.

Read-only test of the existing motion-events function at 8 fps and 320 px found events at 19.639, 19.989, 20.574, 21.041, 33.666, 40.096 and 41.148 s in the original video. Applying the same function to the cropped video produced more events including 33.435–34.137 and 39.865–41.268 s, plus additional uncertain triggers. A motion threshold highlights change, not impact or which motor touched. Outputs and invocation: `data/first-flight-review/video-review/clipper-motion-original.json`, `clipper-motion-cropped.json`, `clipper_motion_test.py`.

A separate local LM Studio test used `google/gemma-4-e4b` on five timestamp-labeled crops around each of 33 and 40 s, via the same image-plus-text request pattern as the clipper. It acknowledged that propeller motion/contact was unresolved, but asserted carpet contact across every 33 s frame and described a small pose change and possible dust/debris at 40 s where those claims are not well supported. Its narrative is an unvalidated second opinion, not independent physical measurement; it does not supersede the frame/log analysis. Outputs and prompts: `video-review/clipper-local-vlm-33s.json`, `clipper-local-vlm-40s.json`, `clipper_local_vlm_test.py`. LM Studio's model was unloaded after the test. No CLAP/PANNs inference was run for this follow-up. ^[inferred]

For future flight review, useful reusable design elements are event-centered multi-frame crops, independent motion event proposals, and a combined timestamped event timeline. Adapt them to original-resolution drone crops, explicit video-to-ULog synchronization uncertainty and traceable raw evidence; calibrate any sound classifier before using its labels.

Reusable workflow and Qwen/Gemma comparison: [[projects/drone/findings/finding-141-reusable-flight-evidence-timeline-and-vision|finding 141]].
