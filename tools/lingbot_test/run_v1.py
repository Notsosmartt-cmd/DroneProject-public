"""Local test of LingBot-Map v1 (Robbyant/lingbot-map): one checkpoint, one image folder, streaming inference.

Uses the repository's own demo.py functions (image loading, model building, post-processing) so the numbers match
what demo.py would do, without starting its browser viewer. Records load time, the first (warm-up) run, the timed run's
frames per second, peak GPU memory, and writes a trajectory plot, depth previews, a point cloud and summary.json.

    venv1/bin/python run_v1.py --checkpoint ~/lingbot/weights/v1/lingbot-map-long.pt \
        --images ~/lingbot/lingbot-map/example/courthouse --out <results dir> --tag v1-long-courthouse
"""
import argparse
import os
import sys
import time
import types
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.expanduser("~/lingbot/lingbot-map"))
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--images", required=True)
    ap.add_argument("--first-k", type=int, default=None)
    ap.add_argument("--use-sdpa", action="store_true", help="plain PyTorch attention instead of FlashInfer")
    ap.add_argument("--num-scale-frames", type=int, default=8)
    ap.add_argument("--window", type=int, default=64)
    ap.add_argument("--camera-iterations", type=int, default=4)
    ap.add_argument("--warmup-frames", type=int, default=24, help="frames in the untimed first run (kernel compiles)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()

    out = Path(a.out) / a.tag
    out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, a.repo)
    os.chdir(a.repo)
    import torch
    import demo  # the repository's demo.py; its main() only runs as a script

    dev = torch.device("cuda")
    summary = {
        "model": "lingbot-map v1",
        "tag": a.tag,
        "checkpoint": os.path.basename(a.checkpoint),
        "images": a.images,
        "attention": "sdpa" if a.use_sdpa else "flashinfer",
        "num_scale_frames": a.num_scale_frames,
        "window": a.window,
        "camera_iterations": a.camera_iterations,
        "gpu": torch.cuda.get_device_name(0),
        "torch": torch.__version__,
    }
    try:
        import flashinfer

        summary["flashinfer"] = getattr(flashinfer, "__version__", "?")
    except Exception as e:  # noqa: BLE001
        summary["flashinfer"] = f"not importable: {type(e).__name__}"

    t0 = time.time()
    images, paths, _ = demo.load_images(image_folder=a.images, first_k=a.first_k, image_size=518, patch_size=14)
    ns = types.SimpleNamespace(
        mode="streaming", image_size=518, patch_size=14, enable_3d_rope=True, max_frame_num=1024,
        kv_cache_sliding_window=a.window, num_scale_frames=a.num_scale_frames, use_sdpa=a.use_sdpa,
        camera_num_iterations=a.camera_iterations, model_path=a.checkpoint,
    )
    model = demo.load_model(ns, dev)
    dtype = torch.bfloat16
    model.aggregator = model.aggregator.to(dtype=dtype)  # as demo.py does: trunk in BF16, heads in FP32
    images = images.to(dev)
    n, _, h, w = images.shape
    summary.update(frames=int(n), input_wh=[int(w), int(h)], load_s=round(time.time() - t0, 1),
                   weights_gb_on_gpu=round(torch.cuda.memory_allocated() / 1e9, 2))

    # Untimed first run: FlashInfer compiles its kernels for this GPU the first time.
    k = min(a.warmup_frames, n)
    torch.cuda.synchronize()
    t1 = time.time()
    with torch.no_grad(), torch.amp.autocast("cuda", dtype=dtype):
        model.inference_streaming(images[:k], num_scale_frames=a.num_scale_frames, keyframe_interval=1,
                                  output_device=torch.device("cpu"))
    torch.cuda.synchronize()
    summary["warmup_s"] = round(time.time() - t1, 1)
    summary["warmup_frames"] = int(k)

    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    kf = max(1, (n + 319) // 320)
    t2 = time.time()
    with torch.no_grad(), torch.amp.autocast("cuda", dtype=dtype):
        preds = model.inference_streaming(images, num_scale_frames=a.num_scale_frames, keyframe_interval=kf,
                                          output_device=torch.device("cpu"))
    torch.cuda.synchronize()
    dt = time.time() - t2
    summary.update(
        keyframe_interval=kf,
        infer_s=round(dt, 2),
        fps_mean=round(n / dt, 2),
        peak_alloc_gb=round(torch.cuda.max_memory_allocated() / 1e9, 2),
        peak_reserved_gb=round(torch.cuda.max_memory_reserved() / 1e9, 2),
    )

    preds, imgs = demo.postprocess(preds, images)
    w2c = preds["extrinsic"].float().numpy()  # [N, 3, 4]
    K = preds["intrinsic"].float().numpy()  # [N, 3, 3]
    depth = preds["depth"].float().numpy()
    conf = preds["depth_conf"].float().numpy() if "depth_conf" in preds else None
    depth = depth[..., 0] if depth.ndim == 4 else depth
    c2w = np.zeros((n, 4, 4), np.float32)
    R, t = w2c[:, :3, :3], w2c[:, :3, 3]
    c2w[:, :3, :3] = np.transpose(R, (0, 2, 1))
    c2w[:, :3, 3] = -np.einsum("nij,nj->ni", np.transpose(R, (0, 2, 1)), t)
    c2w[:, 3, 3] = 1.0
    rgb = imgs.permute(0, 2, 3, 1).float().numpy()

    centres = common.camera_centres(c2w)
    summary["path_length_model_units"] = round(common.path_length(centres), 3)
    np.savez_compressed(out / "poses.npz", c2w=c2w, intrinsics=K, frame_paths=np.array([os.path.basename(p) for p in paths]))
    common.plot_trajectory(out / "trajectory.png", centres, a.tag)
    picks = [0, n // 2, n - 1]
    common.plot_depth_previews(out / "depth_previews.png", [rgb[i] for i in picks], [depth[i] for i in picks],
                               [f"frame {i}" for i in picks])
    pts, cols = [], []
    for i in range(0, n, 10):
        p, c = common.unproject(depth[i], K[i], c2w[i], rgb[i], stride=4,
                                conf=None if conf is None else conf[i], conf_keep=0.6)
        pts.append(p)
        cols.append(c)
    pts, cols = np.concatenate(pts), np.concatenate(cols)
    common.write_ply(out / "points.ply", pts, cols)
    summary["ply_points"] = int(len(pts))
    common.write_summary(out / "summary.json", summary)


if __name__ == "__main__":
    main()
