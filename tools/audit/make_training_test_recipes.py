"""Recipes for training tests T5 and T6 (wiki plan page training-tests), with the training settings that won step 1.
    python -I tools/audit/make_training_test_recipes.py '{"epochs": 12, "patience": 100}'     ('{}' for today's recipe)
Writes sim/shirt_render/recipes/cls_t_valout.json (T5), cls_t_core*.json (T6), cls_t_bright, _dark, _both (T7) and cls_t_cam (T8). Pools are only read: rules and file lists in the
recipe decide what a training sees, nothing is copied or changed."""
import csv, json, sys, zlib
from pathlib import Path
import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[2]
R = REPO / "sim/shirt_render/recipes"
ov = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
B = json.loads((R / "cls_p_base.json").read_text(encoding="utf-8"))
C = json.loads((R / "cls_p_core.json").read_text(encoding="utf-8"))
LOOK = ["blue_long_exact", "blue_long", "navy_long", "print_long", "blue_short"]
P36 = REPO / "sim/shirt_render/synthetic_data/v3.6.2_2026-12-16_one_job_a_still/batches/first/crops"
rows = [r for r in csv.DictReader(open(P36 / "index.csv", encoding="utf-8")) if r["split"] == "train" and r["file"]]
core = [r for r in rows if r["job"] == "core"]
out = {}


def recipe(name, about, base, **extra):
    d = {"name": name, "about": f"Training tests (wiki plan page training-tests): {about}. Training settings: {json.dumps(ov) if ov else 'as today'}.",
         **{k: v for k, v in base.items() if k not in ("name", "about", "train_overrides")}, **extra}
    if ov:
        d["train_overrides"] = ov
    out[name] = d


# T5: stopped, picked and cut off on versions left out of training (version 3.2's own validation and version 3.6's taken out)
recipe("cls_t_valout", "T5, version 3.2's stills as cls_p_base, stopped, picked and cut off on the validation crops of versions 3.5 and 3.3",
       B, val=[{"pool": "v3.5", "split": "val", "batches": ["val1"]}, {"pool": "v3.3", "split": "val", "batches": ["pilot1"]}])
# T6: what in version 3.6's plain stills lowers the real score; each against cls_p_core with the same settings (cls_t_core)
recipe("cls_t_core", "T6, the reference: version 3.2's stills and version 3.6's plain stills, as cls_p_core", C)
recipe("cls_t_core_lb", "T6a, as cls_t_core with the look-alikes seen from behind in version 3.6's plain stills 'can't tell', as most are in version 3.2",
       C, relabel=C["relabel"] + [{"pool": "v3.6.2", "from": "not_target", "to": "cant_tell", "where": {"job": ["core"], "role": LOOK, "abs_heading_min": 120},
                                   "why": "look-alikes from behind cannot be told apart (T6a)", "roles": ["train"]}])
keep_back = [r for r in C["relabel"]]
for r in keep_back:
    r = r
back = [dict(r, where={"job": [j for j in r["where"]["job"] if j != "back"]}, why=r["why"] + ", back kept") for r in C["relabel"]]
recipe("cls_t_core_back", "T6b, as cls_t_core with version 3.6's back stills kept as well, the wearer's backs labelled as now", C, relabel=back)
# T6c: blue-topped strangers in the plain stills thinned until plain-coloured strangers are half of all strangers, as in version 3.2
nt = [r for r in core if r["label"] == "not_target"]
look = sorted((r for r in nt if r["role"] in LOOK), key=lambda r: zlib.crc32(r["file"].encode()))
colour = sum(r["role"] == "color" for r in nt)
drop = look[: max(0, len(look) - colour)]
recipe("cls_t_core_blue", f"T6c, as cls_t_core with {len(drop)} of the {len(look)} look-alike 'not target' crops of the plain stills left out, so that plain-coloured strangers are half of the strangers as in version 3.2",
       C, relabel=C["relabel"] + [{"pool": "v3.6.2", "from": "not_target", "to": "drop", "where": {"file": [r["file"] for r in drop]},
                                   "why": "blue-topped strangers thinned to version 3.2's share (T6c)", "roles": ["train"]}])


# T6d, T6e: the plain stills' wearer crops split in half by how bright the blue cloth is; each half alone, strangers kept
def cloth(f):
    im = cv2.imread(str(P36 / "train" / "target" / f)); h, w = im.shape[:2]; s = 192 / max(h, w)
    hsv = cv2.cvtColor(cv2.resize(im, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV)
    m = (hsv[..., 0] >= 95) & (hsv[..., 0] <= 130) & (hsv[..., 1] > 70) & (hsv[..., 2] > 35)
    return float(np.median(hsv[..., 2][m])) / 2.55 if m.sum() >= 150 else float(hsv[..., 2].mean()) / 2.55


tg = [r for r in core if r["label"] == "target"]
v = np.array([cloth(r["file"]) for r in tg]); med = float(np.median(v))
dark = [r["file"] for r, x in zip(tg, v) if x <= med]; bright = [r["file"] for r, x in zip(tg, v) if x > med]
for name, gone, kept, word in (("cls_t_core_dark", bright, dark, "darker"), ("cls_t_core_bright", dark, bright, "brighter")):
    recipe(name, f"T6d/e, as cls_t_core with only the {word} half of the plain stills' wearer crops ({len(kept)}; cloth brightness split at {med:.1f}%)",
           C, relabel=C["relabel"] + [{"pool": "v3.6.2", "from": "target", "to": "drop", "where": {"file": gone}, "why": f"only the {word} half of the cloth (T6d/e)", "roles": ["train"]}])
# T7: the training pictures brighter and darker, as the real crops are (finding 227); T8: the drone camera's look. On version 3.2's stills.
# Ranges set 2026-12-17 on 300 crops each: cloth gain 1.2-1.9 with shade 1.0-1.2 moves the rendered cloth from 27.5% (23-36) to 41.2%
# (30-53) bright, the real is 43.5% (30-51), and its spread from 16.9% to 28.6%, the real 29.0%; darkening a third of the crops by
# 0.6-0.9 puts their 10th and 33rd percentile of brightness at 32.0 and 36.2%, the real 32.8 and 38.0%.
CLOTH = {"step": "cloth", "share": 1.0, "gain": [1.2, 1.9], "shade": [1.0, 1.2]}
DARK = {"step": "dark", "share": 0.3, "gain": [0.6, 0.9]}
recipe("cls_t_bright", "T7, version 3.2's stills as cls_p_base, the blue cloth brightened to the real range in training (view_steps.py)", B, view_steps=[CLOTH])
recipe("cls_t_dark", "T7, version 3.2's stills as cls_p_base, a third of the training crops darkened to the real darkest third", B, view_steps=[DARK])
recipe("cls_t_both", "T7, version 3.2's stills as cls_p_base, both of the above", B, view_steps=[CLOTH, DARK])
recipe("cls_t_cam", "T8, version 3.2's stills as cls_p_base, half the training crops through the drone camera's look (tools/camera_look.py, gain 1-8)",
       B, view_steps=[{"step": "camera", "share": 0.5, "gain": [1, 8]}])
for n, d in out.items():
    (R / f"{n}.json").write_text(json.dumps(d, indent=1), encoding="utf-8")
print(f"{len(out)} recipes; look-alike strangers in the plain stills {len(look)}, plain-coloured {colour}, left out in T6c {len(drop)}; cloth split at {med:.1f}% ({len(dark)} / {len(bright)})")
