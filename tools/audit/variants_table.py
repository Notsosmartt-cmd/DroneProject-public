"""Every trained shirt model with saved answers, on one measure (finding 225).   python -I tools/audit/variants_table.py
Wearer's crops found when 2% of other people's are let through, on the fixed rendered tests and on the real crops (both real sets;
the others are those of 2026-12-12); the cut-off each run takes from its rendered validation crops and what that lets through of the
real others. Single runs averaged; no training, answers read from runs/audit/scoreboard/NAME/answers_seedN.npz."""
import glob, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv

S = cv.REPO / "sim/shirt_render/runs/audit/scoreboard"
K = {k: cv.crops(v)[1] for k, v in cv.all_sets().items()}
fixed, real = list(cv.RULES["fixed_tests"]), list(cv.RULES["real_tests"])


def found(z, sets, rate=0.02):
    p, k = np.concatenate([z[s] for s in sets]), np.concatenate([K[s] for s in sets])
    o = np.sort(p[k == 0])[::-1]
    return float((p[k == 1] > o[int(rate * len(o))]).mean())


rows = []
for d in sorted(glob.glob(str(S / "*"))):
    Z = []
    for f in sorted(glob.glob(d + "/answers_seed*.npz")):
        z = np.load(f)
        if all(s in z and len(z[s]) == len(K[s]) for s in fixed + real):
            Z.append(z)
    if not Z:
        continue
    e = json.load(open(d + "/entry.json")) if os.path.exists(d + "/entry.json") else {}
    cut = [np.sort(z["val other"])[::-1][int(0.02 * len(z["val other"]))] for z in Z] if "val other" in Z[0] else [np.nan]
    ro = np.concatenate([K[s] for s in real]) == 0
    let = [float((np.concatenate([z[s] for s in real])[ro] > c).mean()) for z, c in zip(Z, cut)] if "val other" in Z[0] else [np.nan]
    f_, r_ = [found(z, fixed) for z in Z], [found(z, real) for z in Z]
    mod = [found(z, ["module test"]) for z in Z if "module test" in z and len(z["module test"]) == len(K.get("module test", []))]
    rows.append((os.path.basename(d), len(Z), 100 * np.mean(f_), 100 * np.mean(r_), 100 * np.std(r_), 100 * np.min(r_), 100 * np.max(r_), 100 * np.mean(mod) if mod else np.nan, np.median(cut), 100 * np.mean(let), e.get("train_targets", e.get("targets", ""))))
print("%-34s runs  fixed  real (sd; least-most)   module  cut-off  real others above it" % "model")
for r in rows:
    print("%-34s %3d  %5.1f  %5.1f (%4.1f; %2.0f-%2.0f)   %6.1f   %5.2f   %5.1f%%   %s" % r)
