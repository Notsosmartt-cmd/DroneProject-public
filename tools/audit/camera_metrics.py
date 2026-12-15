"""Measure explicit denominators in the simulator's projected camera view."""
import math
import statistics


def target_box(payload, actor):
    fields = next((part.split(":") for part in payload.split("|")
                   if part.startswith(actor + ":")), None)
    if fields is None:
        return None
    try:
        visible = {"0": False, "1": True}[fields[1]]
        x1, y1, x2, y2 = map(float, fields[2:6])
    except (IndexError, KeyError, ValueError):
        return None
    if not all(math.isfinite(value) for value in (x1, y1, x2, y2)) or x1 >= x2 or y1 >= y2:
        return None
    return visible, x1, y1, x2, y2


def window(samples, actor, width, height):
    counts = dict(frames=len(samples), missing_truth=0, visible=0, fully_framed_visible=0,
                  visible_edge_cut=0, projected_center_in_middle_60=0, locked_seen=0)
    for row in samples:
        counts["locked_seen"] += row["locked_seen"] == "1"
        box = target_box(row["truth"], actor)
        if box is None:
            counts["missing_truth"] += 1
            continue
        visible, x1, y1, x2, y2 = box
        counts["projected_center_in_middle_60"] += 0.2 * width <= (x1 + x2) / 2 <= 0.8 * width
        if visible:
            counts["visible"] += 1
            full = x1 > 3 and y1 > 3 and x2 < width - 3 and y2 < height - 3
            counts["fully_framed_visible"] += full
            counts["visible_edge_cut"] += not full
    counts["frames_with_truth"] = counts["frames"] - counts["missing_truth"]
    return counts


def measure(samples, controls, actor, camera):
    width, height = camera["image"]
    stamps = [float(row["stamp_s"]) for row in samples]
    receive = [float(row["rx_s"]) for row in samples]
    capture_intervals = [b - a for a, b in zip(stamps, stamps[1:]) if b > a]
    receive_intervals = [b - a for a, b in zip(receive, receive[1:]) if b > a]
    result = dict(camera=camera, actor=actor, first_tracking_s=None, active_end_s=None,
                  full_follow=None, seconds_12_to_18=None,
                  capture_interval_median_s=statistics.median(capture_intervals) if capture_intervals else None,
                  receive_interval_median_s=statistics.median(receive_intervals) if receive_intervals else None)
    start = next((i for i, row in enumerate(controls) if row["state"] == "tracking"), None)
    if start is None:
        return result
    active = {"tracking", "lost", "holding"}
    end = next((i for i in range(len(controls) - 1, start - 1, -1)
                if controls[i]["state"] in active), start)
    first_s, last_s = [float(controls[index]["t_s"]) for index in (start, end)]
    full = [row for row, rx in zip(samples, receive) if first_s <= rx <= last_s]
    restricted = [row for row in full if first_s + 12 <= float(row["rx_s"]) <= first_s + 18]
    result.update(first_tracking_s=first_s, active_end_s=last_s,
                  full_follow=window(full, actor, width, height),
                  seconds_12_to_18=window(restricted, actor, width, height))
    return result
