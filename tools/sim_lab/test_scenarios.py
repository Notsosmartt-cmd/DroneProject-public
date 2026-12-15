"""Exercise versioned scenario validation and comparison through the public CLIs."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE / "scenarios/crossing_smoke.json"


def cli(script, *args):
    return subprocess.run([sys.executable, "-I", str(HERE / script), *map(str, args)],
                          capture_output=True, text=True)


class Scenarios(unittest.TestCase):
    def test_reused_output_and_changed_seed(self):
        with tempfile.TemporaryDirectory() as scratch:
            left, right, variant = [Path(scratch) / name for name in ("left", "right", "variant")]
            for directory in (left, right):
                checked = cli("run.py", CASE, directory, "--dry-run")
                self.assertEqual(checked.returncode, 0, checked.stderr)
            before = (left / "manifest.json").read_bytes()
            duplicate = cli("run.py", CASE, left, "--dry-run")
            self.assertEqual(duplicate.returncode, 2)
            self.assertEqual(before, (left / "manifest.json").read_bytes())
            comparison = cli("compare.py", left, right)
            self.assertEqual(comparison.returncode, 0, comparison.stderr)
            self.assertEqual(json.loads(comparison.stdout)["changes"], [])
            changed = json.loads(before)
            changed["scenario"]["seed"] += 1
            variant.mkdir()
            (variant / "manifest.json").write_text(json.dumps(changed), encoding="utf-8")
            rejected = cli("compare.py", left, variant)
            self.assertEqual(rejected.returncode, 1)
            self.assertEqual(json.loads(rejected.stdout)["unexpected"], ["scenario.seed"])
            accepted = cli("compare.py", left, variant, "--allow-change", "scenario.seed")
            self.assertEqual(accepted.returncode, 0)

    def test_invalid_scenario_fails_before_output_reservation(self):
        with tempfile.TemporaryDirectory() as scratch:
            changed = json.loads(CASE.read_text())
            out = Path(scratch) / "attempt"
            case = Path(scratch) / "invalid.json"
            for name, value, message in (
                ("units", "feet", "expected SI units"),
                ("actor", "missing_actor", "actor not in the world"),
                ("rung", "r999", "unknown flight profile rung"),
            ):
                with self.subTest(name=name):
                    case.write_text(json.dumps(dict(changed, **{name: value})), encoding="utf-8")
                    result = cli("run.py", case, out, "--dry-run")
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(message, result.stderr)
                    self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
