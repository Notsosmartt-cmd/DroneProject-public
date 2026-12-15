"""Run normal and crossing Gazebo baselines with the same ordered seeds."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def wsl_path(path):
    path = path.resolve()
    return f"/mnt/{path.drive[0].lower()}{path.as_posix()[2:]}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--build", required=True, help="absolute WSL path to the node build directory")
    parser.add_argument("--distribution", default="Ubuntu-24.04")
    parser.add_argument("--seeds", nargs="+", type=int, default=[11, 12, 13, 14, 15])
    parser.add_argument("--camera", choices=["profile", "asbuilt"], default="profile")
    args = parser.parse_args()
    if sys.platform != "win32" or not args.build.startswith("/"):
        parser.error("run from the Windows host with an absolute WSL --build path")
    if len(set(args.seeds)) != len(args.seeds) or any(not 0 <= seed < 2**31 for seed in args.seeds):
        parser.error("seeds must be distinct nonnegative 31-bit integers")
    out = args.output.resolve()
    out.mkdir()
    scenario = json.loads((HERE / "scenarios/crossing_smoke.json").read_text(encoding="utf-8"))
    ledger = out / "series.jsonl"
    cases = []
    for seed in args.seeds:
        for case, world in (("normal", "shirt_follow_mpfb_textured"), ("crossing", "shirt_course_cross")):
            name = f"{case}_{seed}"
            case_path = out / (name + ".json")
            case_path.write_text(json.dumps(dict(scenario, case=case, seed=seed, world=world,
                                                camera=args.camera, tracking_seconds=60), indent=2) + "\n",
                                 encoding="utf-8")
            cases.append((seed, case, name, case_path))
    for seed, case, name, case_path in cases:
        attempt = out / name
        command = [sys.executable, "-I", str(ROOT / "tools/heavy_guard.py"), "run", "--lane", "gazebo", name,
                   "--", "wsl.exe", "-d", args.distribution, "--cd", wsl_path(ROOT), "--", "python3", "-I",
                   "tools/sim_lab/run.py", wsl_path(case_path), wsl_path(attempt), "--build", args.build]
        print(f"Starting {name}", flush=True)
        capture = subprocess.run(command, cwd=ROOT)
        scoring = None
        if capture.returncode == 0:
            scoring = subprocess.run([sys.executable, "-I", str(HERE / "score.py"), str(attempt)], cwd=ROOT)
        entry = {"case": case, "seed": seed, "directory": name, "capture_exit": capture.returncode,
                 "score_exit": scoring.returncode if scoring is not None else None}
        with ledger.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry) + "\n")
        if capture.returncode != 0 or scoring is None or scoring.returncode != 0:
            # Resolve structural failures before spending more simulator time. A safely captured
            # flight can still score as a failed follow, which does not stop the series.
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
