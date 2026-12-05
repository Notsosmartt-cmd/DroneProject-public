"""Assemble training data from named pools without mixing them (rules: docs/DATA_POOLS.md).

    python pools.py list                         show every registered pool
    python pools.py build recipes/NAME.json      build runs/NAME/view (classifier) or runs/NAME/data.yaml (detector)

A recipe names, for train / val / test, which pools, splits and batches to read. Pools stay where they are; a
classifier view is made of hard links (no copies) under runs/<recipe>/view/{train,val,test}/{class}/, file names
prefixed with pool and batch, and runs/<recipe>/view.json records where every image came from. A detector recipe
writes runs/<recipe>/data.yaml listing the pool folders directly (Ultralytics reads several image folders).

Refused, with an error: a pool or split not in the registry; a pool used outside its allowed splits (test-only pools
can never train, nor test-only batches such as v3 calib; withdrawn batches and deprecated pools are refused in any role); one pool/split/batch in two roles; pools of different label schemes in one recipe unless the recipe
gives an explicit class map for that pool; training crops from a test-only scene or a held-out sky (checked in the
pool's index.csv where it records them).
"""
import csv
import json
import os
import shutil
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REGISTRY = HERE / "data_pools.json"
TEST_SCENES = {"summer_garden", "winter_forest", "desert_highway"}
HELD_OUT_SKIES = {"rural_asphalt_road", "autumn_park", "tiergarten", "misty_farm_road", "golf_course_sunrise"}   # sky_common HELD_OUT + WEATHER_HELD_OUT


def registry():
    return json.loads(REGISTRY.read_text())


def pool_root(name):
    reg = registry()
    if name not in reg["pools"]:
        raise SystemExit(f"unknown pool {name!r}; registered: {', '.join(reg['pools'])}")
    return reg["pools"][name], (REGISTRY.parent / reg["pools"][name]["path"]).resolve()


def check(recipe):
    reg = registry()
    scheme = recipe["scheme"]
    if scheme not in reg["label_schemes"]:
        raise SystemExit(f"unknown label scheme {scheme!r}")
    seen = {}
    for role in ("train", "val", "test"):
        for src in recipe.get(role, []):
            pool, _ = pool_root(src["pool"])
            if pool.get("deprecated"):
                raise SystemExit(f"pool {src['pool']} is deprecated: {pool['status']}")
            if src["split"] not in pool.get("splits", []):
                raise SystemExit(f"pool {src['pool']} has no split {src['split']!r}")
            allowed = pool.get("allowed", [])
            if role != "test" and role not in allowed:
                raise SystemExit(f"pool {src['pool']} may not be used for {role} (allowed: {allowed or 'nothing'})")
            if pool["scheme"] != scheme and src["pool"] not in recipe.get("map", {}):
                raise SystemExit(f"pool {src['pool']} is labelled {pool['scheme']!r}, the recipe {scheme!r}; give an explicit class map")
            for b in src.get("batches", [None]):
                if b in pool.get("withdrawn_batches", {}):
                    raise SystemExit(f"batch {b} of pool {src['pool']} is withdrawn: {pool['withdrawn_batches'][b]}")
                if role != "test" and b in pool.get("test_only_batches", []):
                    raise SystemExit(f"batch {b} of pool {src['pool']} is not for training ({role})")
                key = (src["pool"], src["split"], b)
                if key in seen and seen[key] != role:
                    raise SystemExit(f"{key} is used for both {seen[key]} and {role}")
                seen[key] = role


def sources(src):
    """Yield (path, class, index row or None) for one recipe source."""
    pool, root = pool_root(src["pool"])
    pattern = pool["crops"]
    for batch in src.get("batches", [None]):
        base = root / pattern.split("{split}")[0].replace("{batch}", batch or "")
        index = {}
        index_file = base / "index.csv"
        if index_file.exists():
            index = {r["file"]: r for r in csv.DictReader(open(index_file)) if r.get("split", src["split"]) == src["split"]}
        split_dir = root / pattern.replace("{batch}", batch or "").replace("{split}", src["split"]).split("{class}")[0]
        if "{class}" not in pattern:                       # a single-class folder (real target crops)
            for f in sorted(split_dir.glob("*.jpg")):
                yield f, "target", index.get(f.name), batch
            continue
        for class_dir in sorted(p for p in split_dir.iterdir() if p.is_dir()):
            for f in sorted(class_dir.glob("*.jpg")):
                yield f, class_dir.name, index.get(f.name), batch


def build_classifier_view(recipe, out):
    view = out / "view"
    if view.exists():
        shutil.rmtree(view)
    record = {"recipe": recipe, "counts": {}, "sources": []}
    class_map = recipe.get("map", {})
    for role in ("train", "val", "test"):
        counts = Counter()
        for src in recipe.get(role, []):
            n = Counter()
            for path, cls, row, batch in sources(src):
                if role in ("train", "val") and row:
                    if row.get("scene") in TEST_SCENES or row.get("sky") in HELD_OUT_SKIES:
                        raise SystemExit(f"{path.name}: a test-only scene or held-out sky in {role}")
                cls = class_map.get(src["pool"], {}).get(cls, cls)
                if cls is None or cls == "drop":
                    continue
                dst = view / role / cls / f"{src['pool']}__{batch or '-'}__{path.name}"
                dst.parent.mkdir(parents=True, exist_ok=True)
                os.link(path, dst)
                counts[cls] += 1
                n[cls] += 1
            record["sources"].append({"role": role, **src, "counts": dict(n)})
        record["counts"][role] = dict(counts)
    (out / "view.json").write_text(json.dumps(record, indent=1))
    return view, record


def build_detector_yaml(recipe, out):
    reg = registry()
    lines = {"train": [], "val": [], "test": []}
    for role in lines:
        for src in recipe.get(role, []):
            pool, root = pool_root(src["pool"])
            for batch in src.get("batches", [None]):
                lines[role].append(str(root / pool["det"].replace("{batch}", batch or "").replace("{split}", src["split"])))
    names = reg["label_schemes"][recipe["scheme"]]["classes"]
    text = [f"# built by pools.py from {recipe['name']}; pools are read in place, never merged"]
    for role, paths in lines.items():
        if paths:
            text.append(f"{role}:")
            text += [f"  - {p}" for p in paths]
    text.append("names:")
    text += [f"  {i}: {n}" for i, n in enumerate(names)]
    (out / "data.yaml").write_text("\n".join(text) + "\n")
    return out / "data.yaml"


def build(recipe_path):
    recipe = json.loads(Path(recipe_path).read_text())
    check(recipe)
    out = HERE / "runs" / recipe["name"]
    out.mkdir(parents=True, exist_ok=True)
    if recipe.get("task", "classify") == "classify":
        view, record = build_classifier_view(recipe, out)
        print(json.dumps(record["counts"], indent=1))
        return view
    return build_detector_yaml(recipe, out)


def main():
    if sys.argv[1] == "list":
        for name, p in registry()["pools"].items():
            print(f"{name:20s} {p['kind']:9s} {p['scheme']:22s} allowed={p.get('allowed')}  {p['status']}")
    elif sys.argv[1] == "build":
        print(build(sys.argv[2]))


if __name__ == "__main__":
    main()
