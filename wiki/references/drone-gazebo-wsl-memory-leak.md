---
title: >-
  Gazebo memory leak under WSL: measurements, layer and tracing
category: references
tags: [drone, simulation, gazebo, wsl, mesa, d3d12, memory-leak]
sources:
  - conversation:2026-12-03
  - https://github.com/gazebosim/gz-sim/issues/2873
  - https://github.com/gazebosim/gz-sim/issues/3335
  - https://github.com/gazebosim/gz-gui/pull/467
  - https://github.com/microsoft/wslg/issues/1492
  - https://github.com/mesa/mesa/issues/3983
  - https://gitlab.freedesktop.org/mesa/mesa/-/work_items/16690
  - https://gitlab.freedesktop.org/mesa/mesa/-/merge_requests/46033
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
summary: >-
  Gazebo's memory growth when it draws through WSL's Direct3D 12 path, measured on 2026-12-03 and traced to its cause: a command-signature cache bug in Mesa's d3d12 driver (Mesa issue 16690), fixed in Mesa 26.2.7 but present in Ubuntu's 25.2.8. A one-byte patch to a private copy stopped the growth on both cards. Rates, frame rates, layers, the tracer, the fix and what to record at each layer.
provenance:
  extracted: 0.75
  inferred: 0.2
  ambiguous: 0.05
base_confidence: 0.75
lifecycle: draft
lifecycle_changed: 2026-12-03
---

# Gazebo memory leak under WSL: measurements, layer and tracing

## Result (2026-12-03)
- **Cause:** Mesa's d3d12 driver, `d3d12_get_cmd_signature()` in `src/gallium/drivers/d3d12/d3d12_cmd_signature.cpp`, looks up its cache with `&key` (the address of the pointer) instead of `key`. Every lookup misses, so each indirect draw creates a new `ID3D12CommandSignature`. Each one is held in the cache and never released. Ogre-Next draws indirectly, so Gazebo hits this on every frame.
- **Upstream:** Mesa issue 16690 "Windows ARM memory-leak" (filed 2026-10-25, about 200 MiB a minute in a game) was fixed by commit 3a2cd129 "d3d12: Fix hash lookup for command signatures" (2026-11-07, merge request 46033). The fix is in Mesa **26.2.7** (2026-11-11), 26.2.8 (2026-11-25) and **26.3.1**. Ubuntu 24.04's Mesa **25.2.8** doesn't have it. The gz-sim #2873 commenter's Mesa 26.2.3 predates it.
- **Test:** `sim/gazebo/patch_mesa_cmdsig.sh` copies Ubuntu's `libgallium-25.2.8` to `~/mesa-cmdsig-fix/` and changes one byte. At 0xd83032, `lea -0x88(%rbp),%rsi` becomes `mov -0x88(%rbp),%rsi`, the source fix in machine code. The script checks the bytes and the surrounding instructions before patching. The window loads the copy through `LD_LIBRARY_PATH`; the system's Mesa is untouched. Same scene, 120 s each, back to back:

  | Card, Mesa | Window memory | Frames per second (mean, lowest) |
  |---|---|---|
  | RTX 5060 Ti, Ubuntu's | 932 → 2,441 MB, **754 MB/min** | 106.4, 100.9 |
  | RTX 5060 Ti, patched | 623 → 623 MB, **0** | 112.6, 108.3 |
  | RX 6700 XT, Ubuntu's | 674 → 929 MB, **127 MB/min** | 93.4, 54.8 |
  | RX 6700 XT, patched | 599 → 599 MB, **0** | 118.4, 113.4 |

  The growth stopped on both cards, and the frame rate rose. Real-time factor dips (0.06-0.72) continued with the patch, so they are a separate problem.
- **In use:** `run_sim.sh` and `reopen_window.sh` load the patched copy for the window whenever `~/mesa-cmdsig-fix/` exists (`--ubuntu-mesa` to go back). The patch matches only this exact Ubuntu build. After a Mesa update the script refuses to patch, and a Mesa of 26.2.7 or later doesn't need it.
- **Server on a card too (2026-12-04, headless, 124 s each):**

  | Server draws on | CPU | Memory | Camera | Real-time factor |
  |---|---|---|---|---|
  | CPU | 642% | +17 MB | 26 fps | dips to 0.37-0.39 |
  | AMD, patched | 84% | +11 MB | 30 fps | 1.00 throughout |
  | NVIDIA, patched | 78% | +1 MB | 30 fps | 1.00 throughout |

  The camera frames matched. The real-time-factor dips came from drawing the camera in software. `run_sim.sh` now puts the server on the card when the patched copy exists. The full setup (server and window on AMD) ran 193 s with real-time factor 1.00 in all 13 readings, server 62% and window 57% CPU, window flat, server +7 MB.
- **Mesa 26.2.8 installed locally (2026-12-04):** built without sudo into `~/opt/mesa-26.2.8` (`sim/gazebo/build_mesa.sh`: official tarball checked against Mesa's published SHA256, tools and headers from Ubuntu's archive unpacked locally, meson and mako from PyPI; d3d12 driver only). `sim/gazebo/mesa_env.sh` points both Gazebo processes at it, and Ubuntu's Mesa is untouched. Checked: both processes on Mesa 26.2.8 with AMD's driver, server and window memory flat over 203 s, real-time factor 1.00 throughout, camera 30 fps. The one-byte patched copy is now only a fallback.
- **Not yet done:** the gz-sim #2873 thread doesn't know about the Mesa fix.

Gazebo grows without limit when it draws on a graphics card under WSL. This page holds every measurement taken on 2026-12-03, on the owner's PC: i9-13900K, 64 GB, AMD RX 6700 XT, RTX 5060 Ti, WSL Ubuntu 24.04 with 32 GB, Gazebo Harmonic 8.15.0, Ubuntu's Mesa 25.2.8. Commands and scripts are in `docs/SIM_SETUP.md`. The simulation setup is in [[references/drone-simulation-and-pi-setup]].

## The drawing path (which layers are involved)
| Layer | Program or library | Made by |
|---|---|---|
| Renderer | Ogre-Next inside `gz sim -g` (window) or `gz sim -s` (server, draws the drone's camera) | Gazebo |
| OpenGL to Direct3D 12 | Mesa gallium `d3d12` driver, `libgallium-25.2.8` | Mesa |
| Direct3D 12 runtime | `/usr/lib/wsl/lib/libd3d12.so`, `libd3d12core.so`, `libdxcore.so` | Microsoft (WSL) |
| Card driver, user mode | `libnvwgf2umx.so` (NVIDIA), `amdxc64.so` (AMD), loaded inside the Linux process | NVIDIA, AMD |
| Kernel bridge | `/dev/dxg` (dxgkrnl) | Microsoft |
| Windows graphics driver | host driver, reached through the VM worker `vmwp` | NVIDIA, AMD |

Software drawing (`GALLIUM_DRIVER=llvmpipe LIBGL_ALWAYS_SOFTWARE=1`) replaces everything from the d3d12 driver down with Mesa's CPU renderer.

## Measurements
- **Server, phase 5 (2 minutes each):** walking figures and camera on the GPU 105 MB/min; the same in software 0.8 MB/min at real-time factor 0.999; camera without figures 30 MB/min; figures without a camera 0. Animated, skinned figures make it much faster. The server now always draws in software: 1,234 → 1,235 MB over a 180 s tracking flight, about 5.5 CPU threads.
- **Window while hand flying, on NVIDIA:** 16.1 GB after 18.5 minutes, growing about 0.9 GB a minute. In phase 5 it reached 26.9 GB in 40 minutes and starved PX4.
- **Window, same scene, 120 s each** (drone on the ground, chase camera, figures walking; frame rate from Mesa's `GALLIUM_HUD=fps` dumped to a file):

  | Window drawn by | Growth | Frames per second (mean, lowest) | Window CPU |
  |---|---|---|---|
  | CPU (llvmpipe) | none (927 → 929 MB) | 11.2, 9.8 | 240% |
  | AMD RX 6700 XT | 163-171 MB/min (two runs) | 112.6, 94.0 | 64-67% |
  | RTX 5060 Ti | 736-779 MB/min (two runs) | 100.7, 90.7 | 76-77% |

- **Real-time factor:** brief dips to 0.09-0.65 came with every window setup while the server drew the camera in software; they stopped once the server drew on a card (2026-12-04).
- **Load with the drone on the ground:** server about 5.6 threads, window 0.8, PX4 0.2 of 32; RTX 5060 Ti 24-26% busy, 1.9 of 16.3 GB.

## Where the memory grows
- **Kind of memory** (`/proc/<pid>/smaps` before and after): anonymous memory grew (AMD 440 → 768 MB, NVIDIA 794 → 2,164 MB in 120 s). Shared-memory mappings stayed flat, and no `/dev/dxg` mappings appeared. The growth comes as new 64 MB anonymous regions, the size of glibc malloc arenas used by non-main threads; the main heap (brk) stayed at 133 MB.
- **Windows side** (`\GPU Process Memory(*)` counters): the WSL VM worker `vmwp` held more shared GPU memory on the NVIDIA card while the NVIDIA window ran, 597 → 691 MB over 1.5 minutes (about 60 MB/min). It was flat (333 MB) while the software window ran. The AMD run was not captured.
- **By library**, with the allocation tracer below, over 120 s of steady running:

  | Card | Library holding the growth | Growth | Others |
  |---|---|---|---|
  | NVIDIA | `libnvwgf2umx.so` (NVIDIA's WSL D3D12 driver) | +747 MB | Mesa `libgallium` +8.4 MB, `libd3d12core.so` +5.6 MB |
  | AMD | `libd3d12.so` (Microsoft's D3D12 runtime) | +219 MB | `libgallium` +9.8 MB, `libd3d12core.so` +6.6 MB; AMD's `amdxc64.so` flat |

  Ogre-Next, Qt, sdformat, gz-common and Ruby were flat on both.
- **What that proves and what it doesn't:** the memory sits below Mesa, in the Direct3D 12 layer. The tracer charges memory to the library that allocated it, not to the code that should have released it. If Mesa creates Direct3D 12 objects and never releases them, their memory also shows up inside the runtime or driver. That turned out to be the case: Mesa never released the command signatures it created (see Result). Its own small growth (about 4-5 MB a minute) was the cache entries.

## How the lead was found
- A report misfiled in another project's tracker (github.com/mesa/mesa #3983, the Python Mesa project, 2025-10-25, closed as the wrong project) named the `&key` lookup. Mesa's GitLab API (readable, unlike its web pages) served the 25.2.8 and main sources. The bug is in 25.2.8, and `main` has `key`.
- In Ubuntu's library the function was found without symbols: a call through vtable slot 0x148 (`ID3D12Device::CreateCommandSignature`) shortly after a `malloc` and a hash lookup whose key argument is a frame-pointer stack address.

## Upstream status (read 2026-12-03)
- gz-sim #2873 "Gazebo Harmonic WSLg memory leak" (opened 2025-04-23): open, 7 comments, last activity 2026-10-05, no assignee or linked PR. The 2026-10-03 comment (RTX 5060 laptop, Mesa 26.2.3) found it d3d12-only and asked whether anyone had reported it to Mesa. Nobody has answered.
- No Mesa or microsoft/wslg issue for it was found (Mesa's GitLab blocks automated reading, so its tracker could only be searched from outside). No report of it on native Linux with NVIDIA's driver.
- Related: gz-sim #3335 (2026-02-14), the Harmonic GUI crashing inside the d3d12 libraries under WSLg.
- Alternatives to d3d12: Harmonic has a Vulkan GUI backend (`--render-engine-gui-api-backend vulkan`, gz-gui PR #467, merged 2023-01-05; untested here). Mesa's Vulkan-over-D3D12 driver (dzn) is unreliable on NVIDIA under WSLg (microsoft/wslg #1492, open). No NVIDIA OpenGL or Vulkan driver exists for WSL.
- Gazebo is Apache-2.0, run by the Open Source Robotics Alliance. gz-sim merged 447 PRs from 2026-06-01 to 2026-12-03. In a sample of 100, the median was 1 day from opening to merge, the 75th percentile 4.1 days and the 90th 13.1 days. Many of those are maintainers' own changes and version ports. 186 PRs were open.
- The cause turned out to be in Mesa, already fixed upstream (above). It reaches this PC through a newer Mesa in Ubuntu, not through Gazebo or WSL.

## What to record at each layer to trace a leak like this
| Layer | Record | How (here) |
|---|---|---|
| Process | resident memory over time | `ps -o rss=` every few seconds |
| Memory kind | anonymous vs shared vs device mappings, and which regions are new | `/proc/<pid>/smaps` snapshots |
| Library | live bytes per allocating library | `tools/leaktrace/leaktrace.c`, preloaded into the window only (`WINDOW_PRELOAD=` in `sim/gazebo/reopen_window.sh`) |
| Function | call stacks of live allocations | heaptrack or valgrind massif (need `sudo apt install`, the owner's step); or extend leaktrace to record the second library on the stack |
| D3D12 objects | objects created and released per frame | D3D12 debug layer; a Mesa debug build with counters |
| Windows host | GPU memory per process (`vmwp` for WSL) | `\GPU Process Memory(*)\Shared Usage` and `Dedicated Usage` counters |
| Frame rate and speed | frames per second, real-time factor | `GALLIUM_HUD=fps` with `GALLIUM_HUD_DUMP_DIR`; `gz topic -e -t /stats` |
| Cause | does the growth stop when one thing changes | A/B: card, software drawing, a patched Mesa |

## The allocation tracer (`tools/leaktrace`)
- **What it does:** an `LD_PRELOAD` library. It wraps malloc, calloc, realloc, free, the aligned allocators and anonymous mmap/munmap. Each allocation is charged to the first library on its stack that isn't libc, libstdc++ or libgcc. Every 10 s it appends live bytes per library to a file.
- **Pitfalls fixed while building it:**
  - Other libraries' constructors allocate before the tracer's own constructor runs, so it now resolves the real allocator lazily.
  - The thread-local guard must use the initial-exec TLS model, or `__tls_get_addr` calls malloc and recurses until the stack overflows.
  - Don't preload it into `gz topic` (an earlier version crashed it). `reopen_window.sh` preloads it into the window only.

## Fix and workarounds in use
- **The window and the server draw on the AMD card with the local Mesa 26.2.8** (`mesa_env.sh`; no leak; the server takes about 0.6-0.8 threads instead of 6.4). `--gpu NVIDIA` switches cards; `--server-software` puts the server back on the CPU.
- **Fallbacks:** `sim/gazebo/reopen_window.sh` gives memory back without stopping the simulation; `--headless` for long runs; `--software` for the window (no leak, 11 frames a second).
- **The lasting fix is in place:** Mesa 26.2.8 in `~/opt`. When Ubuntu ships a Mesa of 26.2.7 or later, the local build can go too.

## Related
- [[references/drone-simulation-and-pi-setup]]
- [[journal/drone-simulation-session-2026-12-03]]
- [[projects/drone/drone-project-overview]]
