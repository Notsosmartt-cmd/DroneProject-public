#!/usr/bin/env bash
# Score every set of a tools/chain_gazebo_leg.sh run (the test chain's Gazebo leg; docs/STAGED_PLAN.md vision track
# step 13). Run in WSL:
#
#   bash tools/chain_gazebo_score.sh <chain out dir> [results dir]
#
# For each set in <chain out dir>/manifest.tsv: the lock review split by distance and by view
# (tools/audit/gazebo_lock_review.py --split, also as JSON), the run table (tools/score_vision.py for the phase 6 sets,
# tools/score_follow.py for the follow and ladder sets, against the band and floor of the flight profile's rung), the
# lock events run by run, and for the follow sets the flown viewpoints
# (tools/flown_viewpoints.py). Writes <results dir>/<set>.txt and .json (default <chain out dir>/scores) and prints a
# one-line summary per set.
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
CH=${1:?chain out dir}
RES=${2:-$CH/scores}
mkdir -p "$RES"
tail -n +2 "$CH/manifest.tsv" | while IFS=$'\t' read -r set start end secs status logs; do
  [ "$logs" = "-" ] || [ -z "$logs" ] && { echo "$set: $status (no logs)"; continue; }
  out=$RES/$set.txt
  {
    echo "set $set, $start-$end ($secs s wall), $status; logs $logs"
    echo
    python3 -I "$REPO/tools/audit/gazebo_lock_review.py" --split --json "$RES/$set.json" "$logs"
    echo
    python3 -I "$REPO/tools/audit/gazebo_lock_review.py" "$logs"
    echo
    mapfile -t runs < <(find "$logs" -name 'run_*.csv' ! -name '*_vision.csv' | sort)
    case "$set" in
      follow_*|lad_*|fol_*)
        # the rung the set flew (sim/flight_profile.json): its distance, band and floor are the marks
        rung=r9; mins=170
        case "$set" in lad_r[0-9]*) rung=${set#lad_}; rung=${rung%%_*}; mins=90 ;; fol_r[0-9]*) rung=${set#fol_}; rung=${rung%%_*}; mins=90 ;; esac
        [ -n "${RUNG:-}" ] && rung=$RUNG
        pf() { python3 -I "$REPO/tools/flight_profile.py" --rung-field "$rung" "$1"; }
        read -r lo hi <<< "$(pf band_m)"
        python3 -I "$REPO/tools/score_follow.py" --min-s "$mins" --standoff "$(pf standoff_m)" --band-lo "$lo" --band-hi "$hi"           --min-dist "$(pf floor_m)" "${runs[@]}"
        echo
        python3 -I "$REPO/tools/flown_viewpoints.py" "$RES/${set}_flown.json" "$logs" ;;
      *)
        python3 -I "$REPO/tools/score_vision.py" --min-s 120 "${runs[@]}" ;;
    esac
  } > "$out" 2>&1
  echo "$set ($secs s, $status): $(grep -m1 '^all |' "$out" | cut -d'|' -f2-6)"
done
