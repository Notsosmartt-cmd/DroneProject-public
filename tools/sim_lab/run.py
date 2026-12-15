"""Launch one local Gazebo/PX4 attempt from WSL and preserve its evidence."""
import argparse
import gzip
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenario import ROOT, PROFILE, load, sha256


def run_checked(*command):
    return subprocess.check_output(command, cwd=ROOT, text=True, stderr=subprocess.STDOUT).strip()


def terminate_group(process, first_signal=signal.SIGTERM):
    # The leader can finish before its children. Signal the group even then.
    try:
        os.killpg(process.pid, first_signal)
    except ProcessLookupError:
        process.wait()
        return
    limit = time.monotonic() + 4
    while time.monotonic() < limit:
        process.poll()
        try:
            os.killpg(process.pid, 0)
        except ProcessLookupError:
            break
        time.sleep(0.1)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def runtime_assets(px4):
    config = ROOT / "node/config/sim.conf"
    model_keys = {"detector_model", "classifier_model", "classifier_torso_model"}
    models = {}
    for line in config.read_text(encoding="utf-8").splitlines():
        key, _, value = line.split("#", 1)[0].partition("=")
        if key.strip() in model_keys:
            path = Path(value.strip())
            if not path.is_absolute():
                path = ROOT / path
            if not path.exists():
                raise FileNotFoundError(path)
            files = sorted(p for p in path.rglob("*") if p.is_file()) if path.is_dir() else [path]
            if not files:
                raise ValueError(f"empty vision model: {path}")
            models[key.strip()] = {p.name if p == path else p.relative_to(path).as_posix(): sha256(p) for p in files}
    if set(models) != model_keys:
        raise ValueError("expected detector and shirt model paths in sim.conf")
    build = px4 / "build/px4_sitl_default"
    return {"vision_models": models,
            "px4_startup": {p.relative_to(build).as_posix(): sha256(p) for p in sorted((build / "etc").rglob("*"))
                            if p.is_file()},
            "px4_gz_env": sha256(build / "rootfs/gz_env.sh")}


def follow(attempt, scene, build, partition, gpu):
    output = attempt / "attempt.json"
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("PX4_PARAM_", "GZ_", "SIM_", "PX4_GZ_"))}
    env.update(GZ_PARTITION=partition, GZ_SCENARIO_SEED=str(scene["seed"]),
               PX4_ISOLATED_WORKDIR=str(attempt / "px4"), DRONE_CAM=scene["camera"],
               SIM_CAMERA=scene["camera"], ASBUILT_TILT="", RUNG=scene["rung"], FIGURE="mpfb",
               LIMITS="config", BUILD=str(build), WORLD=scene["world"], LOG_DIR=str(attempt))
    processes = []
    record = {"status": "starting", "started": utc_now(), "events": []}

    def save():
        temporary = output.with_suffix(".tmp")
        temporary.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        temporary.replace(output)

    def start(log, *command):
        with (attempt / log).open("wb") as stream:
            process = subprocess.Popen(command, cwd=ROOT, env=env, start_new_session=True,
                                       stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT)
        processes.append(process)
        record["events"].append({"started": log, "at": utc_now(), "pid": process.pid})
        save()
        return process

    truth = attempt / "flight.json"
    save()
    try:
        # Gazebo transport is partitioned. The legacy PX4/node UDP ports are exclusive.
        sockets = run_checked("ss", "-H", "-lun", "( sport = :14540 or sport = :15550 or sport = :15551 )")
        if subprocess.run(["pgrep", "-x", "px4"], stdout=subprocess.DEVNULL).returncode != 1 or sockets:
            raise RuntimeError("PX4 or a reserved UDP port is already in use")
        with (attempt / "profile_check.txt").open("w") as check_log:
            subprocess.run([sys.executable, "-I", "tools/flight_profile.py", "--check"], cwd=ROOT,
                           stdout=check_log, stderr=subprocess.STDOUT, check=True)
        simulator = start("sim.log", "bash", "sim/gazebo/run_sim.sh", "--world", scene["world"],
                          "--camera", scene["camera"], "--model", scene["vehicle"],
                          "--headless", "--no-qgc", "--gpu", gpu)
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            log = (attempt / "sim.log").read_text(encoding="utf-8", errors="replace")
            if "Startup script returned successfully" in log and "home set" in log:
                break
            if simulator.poll() is not None:
                raise RuntimeError(f"simulator exited before readiness ({simulator.returncode})")
            time.sleep(0.5)
        else:
            raise TimeoutError("PX4 readiness timed out")
        record["events"].append({"event": "px4_ready", "at": utc_now()})
        save()
        start("bridge.log", sys.executable, "-I", "tools/truth_bridge.py", "--world", scene["world"], "--quiet")
        recorder = start("flight_log.txt", sys.executable, "-I", "tools/flight_log.py", scene["world"],
                         str(truth), "--fps", "30", "--drone", "x500_mono_cam_0")
        node = start("follow_test.log", "bash", "node/tests/follow_test.sh", "1", str(scene["tracking_seconds"]))
        record["follow_exit"] = node.wait(timeout=scene["tracking_seconds"] + 245)
        record["events"].append({"event": "follow_test_finished", "at": utc_now()})
        terminate_group(recorder)
        processes.remove(recorder)
        run = list(attempt.glob("run_*_vision.csv"))
        if len(run) != 1:
            raise RuntimeError(f"expected one vision log, found {len(run)}")
        if not run[0].with_name(run[0].name.replace("_vision.csv", ".csv")).is_file():
            raise RuntimeError("follow attempt produced no control CSV")
        if truth.is_file():
            with truth.open("rb") as source, gzip.open(attempt / "flight.json.gz", "wb") as dest:
                shutil.copyfileobj(source, dest)
            truth.unlink()
        else:
            raise RuntimeError("truth recorder produced no flight.json")
        record["status"] = "captured"
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        record.update(status="failed", error=str(error))
    finally:
        for process in reversed(processes):
            terminate_group(process)
        record["ended"] = utc_now()
        save()
    return record["status"] == "captured"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--build", type=Path)
    parser.add_argument("--gpu", choices=["AMD", "NVIDIA"], default="AMD")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        scene, assets = load(args.scenario)
        if not args.dry_run and (os.name != "posix" or args.build is None):
            raise ValueError("live runs require a Linux/WSL process and --build")
        build = args.build.expanduser().resolve() if args.build else None
        runtime = {}
        if not args.dry_run:
            px4 = Path(os.environ.get("PX4_DIR", str(Path.home() / "PX4-Autopilot")))
            runtime = {"gazebo": run_checked("gz", "sim", "--versions"),
                       "kernel": run_checked("uname", "-sr"),
                       "distribution": Path("/etc/os-release").read_text(encoding="utf-8"),
                       "mem_available_kib_before_start": next(
                           int(line.split()[1]) for line in Path("/proc/meminfo").read_text().splitlines()
                           if line.startswith("MemAvailable:")),
                       "px4_binary": sha256(px4 / "build/px4_sitl_default/bin/px4"),
                       "node_binary": sha256(build / "shirt_node"), "gpu": args.gpu,
                       **runtime_assets(px4)}
        partition = f"drone_{scene['case']}_{uuid.uuid4().hex[:12]}"
        memory = runtime.pop("mem_available_kib_before_start", None)
        profile = json.loads(PROFILE.read_text(encoding="utf-8"))
        camera = profile["camera_as_built" if scene["camera"] == "asbuilt" else "camera"]
        manifest = {"scenario": scene, "assets": assets, "runtime": runtime,
                    "camera": camera, "target_height_m": profile["target"]["sim_figure_height_m"],
                    "conditions": {"mem_available_kib_before_start": memory},
                    "commit": run_checked("git", "rev-parse", "HEAD"), "partition": partition,
                    "dry_run": args.dry_run}
        args.output.mkdir()
        attempt = args.output.resolve()
        (attempt / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        if args.dry_run:
            print(attempt / "manifest.json")
            return 0
        signal.signal(signal.SIGTERM, interrupt)
        signal.signal(signal.SIGINT, interrupt)
        return 0 if follow(attempt, scene, build, partition, args.gpu) else 1
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


def interrupt(*_):
    raise InterruptedError("runner interrupted")


if __name__ == "__main__":
    sys.exit(main())
