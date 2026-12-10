"""Write a batch's batch.json from what was rendered (stills by scene and split, weather, cells, generator options).

    python -I batch_record.py BATCH_DIR "purpose" "generator command" [--note "..."]

Reads BATCH_DIR/frames/<scene>/meta.json (env_render.py). Keeps any "history" and "checked" entries already in batch.json.
"""
import json
import sys
from collections import Counter
from pathlib import Path


def main():
    args = sys.argv[1:]
    note = None
    if "--note" in args:
        k = args.index("--note")
        note, args = args[k + 1], args[:k] + args[k + 2:]
    batch, purpose, generator = Path(args[0]), args[1], args[2]
    old = json.loads((batch / "batch.json").read_text()) if (batch / "batch.json").exists() else {}
    scenes, splits, weather, cells, roles, times, starts, ends = {}, Counter(), Counter(), Counter(), Counter(), [], [], []
    for meta_file in sorted((batch / "frames").glob("*/meta.json")):
        m = json.loads(meta_file.read_text())
        im = m["images"]
        scenes[m["scene"]] = {"stills": len(im), "seed": m["seed"], "use": m["scene_use"], "speed": m.get("speed"), "v32": m.get("v32")}
        for x in im:
            splits[x["split"]] += 1
            weather[(x.get("weather") or {}).get("kind", "clear")] += 1
            if x.get("cell"):
                cells[x["cell"]["index"]] += 1
            for p in x["people"]:
                roles[p["role"]] += 1
            times.append(x["search_seconds"] + x["seconds"] + x["id_seconds"])
    version = batch.parent.parent.name
    rec = {"batch": batch.name, "version": version, "purpose": purpose, "generator": generator,
           "scenes": scenes, "stills": sum(s["stills"] for s in scenes.values()), "stills by split": dict(splits),
           "stills by weather": dict(weather), "people by role": dict(roles),
           "grid cells used": len(cells), "stills per cell (min, max)": [min(cells.values()), max(cells.values())] if cells else None,
           "seconds per still (mean, from the records)": round(sum(times) / max(1, len(times)), 1)}
    for key in ("rendered", "history", "checked", "people", "crops by split and label", "excluded stills"):
        if key in old:
            rec[key] = old[key]
    if note:
        rec.setdefault("history", []).append(note)
    (batch / "batch.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in rec.items() if k != "scenes"}, indent=1))


if __name__ == "__main__":
    main()
