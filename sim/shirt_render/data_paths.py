"""Where each version of the synthetic data lives. Start a new folder for every new version."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "synthetic_data"
FIRST = ROOT / "v1_2026-12-02_first_synthetic_set"
CURRENT = ROOT / "v2_2026-12-02_shared_fabric"
SCENES, CROPS, MODEL = CURRENT / "scenes", CURRENT / "crops", CURRENT / "model"
