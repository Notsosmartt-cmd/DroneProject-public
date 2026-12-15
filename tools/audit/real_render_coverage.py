"""Compare the reviewed phone crops with existing synthetic crop indexes locally."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageDraw


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def size_band(side):
    return sum(side >= limit for limit in (128, 256, 512))


def sheet(path, cards):
    canvas = Image.new("RGB", (1000, 160 * ((len(cards) + 7) // 8)), "#222222")
    draw = ImageDraw.Draw(canvas)
    for index, (source, caption) in enumerate(cards):
        x, y = (index % 8) * 125, (index // 8) * 160
        with Image.open(source) as image:
            image.thumbnail((120, 125))
            canvas.paste(image, (x, y))
        draw.multiline_text((x, y + 126), caption, fill="white")
    canvas.save(path, quality=91)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("real", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("indexes", type=Path, nargs="+")
    args = parser.parse_args()
    real = read_csv(args.real / "reviewed.csv")
    raw_boxes = read_csv(args.real / "boxes.csv")
    boxes = {row["id"]: row for row in raw_boxes}
    raw_frames = read_csv(args.real / "frames.csv")
    frames = {(r["video"], int(r["second"])): r for r in raw_frames}
    if len(boxes) != len(raw_boxes) or len(frames) != len(raw_frames):
        raise ValueError("Duplicate proposal or frame key")
    if len({row["id"] for row in real}) != len(real):
        raise ValueError("Duplicate reviewed ID")
    seen_hashes = set()
    for row in real:
        box = boxes[row["id"]]
        if any(row[key] != box[key] for key in box):
            raise ValueError(f"Proposal metadata differs for {row['id']}")
        frame = frames[row["video"], int(row["second"])]
        x1, y1, x2, y2 = (int(row[k]) for k in ("x1", "y1", "x2", "y2"))
        if not (0 <= x1 < x2 <= int(frame["width"]) and 0 <= y1 < y2 <= int(frame["height"])):
            raise ValueError(f"Box outside corrected frame for {row['id']}")
        file = args.real / "reviewed" / row["label"] / (row["id"] + ".jpg")
        sha = hashlib.sha256(file.read_bytes()).hexdigest()
        if sha != row["sha256"] or sha in seen_hashes:
            raise ValueError(f"Invalid or repeated reviewed image for {row['id']}")
        seen_hashes.add(sha)
        row.update(path=str(file), side=max(x2 - x1, y2 - y1), brightness=frame["brightness"],
                   pose="unknown", heading="unknown", lighting="unknown", obstruction="unknown")

    args.output.mkdir(parents=True, exist_ok=False)
    coverage, matches, summary = [], [], []
    write_csv(args.output / "reviewed_verified.csv", real)
    uncertain = [r for r in real if r["label"] == "cant_tell"]
    sheet(args.output / "uncertain_blind.jpg",
          [(r["path"], r["id"]) for r in sorted(uncertain, key=lambda r: r["id"])])
    for index in args.indexes:
        batch = index.parent.parent
        name = f"{batch.parents[1].name}/{batch.name}"
        rows = read_csv(index)
        kept = [r for r in rows if r["file"]]
        groups = defaultdict(list)
        still_splits = defaultdict(set)
        for r in kept:
            path = index.parent / r["split"] / r["label"] / r["file"]
            if not path.is_file():
                raise FileNotFoundError(path)
            still_splits[r["scene"], r["still"]].add(r["split"])
            groups[r["split"], r["label"], size_band(int(r["side_px"]))].append((r, path))
        overlap = [key for key, splits in still_splits.items() if len(splits) > 1]
        if overlap:
            raise ValueError(f"{name}: retained stills cross splits: {overlap[:5]}")
        summary.append(dict(batch=name, rows=len(rows), kept=len(kept), stills=len(still_splits),
                            rejected=dict(Counter(r["reason"] for r in rows if not r["file"]))))
        for (split, label, band), group in sorted(groups.items()):
            coverage.append(dict(source=name, split=split, label=label, size_band=band, count=len(group),
                                 scenes=len({r["scene"] for r, _ in group})))
        # Match held-out renders by label and padded side only. Pose and angle are not inferred.
        for r in real:
            candidates = groups.get(("test", r["label"], size_band(r["side"])), [])
            match = min(candidates, key=lambda item: abs(int(item[0]["side_px"]) - r["side"]), default=None)
            exemplar, path = match or ({}, "")
            matches.append(dict(batch=name, real_id=r["id"], real_path=r["path"], label=r["label"],
                                real_side=r["side"], render_path=str(path), render_side=exemplar.get("side_px", ""),
                                render_pose=exemplar.get("state", ""), render_heading=exemplar.get("heading_to_camera_deg", ""),
                                render_light=exemplar.get("light", ""), render_overlap=exemplar.get("overlap", "")))
    for (video, label, band), count in sorted(Counter(
            (r["video"], r["label"], size_band(r["side"])) for r in real).items()):
        coverage.append(dict(source=video, split="reference", label=label, size_band=band, count=count, scenes=""))
    write_csv(args.output / "coverage.csv", coverage)
    write_csv(args.output / "size_matches.csv", matches)
    examples = [r for r in matches if r["render_path"] and r["label"] == "target" and
                r["real_id"].split("_")[1] in ("2643", "2645")]
    if examples:
        sample = examples[::max(1, len(examples) // 12)][:12]
        sheet(args.output / "paired_examples.jpg", [
            card for r in sample for card in (
                (r["real_path"], f"{r['real_id']}\n{r['real_side']} px"),
                (r["render_path"], f"{r['batch'].split('_')[0]} {r['render_side']} px\n{r['render_pose']}"),
            )
        ])
    report = dict(reviewed=len(real), proposals=len(boxes), unreviewed=len(boxes) - len(real),
                  size_bands=["<128", "128–255", "256–511", "512+"],
                  unmatched=dict(Counter(r["batch"] for r in matches if not r["render_path"])), batches=summary)
    (args.output / "summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
