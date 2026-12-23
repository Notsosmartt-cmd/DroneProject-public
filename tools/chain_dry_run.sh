#!/usr/bin/env bash
# Dry run of a render-train-fly chain before its long steps (problem P5, 2026-12-11). Each check runs the real tool on the
# smallest input, so a fault in the chain's own scripts shows in minutes, not after hours of rendering. Run it after the
# first stills of a pilot render and its crop preparation, before training starts:
#   bash tools/chain_dry_run.sh RECIPE.json [IMGSZ]
# Checks, in order: no bash script has Windows line endings; the heavy-job guard answers; the recipe builds (every pool
# registered and allowed for its split); the crop preparation and the queues import their neighbours under python -I;
# one seed trains for one epoch under the name <recipe>_<size>_dryrun; the Pi answers for the export; the Gazebo gates
# pass. Prints one line per check and exits 1 if any failed. Training uses the NVIDIA card for about a minute and takes
# the guard's rtx lane itself; run the script from Git Bash, not through the guard.
set -u
RECIPE=$1; SIZE=${2:-128}
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
SR=$REPO/sim/shirt_render
fail=0
ok() { echo "ok    $*"; }
bad() { echo "FAIL  $*"; fail=1; }
cd "$REPO"

crlf=$(python -I -c "
import glob
print(' '.join(f for p in ('tools/*.sh', 'tools/*/*.sh', 'sim/gazebo/*.sh', 'node/tests/*.sh') for f in glob.glob(p) if b'\\r' in open(f, 'rb').read()))")
[ -z "$crlf" ] && ok "bash scripts have Linux line endings" || bad "Windows line endings (bash in WSL rejects them): $crlf"

python -I tools/heavy_guard.py status > /dev/null 2>&1 && ok "heavy_guard answers" || bad "heavy_guard status failed"

(cd "$SR" && python pools.py build "$REPO/$RECIPE" > /tmp/dry_pools.txt 2>&1 || python -I -c "
import sys; sys.path.insert(0, '.'); from pools import build; build(sys.argv[1])" "$REPO/$RECIPE" > /tmp/dry_pools.txt 2>&1) \
  && ok "recipe $RECIPE builds" || bad "recipe $RECIPE does not build: $(tail -1 /tmp/dry_pools.txt)"

for s in prepare_v3.py video_queue.py render_queue.py batch_sizes.py; do
  all=$(cd "$SR" && python -I "$s" 2>&1); out=$(echo "$all" | grep -E "ModuleNotFoundError|ImportError|command not found" | head -1)
  [ -n "$all" ] && [ -z "$out" ] && ok "$s imports under python -I" || bad "$s: ${out:-no output}"
done

if SCOREBOARD_DRY_RUN=1 python -I tools/heavy_guard.py run --lane rtx dryrun_train -- python -I tools/audit/scoreboard.py train "$RECIPE" --seeds 1 --imgsz "$SIZE" > /tmp/dry_train.txt 2>&1; then
  ok "one seed trains one epoch ($(basename "$RECIPE" .json)_${SIZE}_dryrun)"
else
  bad "training failed: $(grep -v '^\s*$' /tmp/dry_train.txt | tail -1)"
fi

ssh -i "$HOME/.ssh/drone_pi" -o BatchMode=yes -o ConnectTimeout=5 drone@192.168.50.2 'test -x ~/venvs/yolo/bin/python' 2>/dev/null \
  && ok "the Pi answers and has its export tools" || bad "the Pi does not answer (the export step would fail)"

if MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 bash -c "cd ${DRONE_REPO:-/mnt/g/DroneProject} && BUILD=\$HOME/build/shirt_node_chain bash tools/chain_gates.sh /tmp/dry_gates" > /tmp/dry_gates.txt 2>&1; then
  ok "Gazebo gates pass"
else
  bad "Gazebo gates: $(grep -E '^(FAIL|BAD)' /tmp/dry_gates.txt | head -1)"
fi

[ $fail = 0 ] && echo "dry run passed" || echo "dry run FAILED: fix the lines above before the long steps"
exit $fail
