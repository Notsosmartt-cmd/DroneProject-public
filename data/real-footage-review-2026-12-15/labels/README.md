# Labels for the real footage (2026-12-15)

The scripts that labelled the real crops of 2026-12-12 and 2026-12-03, and the labels themselves (ids and labels only, no pictures). The pictures and the full tables are on this machine in `sources/downloads/real_2026-12-12/` and `sources/downloads/real_2026-12-03_evidence3/`, each with a `MANIFEST.md` that says what was done, why and how. Both are registered in `sim/shirt_render/data_pools.json` as test-only pools. The record is wiki finding 204.

1. `make_sheets.py`: which crops are looked at, and the contact sheets for two passes, the check of the colour rule and the frames with nobody found.
2. `merge_labels.py [--sheets]`: joins the passes, measures how far they agree, makes the sheets for a third look.
3. `organize.py`: the final labels, the pools' folders and tables, `labels_<pool>.json` here.
