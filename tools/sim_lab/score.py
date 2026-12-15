"""Score one captured attempt with the host Python and its analysis dependencies."""
import argparse
import gzip
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenario import PROFILE, ROOT, sha256


def output(script, *args):
    return subprocess.check_output([sys.executable, "-I", str(ROOT / script), *map(str, args)],
                                   cwd=ROOT, text=True, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("attempt", type=Path)
    args = parser.parse_args()
    directory = args.attempt.resolve()
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    attempt = json.loads((directory / "attempt.json").read_text(encoding="utf-8"))
    if not any(event.get("event") == "follow_test_finished" for event in attempt["events"]):
        parser.error("capture has no finished follow attempt")
    result_path, score_path = directory / "result.json", directory / "score.json"
    if score_path.exists():
        parser.error("score already exists")
    for name, digest in manifest["assets"].items():
        if name == "sim/flight_profile.json" or name.startswith("tools/audit/"):
            if sha256(ROOT / name) != digest:
                parser.error(f"captured scoring input changed: {name}")
    scene = manifest["scenario"]
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    standoff = profile["follow"]["rungs"][scene["rung"]]["standoff_m"]
    compressed, plain = directory / "flight.json.gz", directory / "flight.json"
    with tempfile.TemporaryDirectory() as temp:
        truth = Path(temp) / "flight.json"
        if compressed.is_file():
            with gzip.open(compressed, "rb") as src, truth.open("wb") as dst:
                shutil.copyfileobj(src, dst)
        else:
            truth = plain
        result = json.loads(output("tools/audit/follow_place_score.py", directory, standoff, truth))
    # The report also accepts older failed attempts whose recorder left plain JSON.
    if plain.is_file() and not compressed.exists():
        with plain.open("rb") as src, gzip.open(compressed, "wb") as dst:
            shutil.copyfileobj(src, dst)
    result_text = json.dumps(result, indent=2) + "\n"
    if not result_path.exists():
        with result_path.open("x", encoding="utf-8") as stream:
            stream.write(result_text)
    elif json.loads(result_path.read_text(encoding="utf-8")) != result:
        parser.error("existing legacy result differs")
    score = json.loads(output("tools/audit/sim_run_report.py", directory, "--actor", scene["actor"]))
    with score_path.open("x", encoding="utf-8") as stream:
        json.dump(score, stream, indent=2)
        stream.write("\n")
    print(score_path)


if __name__ == "__main__":
    main()
