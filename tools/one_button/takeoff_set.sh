#!/usr/bin/env bash
# A set of simulated flights in one turn of the gazebo lane, several at once (Git Bash on the PC; wiki problem S34):
#   bash tools/one_button/takeoff_set.sh NAME CASES.json [NAME2] [takeoff_slots.py's options]
# Results: sim/flights/takeoff/NAME/CASE/ (git-ignored; NAME2: another folder name), and slots.csv there. The same command resumes.
# Each flight runs in a slot of its own (tools/sim_slot.sh) with the person finder on the graphics card (tools/sim_detector); takeoff_slots.py
# finds how many this PC carries, checks every flight's picture rate and flies a disturbed one again. Four at once gave line14's result, 12 of 12,
# in 11 minutes instead of 46 (2026-12-19). Do not go back to one at a time. The marks: tools/one_button/judge.py NAME.
cd "$(dirname "${BASH_SOURCE[0]}")/../.." || exit 1
export MSYS_NO_PATHCONV=1
[ $# -ge 2 ] || { sed -n 2,8p "${BASH_SOURCE[0]}"; exit 2; }
NAME=$1 CASES=$2; shift 2
OUT=$NAME; case ${1:-} in ''|--*) ;; *) OUT=$1; shift;; esac
mkdir -p "sim/flights/takeoff/$OUT"
exec python -I tools/heavy_guard.py run --lane gazebo "takeoff_$OUT" -- python -I tools/one_button/takeoff_slots.py "sim/flights/takeoff/$OUT" "$CASES" "$@"
