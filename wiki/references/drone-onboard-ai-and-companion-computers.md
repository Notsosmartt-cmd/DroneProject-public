---
title: >-
  Onboard AI on a drone: Pi speed, accelerators and MAVLink control
category: references
tags: [drone, ai, raspberry-pi, mavlink, computer-vision]
sources:
  - conversation:2026-11-11
  - https://github.com/Qengineering/YoloV8-ncnn-Raspberry-Pi-4
  - https://docs.ultralytics.com/guides/raspberry-pi
  - https://ardupilot.org/dev/docs/raspberry-pi-via-mavlink.html
created: 2026-11-11T00:00:00Z
updated: 2026-12-05T00:00:00Z
summary: >-
  Measured detector speeds on Raspberry Pi 4 and 5, what accelerators cost and weigh in late 2026, how the Pi talks to ArduPilot and PX4, precision-landing parameters, simulation resources, and how to export a model and report latency honestly.
provenance:
  extracted: 0.65
  inferred: 0.25
  ambiguous: 0.1
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-11-11
---

# Onboard AI on a drone: Pi speed, accelerators and MAVLink control

> Source: vendor docs, benchmark pages, forums and repositories read on 2026-11-11, mostly through summarizing fetches, so exact figures are "per page". Items marked unverified could not be confirmed.

The owner has a Raspberry Pi 4 and a trained YOLO oyster detector (12,000 labeled images) that runs in a browser. The aim is a detector on the drone plus C++ code that sends flight commands. The plans at the time, both since archived, were `docs/archive/7in_build_plan.md` and `docs/archive/dog_patrol_project_plan.md`.

## Measured detector speed
Inference only unless stated.

- **Q-engineering NCNN table** (excludes camera grab, post-processing and drawing). Its clocks look above stock, and the author's TFLite page says the Pi 4 was "overclocked to 1925 MHz", so read these as best case.
  - YOLOv8n at 640: Pi 4 3.1 FPS, Pi 5 20.0 FPS. YOLOv8s at 640: 1.47 and 11.0.
  - NanoDet at 320: 13.0 and 43.2. PP-PicoDet at 320: 7.5 and 53.7.
  - YOLO-Fastest V2 at 352: 18.8 and 78.5. NanoDet Plus at 416: 5.0 and 30.0.
  - The repo was last pushed 2024-06-16.
- **Ultralytics, stock Pi 5, 640, FP32** (table is for YOLO26n): NCNN 67 ms (about 15 FPS), MNN 91.9, OpenVINO 104.6, LiteRT/TFLite 123.3, ONNX 126.0, PyTorch 299. Arm measured NCNN at 67.2 ms.
- **Pi 4 elsewhere:** a Habr test (Python, 640, undated) got YOLOv8n via ONNX Runtime at 1.9 FPS (2.0 with INT8) and NCNN INT8 at 2.0 FPS.
- **MobileNet-SSD v1 TFLite, 300x300, Pi 4:** 28 FPS overclocked on a 64-bit OS, 17 FPS on 32-bit. The page header says 24, so it contradicts itself.
- **YOLOv8n or YOLO11n at 320 on a Pi 4:** measured on the owner's Pi on 2026-12-04: YOLO11n 9.2 FPS, YOLOv8n 8.6 FPS through NCNN ([[references/drone-pi4-bench-metrics]]). Before that, no measured number found. By pixel count 320 should be about 3 times faster than 640, an unverified estimate. One forum post reports YOLO11 with NCNN at 320 on a Pi 5 averaging about 30 FPS and found INT8 slower.
- **Camera to result:** no published Pi 4 or Pi 5 end-to-end measurement. Arm's INT8 YOLO11n on a Pi 5 at 640 shows p50 134.1 ms and p99 135.1 ms, apparently from stored images.

The owner's acceptance gate for a Pi 4 (first set in the archived dog plan, now gate 2 in `STATUS.md`): at least 5 processed frames per second, median latency 250 ms or less and p95 400 ms or less.

## Accelerators and weight
- **Pi 4 and Pi 5:** Pi 5 draws about 9.8 W under stress, about 3.3 W idle, and wants a 5 V / 5 A supply. Pi 4 is about 6-8 W loaded (third-party, unverified). Weight: Pi 5 about 62 g, Pi 4 about 46 g (unverified).
- **Hailo (Pi 5 only):**
  - The original AI Kit is no longer in production.
  - AI HAT+ launched at $70 (13 TOPS) and $110 (26 TOPS); SparkFun lists the 26 TOPS board at $132. Current prices not confirmed.
  - AI HAT+ 2 (40 TOPS) was $130 at launch per two sources; Raspberry Pi's page showed $200, a conflict I could not resolve.
  - A user measured YOLOv8n at 61.9 FPS on a Pi 5 with Hailo-8L; the model zoo's 182 FPS is a raw-chip number.
  - Custom models need Hailo's own compile step.
- **Coral USB:** no discontinuation notice found; about $110-140 with some restock gaps in July 2026. Google's page said nothing on its status.
- **Luxonis:** sources conflict on OAK-D Lite. SparkFun and Botland call it discontinued, but Luxonis's shop sells it at $269 (up from $169 on 2026-07-09). It draws 2.5-3 W. The OAK-D SR rose from $229 to $329. OAK 4 models are $749-949 plus a $200 surcharge and weigh 325 g or more, too heavy for a small drone.
- **Jetson Orin Nano Super:** the dev kit rose from $249 to $399 in July 2026, with stock reported out. Weight not found.
- **Orange Pi 5 / Radxa (RK3588):** about 5-6 W, models need conversion to the RKNN format. Prices and weights unverified.

## Raspberry Pi AI Camera (added later on 2026-11-11)
- **On-sensor inference** (Sony IMX500): the detector runs on the camera, so the Pi only reads results. Ultralytics exports YOLOv8n and YOLO11n with `format="imx"` (INT8 only, input up to 640x640, about 8 MB on-camera memory; export needs Linux, Python 3.10-3.12 and Java 17; the final packaging runs on a Pi). Measured 58.8 ms per image at 640, about 16-17 FPS.
- **Works on the Pi 4**, which removes the Pi 4 speed-gate risk (3.1 FPS CPU-only), and on a Pi Zero 2 W (about a 51-56 g rig). Results reach the Pi over the camera cable and can be read in C++ (rpicam-apps) or Python (Picamera2).
- $74.95 at PiShop.us, $77 at Adafruit, $90.15 at SparkFun (with a Zero cable), all in stock on 2026-11-11.
- Keep 640 input for distant targets: at 15 m a dog is about 25x30 px at 640 but 12-15 px at 320.
- The owner has chosen to keep the Pi 4 as the companion computer. Details: Small drone airframes and light onboard compute (US stock).

## Camera choice after the Pi 4 benchmark (2026-12-04)
The Pi 4 passed the speed gate on its own CPU ([[references/drone-pi4-bench-metrics]]), so the plan points to Camera Module 3. Compared on 2026-12-04:

| Camera | Sensor | Field of view | Focus | Weight | Price (where read, 2026-12-04) |
|---|---|---|---|---|---|
| Camera Module 3 (official) | Sony IMX708, 12 MP, HDR video mode | 66° H x 41° V | Motorised autofocus (can be held at a fixed position) | 4 g | $25 list (launch); $29.25 at PiShop.us, in stock (store product data) |
| Camera Module 3 Wide (official) | Sony IMX708 | 102° H x 67° V | Motorised autofocus | 4 g | $35 list (launch); PiShop page not read |
| AI Camera (official) | Sony IMX500, 12.3 MP, on-sensor neural accelerator | 66 ± 3° H x 52.3 ± 3° V (product page: 78.3°, apparently diagonal) | Manual, adjustable | 6 g | $70 list (Raspberry Pi product page); $74.95 at PiShop.us, out of stock (store product data); $96.03 on Amazon (owner's screenshot) |
| Arducam "for Camera Module 3", autofocus | Sony IMX708 | 75° diagonal, as the official standard | Autofocus | not read | $36.00 on Amazon (owner's screenshot) |
| Arducam IMX708 wide, fixed focus | Sony IMX708 | 102° H (listing) | Fixed | not read | $35.99 on Amazon (owner's screenshot) |
| Arducam OV5647 "V1" | OmniVision OV5647, 5 MP | listing gives none | Fixed | not read | $6.99 on Amazon (owner's screenshot) |

- **Regular camera vs AI Camera:** with Camera Module 3 the Pi's CPU runs the detector (measured: YOLO11n 9.2 FPS at 320 px). The AI Camera runs a small INT8 model (input up to 640 x 640, about 8 MB on-camera memory) on the sensor and sends results with each frame, leaving the CPU for the tracker, shirt classifier and MAVLink; Ultralytics reports YOLO11n at 640 about 16-17 FPS on it. Costs: 2.4-3.3 times the price, manual focus, a model-conversion step, and on-camera limits on model size. Its sensor modes are 2028 x 1520 at 30 fps and 4056 x 3040 at 10 fps.
- **Arducam IMX708 modules** use the same sensor as the official Camera Module 3 but need `camera_auto_detect=0` and `dtoverlay=imx708` in `config.txt` (Arducam's guide); some forum users of clones had trouble getting them detected. At these prices the official module from an approved reseller costs less.
- **Fixed focus or wide:** fixed focus cannot hunt in flight, but the official module's autofocus can be held at one lens position for the same effect. A wide lens puts fewer pixels on a person at a given distance, which hurts detection at 320 px.
- **OV5647:** an older 5 MP sensor with no HDR or autofocus; Raspberry Pi lists its own v1 module as end of life. Cheap enough as a spare for bench tests, not for the flying camera.
- **Where to buy (US approved resellers, store pages read 2026-12-04):** AI Camera: Adafruit $77.00 in stock, SparkFun $90.15 in stock, PiShop.us $74.95 out of stock, DigiKey $70.00 (stock not shown). Camera Module 3 standard: PiShop.us $29.25 in stock, Adafruit $29.25 in stock, SparkFun $32.95 in stock. Micro Center blocked the automated read; CanaKit's search found no listing.
- **Best setup on the Pi 4 as of 2026-12-05 (measured, detector alone):**
  - **Camera:** official Camera Module 3, standard lens.
  - **Detector:** YOLO11n through NCNN, INT8 with ACIQ calibration (`tools/pi_bench/quantize_ncnn_int8.sh`, `METHOD=aciq`): 10.7 FPS at 320 px (median 91 ms), 6.5 FPS at 416 px (median 151 ms), finding the wearer as often as float. Start at 320 px for headroom; 416 px for distant targets, which leaves little margin over the 5 FPS gate once the rest of the loop runs.
  - **Open:** the detector already keeps about 3.5 of 4 cores busy, so the full loop (tracker, shirt classifier, MAVLink) must be measured on the Pi; if it falls under the gate, the AI Camera moves the detector off the CPU. Ternary weights give no speed on this CPU.
- **Recommendation (2026-12-04):** official Camera Module 3 standard. The AI Camera stays the fallback if the full loop (detector plus tracker, classifier and MAVLink) turns out too slow on the Pi 4 CPU, or if distant targets need 640 px input.
- Sources: [Raspberry Pi camera hardware specification](https://www.raspberrypi.com/documentation/accessories/camera.html), [AI Camera product page](https://www.raspberrypi.com/products/ai-camera/), [AI Camera documentation](https://www.raspberrypi.com/documentation/accessories/ai-camera.html), [PiShop Camera Module 3](https://www.pishop.us/product/raspberry-pi-camera-module-3/), [PiShop AI Camera](https://www.pishop.us/product/raspberry-pi-ai-camera/), [Arducam IMX708 guide](https://docs.arducam.com/Raspberry-Pi-Camera/Native-camera/12MP-IMX708/), [Camera Module 3 launch prices (CNX Software)](https://www.cnx-software.com/2023/01/09/raspberry-pi-camera-module-3-autofocus-hdr/).

## Ternary models on the Pi 4 and the AI Camera (2026-12-04)
A ternary model has every weight in {-a, 0, +a} (per output channel), about 1.58 bits of information per weight. The owner's oyster repo has a ternary YOLO11n made by quantization-aware training and "baked" into a normal checkpoint (`ModelResearch/YoloTesting/TERNARY_PLAN.md` there); the owner's AdderAI notes cover the wider ternary runtime landscape, mostly for language models.

- **Measured on the owner's Pi 4:** the ternary oyster YOLO11n runs at exactly the full-precision speed through NCNN (10.0 FPS at 320 px, 2.7 at 640, 1.2 at 960), with the same CPU use, memory and file size, and finds fewer oysters. Table in [[references/drone-pi4-bench-metrics]].
- **Why no gain:** no CPU runtime has ternary convolution kernels. NCNN, ONNX Runtime and TFLite store the baked weights as floats (or INT8 after quantization) and multiply as usual.
- **The Pi 4's CPU** (Cortex-A72, Armv8.0-A; flags read on the board): 128-bit NEON but no SDOT/UDOT dot product, no I8MM and no FP16 arithmetic. INT8 matrix work uses widen-and-multiply instructions instead. Even so, ncnn's own Pi 4 benchmark (Cortex-A72 at 1.8 GHz, 4 threads) shows INT8 faster than FP32 on classic CNNs: MobileNet 61.2 → 34.4 ms (1.78x), MobileNet-SSD 121.5 → 71.1 ms (1.71x), ResNet-18 1.47x, SqueezeNet 1.10x. No YOLO INT8 row; not yet measured here.
- **The practical route for a ternary model:** quantize it to INT8. Ternary weights fit INT8 exactly (per-channel scale times -1/0/+1), so only activation quantization costs accuracy. **Measured on the Pi 4:** INT8 YOLO11n is 1.15-1.21x faster than float for both the ternary and the full-precision oyster model; quantizing the detection head halves mAP50-95, so the head stays in float (details in [[references/drone-pi4-bench-metrics]]).
- **Runtimes that do exploit ternary or 2-bit weights on Arm, all for language models (matrix multiplies), none for convolutions:**
  - llama.cpp `TQ1_0`/`TQ2_0`: on a Cortex-A72, 11.81 and 15.78 GB/s against 9.51 for 8-bit `Q8_0` in its kernel benchmark (about 1.7x).
  - bitnet.cpp: `I2_S` (dot-product path, with a slower fallback on Armv8.0) and `TL1` (table lookup with `tbl`, works on Armv8.0).
  - T-MAC: table lookup, 1-4-bit weights, BitNet-3B at 11 tokens/s on a Pi 5.
  - Larq Compute Engine runs binary (not ternary) networks on a Pi 4.
  - A ternary GEMM paper (arXiv 2205.09120) measured 3.6x over FP32 on a Cortex-A73, but needs ternary activations too and has no public code.
- **What a real ternary speedup on the Pi 4 would take (researched 2026-12-04):** custom NEON convolution kernels, and the realistic gain is small. The earlier estimate of 1.5-2x over INT8 (by analogy with llama.cpp) was too high for convolutions:
  - **Why language models gain and detectors don't:** generating text multiplies each weight once per token (matrix times vector), so speed is limited by reading weights from memory, and ternary cuts those bytes 4-5x. A convolution reuses every weight at every output pixel (matrix times matrix), so it is limited by arithmetic, not weight bytes; YOLO11n's 2.6M weights already fit in cache at 8 bits. A study on Graviton3 shows the pattern: a better 4-bit kernel lifted batched work 3.0x but single-token decoding only 1.02x. bitnet.cpp's paper covers decoding only; T-MAC's batched numbers are against a weak baseline.
  - **Instruction limits on the Cortex-A72** (Arm's optimization guide): the 8-bit widening multiply-accumulate (SMLAL) does 8 multiply-adds per cycle; a ternary "multiply" without a multiplier still needs a select plus an add, at 2 simple operations per cycle, which is no faster. The only gain is running adds on the second pipe alongside SMLAL: about 1.3-1.5x on the kernel at best, before overheads (an estimate from the instruction tables). Table-lookup tricks (T-MAC style) run into 8-bit table entries too small for sums of 8-bit activations; DeepGEMM's authors found their lookup method uncompetitive on a Pi 4 for lack of a suitable NEON instruction.
  - **Best measured low-bit detectors on a Pi 4:** DeepliteRT ran YOLOv5s with 2-bit weights *and* 2-bit activations at 97.5 ms against 113.5 ms for ONNX Runtime INT8, 1.16x (1.20x on average over its models in 64-bit mode). ULPPACK reached 1.2-1.5x over INT8 on a Pi 4, but needs low-bit activations too. No runtime with ternary weights and 8-bit activations for convolutions was found.
  - **Estimate:** a purpose-built ternary-weight, 8-bit-activation runtime might gain about 1.0-1.3x end to end over NCNN INT8 on this Pi; depthwise convs, the attention block, the first layer and the head would not speed up. Better INT8 (float head, good calibration) is worth more per hour of work. A Pi 5 (Cortex-A76, with dot product) would gain more than any ternary kernel, but only the Pi 4 is in this build.
- **On the AI Camera (IMX500):** it runs a ternary model as INT8 (the Ultralytics `format="imx"` export is post-training INT8 only; YOLO11n detection uses 7.17 MB of the 8 MB on-camera memory), with no speed or memory gain. Sony's chip supports 2/4/8-bit tensors, and Sony's Model Compression Toolkit (MCT) settings file for the IMX500 allows 2- and 4-bit weights by mixed precision. That route means calling MCT directly instead of the Ultralytics export, would cut weight memory only, and is untested here: no source confirmed that Raspberry Pi's converter keeps 2-bit weights, or showed a speed change.
- Sources: [ncnn benchmark (README in this folder)](https://github.com/Tencent/ncnn/tree/master/benchmark), [Cortex-A72 technical reference manual](https://documentation-service.arm.com/static/5e7b6c287158f500bd5bfb61), [Raspberry Pi processors](https://www.raspberrypi.com/documentation/computers/processors.html), [1.8 GHz Pi 4 boards](https://www.raspberrypi.com/news/bullseye-bonus-1-8ghz-raspberry-pi-4/), [bitnet.cpp](https://github.com/microsoft/BitNet), [T-MAC](https://github.com/microsoft/T-MAC), [llama.cpp ternary types](https://github.com/ggml-org/llama.cpp/pull/8151), [Larq Compute Engine](https://github.com/larq/compute-engine), [ternary GEMM on Arm](https://arxiv.org/abs/2205.09120), [Ultralytics IMX500 export](https://docs.ultralytics.com/integrations/sony-imx500/), [AI Camera docs](https://www.raspberrypi.com/documentation/accessories/ai-camera.html), [MCT IMX500 settings v6.0](https://github.com/sony/model_optimization/blob/main/model_compression_toolkit/target_platform_capabilities/tpc_models/imx500_tpc/v6_0/tpc.py), [Sony IMX500 slides (2025)](https://www.edge-ai-vision.com/wp-content/uploads/2025/06/E3W08_Servi_Sony_2025.pdf), [Cortex-A72 software optimization guide](https://documentation-service.arm.com/static/5ed75eeeca06a95ce53f93c7), [ULPPACK (MLSys 2022)](https://proceedings.mlsys.org/paper_files/paper/2022/file/e09d45e14e9ece7142217550ddd3c4d0-Paper.pdf), [TVM bit-serial kernels (CGO 2020)](https://par.nsf.gov/servlets/purl/10215025), [DeepGEMM](https://arxiv.org/abs/2304.09049), [DeepliteRT (BMVC 2023)](https://arxiv.org/pdf/2309.10878), [T-MAC paper](https://arxiv.org/abs/2407.00088), [bitnet.cpp paper](https://arxiv.org/abs/2502.11880), [Graviton3 4-bit kernels](https://arxiv.org/abs/2501.00032), [Arm: when do lookups beat multiplies](https://developer.arm.com/community/arm-community-blogs/b/architectures-and-processors-blog/posts/when-do-lookups-beat-multiplies).

## AI Camera: what was learned preparing its on-camera detector (2026-12-09)
Built and tested before the camera arrived; full record in `docs/SIM_SETUP.md` (last section). Sources: the Pi's installed Picamera2 0.3.31 (`devices/imx500/imx500.py`), rpicam-apps' IMX500 stage (GitHub, read 2026-12-09), and Ultralytics 8.4.231's IMX reader (`nn/backends/onnx.py`).
- **Loading a model:** the `.rpk` goes to the IMX500's V4L2 sub-device as a file descriptor (control `0x00982901`) before the camera starts. Raspberry Pi's tools warn that loading can take several minutes. Only one model is on the camera at a time.
- **Inference window:** control `0x00982900`, by default the whole 4056 x 3040 sensor. The 4:3 picture is squeezed into the square input, not letterboxed.
- **Results per frame:** libcamera metadata `CnnOutputTensor` (floats, each tensor column-major), `CnnOutputTensorInfo` (708 bytes) and `CnnInputTensorInfo` (76 bytes). An Ultralytics export gives boxes (x1, y1, x2, y2 in input pixels), scores, classes and an index tensor, with non-maximum suppression done on the camera.
- **Memory:** YOLO11n at 640 uses 7.17 MB of the 8 MB (Sony's converter report); the fine-tuned one-class model 7.12 MB.
- **Export:** Linux only, Java 17, Sony's Model Compression Toolkit (8-bit, calibrated on 300 training images), about 10 minutes each on this PC; the last packaging step runs on the Pi (`imx500-package`).
- **Accuracy on the simulated video test, fed the camera's way** (centre 4:3, squeezed to 640, the 8-bit model run on the PC through Sony's quantizers; detection only, every fifth frame):
  - **fine-tuned version 3.2:** 97 / 99 / 98% at 8-10 / 10-12 / 12-15 m, fog 95%;
  - **stock YOLO11n:** 91 / 97 / 93%, fog 85%;
  - **the same float models letterboxed at the Pi's 320:** fine-tuned 99 / 99 / 100%, stock 92 / 95 / 95%.
  
  Squeezing does not hurt, and 8-bit costs 1-4 points in most rows.
- **Owner's decision (2026-12-09):** stock YOLO11n is the camera model. The fine-tuned detector is optional and is exported again if the data versions change before the camera arrives.
- **What the Pi keeps:** the tracker, the colour check (0.16 ms a frame) or a shirt classifier (14.4 ms a crop at 128 px), the controller and MAVLink. The detector's 2.9 of 4 cores is freed (measured on the Pi, `vision_replay`, 2026-12-09).
- **Not measured until the camera is fitted:** how long a model load takes, results per second on the camera (published: about 16-17 at 640), whether a result arrives with its own frame or a later one, and focus.

## Talking to the flight controller
- **Wiring:** TELEM2 TX/RX/GND to Pi GPIO14/15 (`/dev/serial0`), crossing TX and RX, 3.3 V logic. Do not connect the 5 V pin; power the Pi from its own regulator. The Pi can draw 80 mA to 2.5 A. Enable the UART, disable the serial login shell, add `dtoverlay=disable-bt`, remove ModemManager, and test with MAVProxy before writing code.
- **ArduPilot parameters:** `SERIALx_PROTOCOL=2`, `SERIALx_BAUD=921`.
- **PX4 parameters:** `MAV_1_CONFIG=TELEM2`, `SER_TEL2_BAUD=57600` for MAVLink; the DDS route uses 921600. (As set on the Pixhawk on 2026-12-08: `MAV_1_CONFIG` 102 came up in Onboard mode at 921600, PX4's default for TELEM 2, and the node's bench config uses 921600.)
- **Libraries:**
  - MAVSDK C++ is active (pushed 2026-11-10); its offboard plugin sends velocity setpoints and its docs cover only PX4. MAVSDK on ArduCopter is unverified, and a forum thread reports velocity calls misbehaving on ArduRover.
  - For ArduPilot in C++, plain MAVLink C headers are the safer guess (the research agent's judgment).
  - pymavlink and MAVROS are both active.
- **ROS 2:** PX4 uses the uXRCE-DDS bridge. ArduPilot's DDS is not in the standard build and is limited to H7 boards.
- **ArduPilot Guided mode:** send `SET_POSITION_TARGET_LOCAL_NED` with the velocity-only type mask 0x0DC7, re-sending about once a second. The vehicle stops after 3 seconds without a command. `MAV_FRAME_BODY_OFFSET_NED` gives velocity relative to heading. Yaw alone is not accepted.
- **PX4 Offboard:** needs a setpoint stream above 2 Hz, started before the mode switch. If it stops longer than `COM_OF_LOSS_T`, PX4 leaves offboard per `COM_OBL_RC_ACT`. Over ROS 2, `OffboardControlMode` is the keep-alive.
- **If the companion dies in flight:** ArduPilot's only automatic reaction is the 3-second velocity stop. The GCS failsafe (`FS_GCS_TIMEOUT`, default 5 s) watches ground-station heartbeats; whether companion heartbeats count is unverified. Keep an RC mode switch ready.
- **Update rate:** 10-20 Hz for velocity commands (the research agent's judgment).

## Follow, centering and precision landing
- **Follow and centering:** no standard design is documented. Suggested: normalized pixel error to body-frame velocity or yaw rate with P or PI control, a deadband and low-pass filter, capped speed and acceleration, and on target loss zero velocity for about 1 second, then hover, then hand back to the pilot.
- **ArduPilot precision landing:** `PLND_ENABLED=1`, `PLND_TYPE=1` for MAVLink `LANDING_TARGET` (IR-LOCK is type 2). It uses image angles plus a distance or rangefinder, sent at 2 Hz or more. Works in Land, the final stage of RTL and Precision Loiter. Lost-target handling comes from `PLND_STRICT`, `PLND_ALT_MIN`, `PLND_ALT_MAX` and `PLND_RET_MAX`; it assumes a stationary target.
- **PX4 precision landing:** needs `LANDING_TARGET` in the local NED frame (x, y, z only), so position must be estimated, not just angles. `PLD_BTOUT` is 5 s. Below 0.1 m descent continues regardless.
- **Marker speed on a Pi 4:** no direct AprilTag benchmark. OpenCV ArUco ran about 20 ms per 640x480 frame in a forum post. PhotonVision says ArUco is about twice as fast as its AprilTag pipeline.

## Simulation and example projects
- **ArduPilot:** `ArduPilot/ardupilot_gazebo` is active (pushed 2026-10-29); `iris_with_gimbal` streams camera video by GStreamer over UDP 5600. The ArduPilot docs have a ROS 2 launch for SITL plus Gazebo. No ready tutorial runs a detector on that stream.
- **PX4:** `make px4_sitl gz_x500_mono_cam` (or `gz_x500_mono_cam_down` with the `*_aruco` world for precision landing).
- **Projects:**
  - ArduPilot Visual Follow Me (GSoC 2024) uses a CSRT tracker and needs GPS; hardware testing was unfinished in September 2024, current status unverified.
  - `monemati/PX4-ROS2-Gazebo-YOLOv8` (no license) is quiet; `adityachintala/UAV-tracking-tank` is dormant since 2023.
  - `Qengineering/YoloV8-ncnn-Raspberry-Pi-4` is stale but a usable C++ NCNN example. `Tencent/ncnn` is very active.

## Getting the model onboard, and reporting latency
- **Export:** if you still have Ultralytics `.pt` weights, `yolo export format=ncnn imgsz=320`. Match `imgsz` to inference in multiples of 32, ideally trained at that size. INT8 needs calibration data; NCNN INT8 was reported unsupported in one comment and slower in another user's test. If you only have browser-format files, a conversion path was not confirmed; ONNX is the likeliest.
- **Check accuracy:** oyster mAP at 320 against 640 on drone-camera images. Small targets may not survive 320.
- **Camera:** always process the newest frame and drop stale ones. A CSI camera is preferred over USB, though the only evidence is an FPGA benchmark, not a Pi.
- **Honest latency:** timestamp at capture, after preprocessing, after inference, after post-processing and at MAVLink send. Warm up, then log at least 1,000 frames at steady temperature. Report median, p95, p99 and max, plus resolution, thread count, cooling, clocks and power supply. Check the total with a blinking LED filmed by a high-speed camera.

## Related
- [[concepts/flight-firmware-and-companion-control]]
- [[references/drone-parts-and-no-solder-assembly]]
- [[projects/drone/drone-project-overview]]

## Sources
- [Ultralytics: Raspberry Pi guide](https://docs.ultralytics.com/guides/raspberry-pi)
- [Ultralytics: export](https://docs.ultralytics.com/modes/export/)
- [Q-engineering: YoloV8 NCNN on Pi 4](https://github.com/Qengineering/YoloV8-ncnn-Raspberry-Pi-4)
- [Q-engineering: NanoDet NCNN on Pi 4](https://github.com/Qengineering/NanoDet-ncnn-Raspberry-Pi-4)
- [Q-engineering: TFLite SSD on Pi](https://github.com/Qengineering/TensorFlow_Lite_SSD_RPi_64-bits)
- [Arm: YOLO26 runtime comparison](https://learn.arm.com/learning-paths/embedded-and-microcontrollers/yolo26-arm-runtime/compare-performance/)
- [Habr: YOLOv8 on Pi 4](https://habr.com/en/articles/822917)
- [Raspberry Pi: AI HAT+ 2](https://www.raspberrypi.com/products/ai-hat-plus-2/)
- [Hailo community: YOLOv8n real performance](https://community.hailo.ai/t/yolov8n-real-performance-didnt-expected-from-hailo-model-zoo-documentation/18904)
- [Luxonis: OAK-D Lite](https://shop.luxonis.com/products/oak-d-lite-1)
- [Luxonis: OAK 4 surcharge](https://shop.luxonis.com/pages/temporary-surcharge-oak-4-line)
- [CNX Software: Jetson price increase](https://www.cnx-software.com/2026/07/22/nvidia-increases-the-price-of-jetson-modules-and-devkits-by-up-to-101/)
- [ArduPilot: Raspberry Pi via MAVLink](https://ardupilot.org/dev/docs/raspberry-pi-via-mavlink.html)
- [PX4: Pixhawk and Raspberry Pi](https://docs.px4.io/main/en/companion_computer/pixhawk_rpi)
- [ArduPilot: Guided-mode commands](https://ardupilot.org/dev/docs/copter-commands-in-guided-mode.html)
- [PX4: Offboard mode](https://docs.px4.io/main/en/flight_modes/offboard)
- [MAVSDK C++ offboard guide](https://mavsdk.mavlink.io/v3/en/cpp/guide/offboard.html)
- [ArduPilot: GCS failsafe](https://ardupilot.org/copter/docs/gcs-failsafe.html)
- [ArduPilot: precision landing](https://ardupilot.org/copter/docs/precision-landing-and-loiter.html)
- [ArduPilot: MAVLink precision landing](https://ardupilot.org/dev/docs/mavlink-precision-landing.html)
- [PX4: precision landing](https://docs.px4.io/main/en/advanced_features/precland.html)
- [PX4: Gazebo vehicles](https://docs.px4.io/main/en/sim_gazebo_gz/vehicles.html)
- [ArduPilot GSoC 2024: Visual Follow Me](https://discuss.ardupilot.org/t/gsoc-2024-wrapping-up-visual-follow-me/123232)
- [ArduPilot Gazebo plugin](https://github.com/ArduPilot/ardupilot_gazebo)
