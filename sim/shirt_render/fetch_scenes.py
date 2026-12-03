"""Download the chosen free BlendKit scenes through its public API, as its add-on does without an account.

    python -I fetch_scenes.py            list the files and sizes only
    python -I fetch_scenes.py --download

Each scene goes into its own folder under sim/environments/ (not in git) with a source.json beside it.
"""
import argparse
import hashlib
import json
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

ENVIRONMENTS = Path(__file__).resolve().parent.parent / "environments"
SEARCH = "https://www.blendkit.com/api/v1/search/"
AGENT = {"User-Agent": "scene-fetch/1.0"}
SCENES = {   # folder: asset base id, use
    "pine_ridge": ("ba439aad-ce28-4a2c-93df-64176a3d608e", "training"),
    "grassland": ("2a0eb0e7-83fe-4763-9076-5b62e98e3f30", "training"),
    "city_day": ("a1600774-b49a-4590-82f8-f663047f5c8d", "training"),
    "summer_garden": ("34e66d95-a05d-4adc-a0c5-f16c82b39021", "testing"),
    "winter_forest": ("2e89ee62-f99b-40e4-ac79-eb050c072d25", "testing"),
    "desert_highway": ("c3a7000f-7bd0-4c03-ab16-8204bacede46", "testing"),
}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60)


def look_up(base_id):
    query = urllib.parse.urlencode({"query": f"asset_base_id:{base_id} asset_type:scene", "dict_parameters": 1})
    results = json.load(get(f"{SEARCH}?{query}"))["results"]
    assert len(results) == 1 and results[0]["assetBaseId"] == base_id, f"unexpected search result for {base_id}"
    return results[0]


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--download", action="store_true")
    args = args.parse_args()
    session = str(uuid.uuid4())
    for folder, (base_id, use) in SCENES.items():
        asset = look_up(base_id)
        files = {f["fileType"]: f for f in asset["files"]}
        kind = "resolution_2K" if "resolution_2K" in files else "blend"
        info = {k: asset.get(k) for k in ("name", "assetBaseId", "id", "license", "isFree", "canDownload", "sourceAppVersion")}
        info.update(use=use, file_type=kind, available={k: f.get("fileSize") for k, f in files.items()},
                    author=(asset.get("author") or {}).get("fullName"))
        print(folder, json.dumps(info), flush=True)
        if not args.download:
            continue
        assert asset.get("isFree") and asset.get("canDownload"), f"{folder} is not a free download"
        target = ENVIRONMENTS / folder / "scene.blend"
        if target.exists():
            print("  already there", flush=True)
            continue
        link = json.load(get(f"{files[kind]['downloadUrl']}?scene_uuid={session}"))["filePath"]
        assert link.startswith("https://"), "download link is not https"
        target.parent.mkdir(parents=True, exist_ok=True)
        part, digest, size, start = target.with_suffix(".part"), hashlib.sha256(), 0, time.time()
        with get(link) as response, open(part, "wb") as out:
            while block := response.read(1 << 20):
                out.write(block)
                digest.update(block)
                size += len(block)
        with open(part, "rb") as check:
            head = check.read(7)
        # a .blend starts with "BLENDER", or with a Zstandard or gzip header when compressed
        assert head == b"BLENDER" or head[:4] == b"\x28\xb5\x2f\xfd" or head[:2] == b"\x1f\x8b", f"not a .blend file: {head!r}"
        part.rename(target)
        info.update(downloaded=time.strftime("%Y-%m-%d %H:%M"), bytes=size, sha256=digest.hexdigest())
        (target.parent / "source.json").write_text(json.dumps(info, indent=1))
        print(f"  saved {size / 1e6:.1f} MB in {time.time() - start:.0f} s", flush=True)


main()
