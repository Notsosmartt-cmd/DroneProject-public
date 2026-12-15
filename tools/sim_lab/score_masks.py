"""Count visible actor pixels in timestamp-paired Gazebo semantic captures."""
import argparse
import csv
from itertools import zip_longest
from pathlib import Path

from PIL import Image


def count_frames(capture, classes, baseline):
    images = sorted(capture.glob("f*.ppm"))
    masks = sorted(capture.glob("label*.ppm"))
    if not images:
        raise ValueError(f"no RGB frames in {capture}")
    for image_path, mask_path in zip_longest(images, masks):
        if not image_path or not mask_path or image_path.stem[1:] != mask_path.stem[5:]:
            raise ValueError(f"unmatched frames: {image_path}, {mask_path}")
        with Image.open(image_path) as image, Image.open(mask_path) as mask:
            if mask.size != image.size or mask.mode != "RGB":
                raise ValueError(f"unexpected label image format: {mask_path}")
            colors = mask.getcolors(maxcolors=len(classes) + 1)
            counts = {tuple([i] * 3): 0 for i in range(len(classes) + 1)}
            if colors is None or any(color not in counts for _, color in colors):
                raise ValueError(f"unrecognized semantic labels: {mask_path}")
            for count, color in colors:
                counts[color] = count
        if baseline is not None:
            control = baseline / image_path.name
            if control.read_bytes() != image_path.read_bytes():
                raise ValueError(f"RGB frame differs from its control: {image_path.name}")
        yield [image_path.name, int(image_path.stem[1:]) / 1000, *counts.values()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--classes", nargs="*", default=[], help="entity names in figure-view --label order")
    parser.add_argument("--baseline", type=Path, help="optional RGB-only capture at the same timestamps")
    args = parser.parse_args()
    try:
        rows = list(count_frames(args.capture, args.classes, args.baseline))
        with args.output.open("x", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(["rgb_frame", "time_s", "background_pixels", *args.classes])
            writer.writerows(rows)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Counted semantic pixels on {len(rows)} timestamp-matched frames.")


if __name__ == "__main__":
    main()
