"""Cases with exactly the settings the drone flies (package/pi-follow.txt), and a check that a set has them.

    python -I tools/one_button/as_released.py FROM.json TO.json [KEY=VALUE ...]   FROM's cases with the package's settings, then these on top
    python -I tools/one_button/as_released.py --check SET [SET ...]               what differs from the package, in the case file and as flown

On 2026-12-19 two sets called "the drone's settings" had been copied from an older one without the package's search settings, and 36 pairs of
flights compared the wrong things (finding 270). What the simulator sets for itself (camera, models' places) is left out of both."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OWN = {"source", "forward_enabled", "camera_pitch_deg", "shoulder_model", "flight_videos"}     # given by takeoff_case.py, or only on the Pi
MODEL = str(REPO / "sources/downloads/yolo/ncnn/yolo11n_pose_160_ncnn_model").replace("\\", "/")
MODEL = "/mnt/" + MODEL[0].lower() + MODEL[2:] if MODEL[1:2] == ":" else MODEL


def package():
    lines = (ln.split("#")[0].strip() for ln in (HERE / "package/pi-follow.txt").read_text(encoding="utf-8").splitlines())
    return {k: v for k, v in (ln.split("=", 1) for ln in lines if "=" in ln) if k not in OWN}


def same(a, b):
    try:
        return float(a) == float(b)
    except (TypeError, ValueError):
        return str(a).lower() == str(b).lower()


def differs(node):
    return {k: node.get(k, "missing") for k, v in package().items() if not same(node.get(k), v)}


def main(a):
    if a[:1] == ["--check"]:
        bad = 0
        for s in a[1:]:
            cases = json.loads((HERE / f"cases/{s}.json").read_text(encoding="utf-8"))["cases"]
            for what, get in (("case file", lambda k, c: c.get("node", {})), ("as flown", lambda k, c: flown(s, k))):
                seen = {}
                for k, c in cases.items():
                    if not c.get("pi") and (n := get(k, c)) is not None:
                        seen.setdefault(json.dumps(differs(n), sort_keys=True), []).append(k)
                for d, ks in seen.items():
                    bad += d != "{}"
                    print(f"{s} {what}: {len(ks)} cases", "as released" if d == "{}" else "DIFFER: " + d)
        return bad > 0
    src, dst, more = a[0], a[1], dict(x.split("=", 1) for x in a[2:])
    d = json.loads(Path(src).read_text(encoding="utf-8"))
    for c in d["cases"].values():
        c["node"] = {"shoulder_model": MODEL, **package(), **more}
    Path(dst).write_text(json.dumps(d, indent=1), encoding="utf-8")
    return 0


def flown(s, k):
    f = REPO / f"sim/flights/takeoff/{s}/{k}/result.json"
    return json.loads(f.read_text(encoding="utf-8")).get("node") if f.exists() else None


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) if len(sys.argv) > 1 else __doc__)
