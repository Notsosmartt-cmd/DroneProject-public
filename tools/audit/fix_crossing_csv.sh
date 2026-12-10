#!/usr/bin/env bash
# The first build of crossing_doubt (2026-12-08/09) wrote its event as "doubt N, lift M crossing": the comma split the
# node's CSV row. Copy a log folder with that comma taken out, so tools/score_vision.py and score_follow.py read it.
#   bash tools/audit/fix_crossing_csv.sh ~/node_logs/<folder>     -> ~/node_logs/<folder>_fixed
set -eu
src=$1; dst=${src%/}_fixed
mkdir -p "$dst"
for f in "$src"/*; do
  case "$f" in
    *.csv) sed -E 's/(doubt [0-9]+), (lift [0-9]+ crossing)/\1 and \2/g' "$f" > "$dst/$(basename "$f")" ;;
    *) cp "$f" "$dst/" ;;
  esac
done
echo "$dst"
