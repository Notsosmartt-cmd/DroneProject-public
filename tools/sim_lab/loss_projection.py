"""Diagnose saved loss windows using timestamped poses and captured camera geometry."""
import argparse
from bisect import bisect_left
from collections import Counter
import gzip
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from loss_trace import read_vision, trace

WAYPOINT_Z = 1.0
TORSO_Z = 1.2


def torso_position(drone, figure, camera, offset):
    """Project the same torso point as the truth bridge, without occlusion."""
    px, py, pz, w, x, y, z = drone
    length = math.sqrt(w * w + x * x + y * y + z * z)
    if length < 1e-6:
        return "invalid-attitude"
    w, x, y, z = (component / length for component in (w, x, y, z))
    rotation = (
        (1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)),
        (2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)),
        (2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)),
    )
    delta = figure[0] - px, figure[1] - py, figure[2] - WAYPOINT_Z + TORSO_Z - pz
    forward, left, up = (sum(rotation[j][i] * delta[j] for j in range(3)) - offset[i]
                         for i in range(3))
    tilt = math.radians(camera["tilt_down_deg"])
    depth = forward * math.cos(tilt) - up * math.sin(tilt)
    if depth <= 0.1:
        return "behind-or-near-clip"
    width, height = camera["image"]
    fx = (width / 2) / math.tan(math.radians(camera["hfov_deg"]) / 2)
    camera_up = forward * math.sin(tilt) + up * math.cos(tilt)
    u, v = width / 2 - fx * left / depth, height / 2 - fx * camera_up / depth
    outside_x, outside_y = not 0 <= u < width, not 0 <= v < height
    if outside_x and outside_y:
        return "outside-both"
    if outside_x:
        return "outside-horizontal"
    if outside_y:
        return "outside-vertical"
    return "torso-in-frame"


def matched_frame(frames, times, timestamp, max_gap):
    index = bisect_left(times, timestamp)
    neighbours = times[max(0, index - 1):index + 1]
    if not neighbours:
        return None
    chosen = min(range(max(0, index - 1), min(len(times), index + 1)),
                 key=lambda i: abs(times[i] - timestamp))
    return frames[chosen] if abs(times[chosen] - timestamp) <= max_gap else None


def diagnose(directory):
    loss = trace(directory)
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    camera, actor = manifest["camera"], manifest["scenario"]["actor"]
    with gzip.open(directory / "flight.json.gz", "rt", encoding="utf-8") as stream:
        data = json.load(stream)
    if data["world"] != manifest["scenario"]["world"]:
        raise ValueError(f"{directory}: truth file belongs to a different world")
    frames = data["frames"]
    times = [frame["sim_s"] for frame in frames]
    if any(a > b for a, b in zip(times, times[1:])):
        raise ValueError(f"{directory}: simulator time went backwards")
    max_gap = 1 / data["fps"] + 0.002
    vision = read_vision(directory)
    for event in loss["interruptions"]:
        counts = Counter()
        for receive_time, row in vision:
            if not event["start_control_s"] <= receive_time < event["end_control_s"]:
                continue
            frame = matched_frame(frames, times, float(row["stamp_s"]), max_gap)
            figure = frame["figures"].get(actor) if frame is not None else None
            state = torso_position(frame["drone"], figure, camera, data["camera_offset"]) if figure else "unmatched"
            counts[state] += 1
        event["pose_projection"] = dict(sorted(counts.items()))
    return loss


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("attempts", type=Path, nargs="+")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    content = json.dumps([diagnose(path) for path in args.attempts], indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(content)
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
