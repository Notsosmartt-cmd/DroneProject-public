"""Average the weights of a recipe's training runs into one model ("model soup").   python -I tools/audit/soup.py NAME [NAME ...]

NAME is a scoreboard entry (runs/audit/scoreboard/NAME) with five runs. Written beside it: NAME_soup4, five models, each the mean
of four of the runs (so that it can be compared five against five), and NAME_soup5/seed1, the mean of all five. All runs start from
the same pretrained weights, which is what makes the averaging sensible. Costs no training and nothing on the Pi: one model's size."""
import json
import shutil
import sys
from pathlib import Path

import torch

OUT = Path(__file__).resolve().parents[2] / "sim/shirt_render/runs/audit/scoreboard"


def mean(paths, to):
    cks = [torch.load(p, map_location="cpu", weights_only=False) for p in paths]
    ms = [(c.get("ema") or c["model"]).float() for c in cks]
    sd = [m.state_dict() for m in ms]
    with torch.no_grad():
        avg = {k: (torch.stack([s[k] for s in sd]).mean(0) if sd[0][k].is_floating_point() else sd[0][k]) for k in sd[0]}
    ms[0].load_state_dict(avg)
    cks[0]["model"], cks[0]["ema"] = ms[0].half(), None
    to.parent.mkdir(parents=True, exist_ok=True)
    torch.save(cks[0], to)


for name in sys.argv[1:]:
    rec = json.loads((OUT / name / "entry.json").read_text())
    runs = [OUT / name / f"seed{s}" / "weights" / "best.pt" for s in rec["seeds"]]
    stem, size = name.rsplit("_", 1)
    for tag, sets in (("soup4", [[p for j, p in enumerate(runs) if j != i] for i in range(len(runs))]), ("soup5", [runs])):
        d = OUT / f"{stem}_{tag}_{size}"
        shutil.rmtree(d, ignore_errors=True)
        for i, ps in enumerate(sets, 1):
            mean(ps, d / f"seed{i}" / "weights" / "best.pt")
        (d / "entry.json").write_text(json.dumps({**rec, "seeds": list(range(1, len(sets) + 1)), "soup of": name}, indent=1))
        print(d.name, len(sets), "models")
