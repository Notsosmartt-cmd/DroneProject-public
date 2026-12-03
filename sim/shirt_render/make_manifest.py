"""Label and timestamp one version of the synthetic data in aggregate.

    python make_manifest.py synthetic_data/<version folder> notes.md

Writes MANIFEST.md (the readable record), manifest.json and index.csv (one row per image).
Render windows come from file system times: a scene set starts when its folder was created
and ends when its meta.json was last written. Image times are when that file was written,
which for processed images is the processing step, not the render.
"""
import csv
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

IMAGES = {".png", ".jpg", ".jpeg"}


def stamp(seconds):
    return datetime.fromtimestamp(seconds).astimezone().isoformat(timespec="seconds")


def main():
    root = Path(sys.argv[1]).resolve()
    notes = Path(sys.argv[2]).read_text(encoding="utf-8")
    labels = {}                                       # (set folder, image stem) -> scene record
    sets = []
    for meta_path in sorted(root.rglob("meta.json")):
        folder = meta_path.parent
        meta = json.loads(meta_path.read_text())
        scenes = meta["images"]
        for s in scenes:
            labels[(folder, s["file"])] = (meta.get("seed"), s)
        sets.append({"set": folder.relative_to(root).as_posix(), "seed": meta.get("seed"), "scenes": len(scenes),
                     "size": f"{meta.get('width')}x{meta.get('height')}",
                     "person_boxes": sum(len(s["people"]) for s in scenes),
                     "target_boxes": sum(p["target"] for s in scenes for p in s["people"]),
                     "render_started": stamp(folder.stat().st_ctime), "render_finished": stamp(meta_path.stat().st_mtime)})
    rows, groups = [], Counter()
    for path in sorted(root.rglob("*")):
        if path.suffix.lower() not in IMAGES or not path.is_file():
            continue
        rel = path.relative_to(root)
        key = (path.parent.parent, path.stem)
        seed, scene = labels.get(key, (None, None))
        group = "/".join(rel.parts[:-1]) or "."
        groups[group] += 1
        rows.append({"path": rel.as_posix(), "group": group, "written_at": stamp(path.stat().st_mtime), "seed": seed,
                     "light": scene and scene.get("light"), "ground": scene and scene.get("ground"),
                     "camera_height_m": scene and scene.get("camera_height_m"),
                     "people": scene and len(scene["people"]), "targets": scene and sum(p["target"] for p in scene["people"])})
    with open(root / "index.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    times = [r["written_at"] for r in rows]
    totals = {"version": root.name, "manifest_written": stamp(datetime.now().timestamp()), "image_files": len(rows),
              "first_image_written": min(times), "last_image_written": max(times),
              "scenes": sum(s["scenes"] for s in sets), "person_boxes": sum(s["person_boxes"] for s in sets),
              "target_boxes": sum(s["target_boxes"] for s in sets)}
    (root / "manifest.json").write_text(json.dumps({"totals": totals, "scene_sets": sets, "images_by_folder": groups}, indent=1))
    lines = [f"# Synthetic data: {root.name}", "", notes.strip(), "", "## Totals", "", "| Item | Value |", "|---|---|"]
    lines += [f"| {k.replace('_', ' ')} | {v} |" for k, v in totals.items()]
    lines += ["", "## Scene sets", "", "| Set | Seed | Scenes | Person boxes | Target boxes | Render started | Render finished |",
              "|---|---|---|---|---|---|---|"]
    lines += [f"| {s['set']} | {s['seed']} | {s['scenes']} | {s['person_boxes']} | {s['target_boxes']} | {s['render_started']} | {s['render_finished']} |"
              for s in sets]
    lines += ["", "## Image files by folder", "", "| Folder | Files |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in sorted(groups.items())]
    lines += ["", "Every image is listed with its time in `index.csv`; the same figures are in `manifest.json`."]
    (root / "MANIFEST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(totals))


if __name__ == "__main__":
    main()
