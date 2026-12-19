#!/usr/bin/env bash
# A set of simulated flights, several at once (Git Bash on the PC; wiki problem S34):
#   bash tools/one_button/takeoff_set.sh NAME CASES.json [NAME2 CASES2.json ...] [takeoff_slots.py's options]
# Several sets: all in one call, not a call each.
# Results: sim/flights/takeoff/NAME/CASE/ (git-ignored), and slots.csv there. The same command resumes.
# Each flight runs in a slot of its own (tools/sim_slot.sh) with the person finder on the graphics card (tools/sim_detector); takeoff_slots.py
# asks the guard for a share for each flight, so several sets and agents fly beside each other, checks every picture rate and flies a disturbed one again. Four at once gave line14's result, 12 of 12,
# in 11 minutes instead of 46 (2026-12-19). Do not go back to one at a time. The marks: tools/one_button/judge.py NAME.
cd "$(dirname "${BASH_SOURCE[0]}")/../.." || exit 1
export MSYS_NO_PATHCONV=1
[ $# -ge 2 ] || { sed -n 2,11p "${BASH_SOURCE[0]}"; exit 2; }
ARGS=()
while [ $# -gt 0 ]; do
  case $1 in --*) ARGS+=("$@"); break;; esac
  case ${2:-} in *.json) ;; *) echo "after the name $1 comes its cases file" >&2; exit 2;; esac
  mkdir -p "sim/flights/takeoff/$1"; ARGS+=("sim/flights/takeoff/$1" "$2"); shift 2
done
exec python -I tools/one_button/takeoff_slots.py "${ARGS[@]}"
