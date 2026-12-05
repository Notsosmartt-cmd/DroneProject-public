"""Download chosen Poly Haven skies (HDRI) and ground textures (CC0) through its public API.

    python -I fetch_polyhaven.py            list the files and sizes only
    python -I fetch_polyhaven.py --download

Files go to sim/environments/polyhaven/ (not in git): hdris/<id>_4k.hdr and textures/<id>/<id>_<map>_2k.jpg, each
checked against the API's MD5, with source.json listing what was fetched, when, size and checksum.
Chosen 2026-12-03 for the window twin and later renders: overcast and midday/afternoon outdoor nature skies; lawn,
leafy, sparse grass, forest floor and mud-with-leaves grounds (the real yard has lawn and mulch beds).
"""
import argparse
import hashlib
import json
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "environments" / "polyhaven"
AGENT = {"User-Agent": "polyhaven-fetch/1.0"}
HDRIS = {"overcast": ["overcast_soil_puresky", "kloofendal_overcast_puresky", "mud_road_puresky", "lythwood_field", "tiergarten", "cannon"],
         "sun": ["meadow_2", "autumn_field", "autumn_park", "kloofendal_48d_partly_cloudy_puresky", "rural_asphalt_road"],
         # added 2026-12-04 for weather (owner's OK): misty and fog skies, sunrise and sunset, cloudy
         "weather": ["misty_dawn", "kloofendal_28d_misty_puresky", "kloofendal_misty_morning", "misty_farm_road", "misty_pines",
                     "evening_field", "golf_course_sunrise", "quarry_cloudy"]}
TEXTURES = ["leafy_grass", "grass_ground", "sparse_grass", "forrest_ground_01", "brown_mud_leaves_01"]
MAPS = ("Diffuse", "nor_gl", "Rough", "Displacement", "AO")


def api(path):
    return json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/{path}", headers=AGENT)))


def plan():
    items = []
    for kind, ids in HDRIS.items():
        for i in ids:
            f = api(f"files/{i}")["hdri"]["4k"]["hdr"]
            items.append({"group": f"hdri {kind}", "id": i, "url": f["url"], "size": f["size"], "md5": f["md5"],
                          "path": OUT / "hdris" / f"{i}_4k.hdr"})
    for i in TEXTURES:
        files = api(f"files/{i}")
        for m in MAPS:
            if m in files and "2k" in files[m] and "jpg" in files[m]["2k"]:
                f = files[m]["2k"]["jpg"]
                items.append({"group": "texture", "id": i, "map": m, "url": f["url"], "size": f["size"], "md5": f["md5"],
                              "path": OUT / "textures" / i / Path(f["url"]).name})
    return items


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--download", action="store_true")
    args = args.parse_args()
    items = plan()
    for it in items:
        print(f'{it["group"]:14s} {it["id"]:40s} {it.get("map", ""):12s} {it["size"] / 1e6:6.1f} MB')
    print(f"total {sum(it['size'] for it in items) / 1e6:.1f} MB in {len(items)} files")
    if not args.download:
        return
    record = []
    for it in items:
        it["path"].parent.mkdir(parents=True, exist_ok=True)
        if not (it["path"].exists() and hashlib.md5(it["path"].read_bytes()).hexdigest() == it["md5"]):
            data = urllib.request.urlopen(urllib.request.Request(it["url"], headers=AGENT)).read()
            if hashlib.md5(data).hexdigest() != it["md5"]:
                raise SystemExit(f"checksum mismatch: {it['url']}")
            it["path"].write_bytes(data)
        record.append({k: (str(v.relative_to(OUT)) if k == "path" else v) for k, v in it.items()})
        print("ok", it["path"].name, flush=True)
    (OUT / "source.json").write_text(json.dumps({"source": "Poly Haven (polyhaven.com), CC0", "downloaded": time.strftime("%Y-%m-%d %H:%M"),
                                                  "files": record}, indent=1))


if __name__ == "__main__":
    main()
