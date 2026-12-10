"""Table of a render speed test (speed_test.sh): seconds per still by scene and part, for each variant folder.

    python -I speed_report.py base fast [more variants...]

Reads runs/speed/<variant>/frames/<scene>/meta.json (env_render.py's own timings: search = finding the camera place,
people and weather, plus the exposure previews when they are used; render = the image; id = the identification pass)
and the wall time of each Blender process from the logs. Same seeds and stills in every variant.
"""
import json
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENES = ["grassland", "grass_trees", "winter_forest", "summer_garden", "city_day", "pine_ridge", "desert_highway",
          "yard", "yard_test", "woodland"]


def load(variant):
    out = {}
    for scene in SCENES:
        p = HERE / "runs" / "speed" / variant / "frames" / scene / "meta.json"
        if not p.exists():
            continue
        m = json.loads(p.read_text())
        im = m["images"]
        log = (HERE / "runs" / "speed" / variant / "logs" / f"{scene}.txt")
        done = re.findall(r"DONE \S+ (\d+) stills .* ([\d.]+) s", log.read_text(errors="replace")) if log.exists() else []
        out[scene] = {"stills": len(im), "search": statistics.mean(x["search_seconds"] for x in im),
                      "render": statistics.mean(x["seconds"] for x in im), "id": statistics.mean(x["id_seconds"] for x in im),
                      "per_still": statistics.mean(x["search_seconds"] + x["seconds"] + x["id_seconds"] for x in im),
                      "build": m.get("build_seconds"), "process_s": float(done[-1][1]) if done else None, "speed": m.get("speed")}
    return out


def main():
    variants = sys.argv[1:] or ["base", "fast"]
    data = {v: load(v) for v in variants}
    print(f"{'scene':15s} " + " ".join(f"{v + ': search/render/id = per still':>44s}" for v in variants) + "   speed-up")
    for scene in SCENES:
        if not all(scene in data[v] for v in variants):
            continue
        cells = [f"{d['search']:6.1f} /{d['render']:6.1f} /{d['id']:6.1f} = {d['per_still']:6.1f} s" for d in (data[v][scene] for v in variants)]
        ratio = data[variants[0]][scene]["per_still"] / max(1e-6, data[variants[-1]][scene]["per_still"])
        print(f"{scene:15s} " + " ".join(f"{c:>44s}" for c in cells) + f"   {ratio:5.1f}x")
    tot = {v: sum(d["per_still"] for d in data[v].values()) for v in variants}
    print("sum over scenes (one still each):", {v: round(t, 1) for v, t in tot.items()})
    (HERE / "runs" / "speed" / "report.json").write_text(json.dumps(data, indent=1))


if __name__ == "__main__":
    main()
