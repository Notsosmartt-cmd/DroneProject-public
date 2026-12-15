"""Check saved classifier recipe source counts and cross-split image similarity."""
import argparse
from collections import Counter, defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sim" / "shirt_render"))
from data_audit import dhash
from pools import HELD_OUT_SKIES, TEST_SCENES, check, sources

ROLES = ("train", "val", "test")


def audit(view):
    archive = json.loads(view.read_text(encoding="utf-8"))
    recipe = archive["recipe"]
    if recipe.get("map") or recipe.get("relabel") or any(
        source.get("share") is not None for role in ROLES for source in recipe.get(role, [])
    ):
        raise ValueError("this audit expects a frozen, unfiltered base recipe")
    check(recipe)
    inputs, summaries = {}, {}
    held_out = []
    still_roles = defaultdict(set)
    for role in ROLES:
        images, scenes, labels = [], set(), Counter()
        for source in recipe.get(role, []):
            for path, label, row, batch in sources(source):
                if row is None:
                    raise ValueError("this audit requires crop-index metadata")
                scenes.add(row["scene"])
                key = source["pool"], batch, row["scene"], row["still"]
                still_roles[key].add(role)
                if role in ("train", "val") and (row["scene"] in TEST_SCENES or row["sky"] in HELD_OUT_SKIES):
                    held_out.append(str(path))
                labels[label] += 1
                data = path.read_bytes()
                images.append((str(path), hashlib.sha256(data).digest(), int.from_bytes(dhash(path).tobytes())))
        inputs[role] = images
        summaries[role] = dict(crops=len(images), scene_count=len(scenes), class_counts=dict(labels),
                               recorded_counts_match=dict(labels) == archive["counts"].get(role, {}))

    pairs = {}
    for left, right in itertools.combinations(ROLES, 2):
        exact = defaultdict(list)
        for path, sha, _ in inputs[left]:
            exact[sha].append(path)
        exact_hits, near_hits = [], []
        for path, sha, bits in inputs[right]:
            if sha in exact:
                exact_hits.append([path, exact[sha]])
            candidates = [(left_path, distance) for left_path, _, other_bits in inputs[left]
                          if (distance := (bits ^ other_bits).bit_count()) <= 10]
            if candidates:
                near_hits.append([path, candidates])
        pairs[f"{left}:{right}"] = dict(right_images_with_exact_match=len(exact_hits),
                                        right_images_with_dhash_match=len(near_hits),
                                        exact_candidates=exact_hits, dhash_candidates=near_hits)
    return dict(recipe=recipe["name"], roles=summaries, held_out_in_train_or_val=held_out,
                stills_in_multiple_roles=[key for key, roles in still_roles.items() if len(roles) > 1],
                pairs=pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("views", type=Path, nargs="+")
    args = parser.parse_args()
    result = [audit(view) for view in args.views]
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    for entry in result:
        print(entry["recipe"], {key: data["crops"] for key, data in entry["roles"].items()},
              {key: (data["right_images_with_exact_match"], data["right_images_with_dhash_match"])
               for key, data in entry["pairs"].items()}, flush=True)
    return int(any(entry["held_out_in_train_or_val"] or entry["stills_in_multiple_roles"] or
                   not all(item["recorded_counts_match"] for item in entry["roles"].values()) or
                   any(item["right_images_with_exact_match"] for item in entry["pairs"].values())
                   for entry in result))


if __name__ == "__main__":
    raise SystemExit(main())
