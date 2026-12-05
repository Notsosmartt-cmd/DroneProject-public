"""Legacy paths for versions 1 and 2 (prepare_classifier.py, ablation.py, env_report.py).

New work does not use this file: every data pool is registered in data_pools.json and training reads pools through
recipes (pools.py, train_classifier.py). Start a new version folder for every new generation of data, and a new
batch folder inside it for every render run (docs/DATA_POOLS.md)."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "synthetic_data"
FIRST = ROOT / "v1_2026-12-02_first_synthetic_set"
CURRENT = ROOT / "v2_2026-12-02_shared_fabric"
SCENES, CROPS, MODEL = CURRENT / "scenes", CURRENT / "crops", CURRENT / "model"
