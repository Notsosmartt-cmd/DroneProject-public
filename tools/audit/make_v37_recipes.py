"""Version 3.7's training recipes (MANIFEST.md of the pool; wiki plan page data-version-3-7).   python -I tools/audit/make_v37_recipes.py
All add to cls_p_all, the base (versions 3.2 and 3.6.2), with its validation set. A share is a fixed share of the batch's stills, so a control
holds as many plain stills as the job it is for: plain 700, follow 420, close 350, beside 280 stills."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[2] / "sim/shirt_render/recipes"
BASE = json.loads((R / "cls_p_all.json").read_text(encoding="utf-8"))
JOBS = ("plain", "follow", "close", "beside")


def drop(pool, jobs, why):
    return [{"pool": pool, "from": c, "to": "drop", "where": {"job": list(jobs)}, "why": why, "roles": ["train"]} for c in ("target", "not_target", "cant_tell")]


# the owner, 2026-12-18 ("Use eight helpers"): the pictures were prepared slower than the card trains (four helper processes at a full core each).
# Only the sets not yet begun; cls_q_all and the older models had four. The settings of the training are the same, its random draws are not
HELPERS = {"train_overrides": {"workers": 8}}


def write(tag, about, share=None, only=None, more=()):
    src = {"pool": "v3.7", "split": "train", "batches": ["first"], **({"share": share} if share else {})}
    rules = [*more, *(drop("v3.7", [j for j in JOBS if j not in only], f"only the job {', '.join(only)}") if only else [])]
    d = {**BASE, "name": f"cls_q_{tag}", "about": "Version 3.7 (approved 2026-12-18) added to versions 3.2 and 3.6.2. " + about, "train": [*BASE["train"], src],
         "test": [*BASE["test"], {"pool": "v3.7", "split": "test", "batches": ["modtest"]}], **({"relabel": rules} if rules else {}), **({} if tag == "all" else HELPERS)}
    text, f = json.dumps(d, indent=1) + "\n", R / f"cls_q_{tag}.json"
    if not f.exists() or f.read_text(encoding="utf-8") != text:          # a recipe in use is not touched when nothing changes
        f.write_text(text, encoding="utf-8", newline="\n")
    print(d["name"])


write("all", "The whole first batch: the version itself.")
write("all_s50", "Half of the first batch (growth).", share=0.5)
write("all_s25", "A quarter of the first batch (growth).", share=0.25)
write("core", "The 700 plain stills from every side.", only=["plain"])
# the base already holds every plain still of 3.6.2 (522), so "as many of 3.6.2's plain stills" is the base itself: take them out, put as many new ones in
write("swap", "3.6.2's 522 plain stills out, as many of 3.7's in; against cls_p_all.", share=0.746, only=["plain"], more=drop("v3.6.2", ["core"], "3.7's plain stills in their place"))
for job, share in (("follow", 0.6), ("close", 0.5), ("beside", 0.4)):
    write(job, f"The job {job}.", only=[job])
    write(f"plain{int(100 * share)}", f"As many plain stills as the job {job} has: its control.", share=share, only=["plain"])
