"""Capture the matched fixed-camera visibility fixtures through the Gazebo lane."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from baselines import wsl_path


def capture(fixtures, output, distribution, fps, dry_run):
    manifest_path = fixtures / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    profile = json.loads((ROOT / "sim/flight_profile.json").read_text(encoding="utf-8"))
    if manifest["camera"] != profile["camera_as_built"]:
        raise ValueError("fixture camera differs from the current as-built profile")
    pose = " ".join(map(str, manifest["figure_view_pose"]))
    commands, geometry_hashes = {}, {}
    for name, case in manifest["cases"].items():
        world = fixtures / case["world"]
        if hashlib.sha256(world.read_bytes()).hexdigest() != case["sha256"]:
            raise ValueError(f"fixture changed: {world}")
        geometry_hashes[name] = hashlib.sha256((fixtures / f"{name}_truth.csv").read_bytes()).hexdigest()
        commands[name] = [
            sys.executable, "-I", str(ROOT / "tools/heavy_guard.py"), "run", "--lane", "gazebo",
            "visibility_" + name, "--", "wsl.exe", "-d", distribution, "--cd", wsl_path(ROOT),
            "--", "env", "DRONE_CAM=asbuilt", "python3", "-I", "tools/figure_view.py", wsl_path(world),
            "--pose", pose, "--seconds", str(manifest["seconds"]), "--fps", str(fps),
            "--out", wsl_path(output / name),
        ]
    output.mkdir()
    provenance = dict(fixtures=str(fixtures), fixture_manifest_sha256=hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
                      renderer_sha256=hashlib.sha256((ROOT / "tools/figure_view.py").read_bytes()).hexdigest(),
                      fps=fps, dry_run=dry_run, commands=commands, geometry_sha256=geometry_hashes, cases={})
    report = output / "capture.json"

    def save():
        partial = report.with_suffix(".tmp")
        partial.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
        partial.replace(report)

    save()
    if dry_run:
        return 0
    for name, command in commands.items():
        print(f"Capturing {name}", flush=True)
        with (output / f"{name}.log").open("xb") as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        frames = sorted((output / name).glob("f*.ppm"))
        provenance["cases"][name] = dict(exit=result.returncode, frames=len(frames),
                                         first=frames[0].name if frames else None,
                                         last=frames[-1].name if frames else None)
        save()
        covers_window = (frames and int(frames[0].stem[1:]) <= 1000
                         and int(frames[-1].stem[1:]) >= (manifest["seconds"] - 1) * 1000)
        if result.returncode or not covers_window or len(frames) < fps * manifest["seconds"] * 0.8:
            print(f"Capture did not cover {name}. See {output / (name + '.log')}.", file=sys.stderr)
            return 1
    print(report)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixtures", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--distribution", default="Ubuntu-24.04")
    parser.add_argument("--fps", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if sys.platform != "win32" or not 1 <= args.fps <= 10:
        parser.error("use Windows host Python and a capture rate from 1 to 10 FPS")
    try:
        return capture(args.fixtures.resolve(), args.output.resolve(), args.distribution, args.fps, args.dry_run)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
