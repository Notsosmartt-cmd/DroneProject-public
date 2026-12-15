"""Local test of LingBot-Map 2.0 (Robbyant/lingbot-map-v2, base streaming model) on one image folder.

Uses the package's own streaming API (load_model, create_stream, online) frame by frame, as the README shows. Records
load time, per-frame time (steady state from --steady-from onward), peak GPU memory, and writes a trajectory plot,
depth previews, a point cloud and summary.json.

    venv2/bin/python run_v2.py --checkpoint ~/lingbot/weights/v2/model.safetensors \
        --config ~/lingbot/weights/v2/config.json --images <folder> --out <results dir> --tag v2-courthouse
"""
import argparse
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--images", required=True)
    ap.add_argument("--first-k", type=int, default=None)
    ap.add_argument("--no-compile", action="store_true", help="eager PyTorch instead of torch.compile")
    ap.add_argument("--backbone-bf16", action="store_true", help="keep the backbone weights in BF16 (load_model option)")
    ap.add_argument("--steady-from", type=int, default=32, help="first frame counted in the steady-state speed")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()

    out = Path(a.out) / a.tag
    out.mkdir(parents=True, exist_ok=True)
    import torch
    from lingbot_map2 import load_model
    from lingbot_map2.utils.load_fn import image_paths, load_images, uniform_keyframe_ids

    summary = {
        "model": "lingbot-map 2.0 base streaming",
        "tag": a.tag,
        "checkpoint": os.path.basename(a.checkpoint),
        "images": a.images,
        "compile": not a.no_compile,
        "backbone_bf16": a.backbone_bf16,
        "gpu": torch.cuda.get_device_name(0),
        "torch": torch.__version__,
    }
    try:
        import flashinfer

        summary["flashinfer"] = getattr(flashinfer, "__version__", "?")
    except Exception as e:  # noqa: BLE001
        summary["flashinfer"] = f"not importable: {type(e).__name__}"

    t0 = time.time()
    model = load_model(a.checkpoint, config=a.config, device="cuda:0", compile=not a.no_compile,
                       backbone_bf16=a.backbone_bf16)
    torch.cuda.synchronize()
    summary["load_s"] = round(time.time() - t0, 1)
    summary["weights_gb_on_gpu"] = round(torch.cuda.memory_allocated() / 1e9, 2)
    cfg = model.config
    summary.update(input_wh=[cfg.width, cfg.height], scale_frames=cfg.scale_frames, window=cfg.sliding_window)

    paths = image_paths(a.images, None)
    if a.first_k:
        paths = paths[: a.first_k]
    n = len(paths)
    keyframes = set(uniform_keyframe_ids(n, prefix=cfg.scale_frames))
    summary.update(frames=n, keyframes=len(keyframes))

    torch.cuda.reset_peak_memory_stats()
    times, c2w, K, depth, conf, idx = [], [], [], {}, {}, []
    picks = {0, n // 2, n - 1}
    t_all = time.time()
    with model.create_stream() as stream:
        for i, p in enumerate(paths):
            torch.cuda.synchronize()
            t = time.time()
            pred = stream.online(str(p), persistent=i in keyframes)
            torch.cuda.synchronize()
            times.append(time.time() - t)
            if pred is None:
                continue
            for j, fi in enumerate(range(i + 1 - len(pred["poses_c2w"]), i + 1)):
                c2w.append(np.asarray(pred["poses_c2w"][j], np.float32))
                K.append(np.asarray(pred["intrinsics"][j], np.float32))
                idx.append(fi)
                if fi % 10 == 0 or fi in picks:
                    depth[fi] = np.asarray(pred["depth"][j])[..., 0]
                    conf[fi] = np.asarray(pred["depth_conf"][j])
    total = time.time() - t_all
    steady = times[a.steady_from:] if n > a.steady_from + 5 else times[cfg.scale_frames:]
    summary.update(
        total_s=round(total, 2),
        fps_overall=round(n / total, 2),
        fps_steady=round(len(steady) / sum(steady), 2) if steady else None,
        frame_ms_median=round(float(np.median(steady)) * 1000, 1) if steady else None,
        frame_ms_p95=round(float(np.percentile(steady, 95)) * 1000, 1) if steady else None,
        first_frames_s=round(sum(times[: cfg.scale_frames]), 1),
        peak_alloc_gb=round(torch.cuda.max_memory_allocated() / 1e9, 2),
        peak_reserved_gb=round(torch.cuda.max_memory_reserved() / 1e9, 2),
    )

    common.write_summary(out / "summary.json", summary)  # keep the measurements even if a plot fails later

    c2w, K = np.stack(c2w), np.stack(K)
    centres = common.camera_centres(c2w)
    summary["path_length_model_units"] = round(common.path_length(centres), 3)
    np.savez_compressed(out / "poses.npz", c2w=c2w, intrinsics=K, frame_index=np.array(idx),
                        frame_paths=np.array([p.name for p in paths]))
    common.plot_trajectory(out / "trajectory.png", centres, a.tag)
    rgb = {}
    for fi in sorted(depth):
        im = load_images([paths[fi]], width=cfg.width, height=cfg.height)  # may carry a batch and a frame axis
        im = im.reshape(-1, 3, im.shape[-2], im.shape[-1])[0]
        rgb[fi] = im.permute(1, 2, 0).float().numpy()
    pick_list = sorted(picks)
    common.plot_depth_previews(out / "depth_previews.png", [rgb[i] for i in pick_list], [depth[i] for i in pick_list],
                               [f"frame {i}" for i in pick_list])
    pos = {fi: k for k, fi in enumerate(idx)}
    pts, cols = [], []
    for fi in sorted(depth):
        if fi % 10:
            continue
        p, c = common.unproject(depth[fi], K[pos[fi]], c2w[pos[fi]], rgb[fi], stride=4, conf=conf[fi], conf_keep=0.6)
        pts.append(p)
        cols.append(c)
    pts, cols = np.concatenate(pts), np.concatenate(cols)
    common.write_ply(out / "points.ply", pts, cols)
    summary["ply_points"] = int(len(pts))
    common.write_summary(out / "summary.json", summary)


if __name__ == "__main__":
    main()
