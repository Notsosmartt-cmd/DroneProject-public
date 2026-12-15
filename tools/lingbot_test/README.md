# Local test of the LingBot-Map models (v1 and 2.0)

Staged 2026-12-10 on the owner's request. **Staged means ready, not run: start a test only when the owner says so.**
Some runs were made on 2026-12-10 against that instruction; their results are findings 103 and 104 in the wiki. Wiki pages: `wiki/references/drone-lingbot-map-v1-model.md`,
`wiki/references/drone-lingbot-map-v2-model.md` (links, files, results) and the index
`wiki/references/drone-research-index-2026-12-10.md`. Background only: neither model can run on the drone's Pi 4.

## Where things are (WSL, `~/lingbot/`, not in git)

| Path | What |
|---|---|
| `~/lingbot/lingbot-map/` | v1 code (`Robbyant/lingbot-map`), with its example scenes `example/courthouse`, `university`, `loop` |
| `~/lingbot/lingbot-map-v2/` | 2.0 code (`Robbyant/lingbot-map-v2`) |
| `~/lingbot/weights/v1/` | `lingbot-map-long.pt`, `lingbot-map.pt`, `skyseg_batch.onnx`, `config.json`, the model card |
| `~/lingbot/weights/v2/` | `model.safetensors`, `config.json`, `SHA256SUMS`, the model card, licence |
| `~/lingbot/data/v2-examples/` | the 2.0 example scenes (tar files and their extracted folders) |
| `~/lingbot/data/videos/` | demo videos: the 2.0 demo, three v1 demo clips, and the README clips |
| `~/lingbot/venv1/`, `~/lingbot/venv2/` | Python 3.12 environments: PyTorch 2.8.0 for CUDA 12.8, the package, FlashInfer 0.7.7 |
| `~/lingbot/cuda-12.8-tk/` | the CUDA 12.8 compiler (`nvcc`), runtime headers and CCCL from conda-forge (installed with `~/lingbot/tools/bin/micromamba`, no sudo), for FlashInfer's first-use kernel builds |
| `~/lingbot/cuda_env.sh` | sets `CUDA_HOME`, `PATH`, `LD_LIBRARY_PATH`, `LIBRARY_PATH` (WSL's `libcuda.so` lives in `/usr/lib/wsl/lib`), and the arch list `12.0`; `run_tests.sh` sources it |

Downloaded with `curl` from Hugging Face and GitHub; checksums matched (wiki pages). FlashInfer caches its built kernels in
`~/.cache/flashinfer/0.7.7/120a/`; the first run of each model builds them.

Why the extra compiler: FlashInfer builds its kernels with `nvcc` the first time, WSL had no CUDA toolkit and no
password-free sudo, and NVIDIA's pip wheel for CUDA 12.8 carries `ptxas` but not the `nvcc` driver. FlashInfer's link
step also needs `-lcuda`, which in WSL is `/usr/lib/wsl/lib/libcuda.so` (linked into the toolkit's `lib64` and
`lib64/stubs`). A paged-attention check after that matched PyTorch's attention to 0.002 (BF16).

## Running a test

Heavy jobs go through the guard, in the NVIDIA card's lane, never beside a Blender render or training:

```
python -I tools/heavy_guard.py run --lane rtx lingbot-v1 -- wsl -d Ubuntu-24.04 bash /mnt/g/DroneProject/tools/lingbot_test/run_tests.sh v1-long courthouse
python -I tools/heavy_guard.py run --lane rtx lingbot-v2 -- wsl -d Ubuntu-24.04 bash /mnt/g/DroneProject/tools/lingbot_test/run_tests.sh v2 courthouse
```

`run_tests.sh <model> <scene> [extra args]`: models `v1-long`, `v1-balanced`, `v1-long-sdpa`, `v2`; scenes `courthouse`,
`university`, `loop` (v1 only), `bund` (v2 example). Results land in `tools/lingbot_test/results/<date>/<tag>/`:
`summary.json` (speed, memory, settings), `trajectory.png`, `depth_previews.png`, `points.ply`, `poses.npz`, `run.log`.

- `run_v1.py` uses v1's own `demo.py` functions (image loading, model build, post-processing) without its viewer.
- `run_v2.py` uses the 2.0 package's streaming API (`load_model`, `create_stream`, `online`) frame by frame.
- `common.py` writes the plots, the point cloud and the summary.

The interactive viewers (`demo.py` in each repository) open a browser view on port 8080 and are not part of the timed
test.
