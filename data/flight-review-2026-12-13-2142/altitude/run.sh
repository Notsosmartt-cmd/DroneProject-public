set -eu
test $$ = 1
mount -t tmpfs tmpfs /tmp
ln -s /mnt/wslg/.X11-unix /tmp/.X11-unix
ip link set lo up
export CASE=$1
[[ $CASE =~ ^(second|third|alt)[A-Za-z0-9_]*$ ]] || exit 2
[[ ! -e "$CASE.ulg" && ! -e "$CASE.log" ]] || { echo "Use a fresh case name"; exit 2; }
export YAW_MODEL_DIR=/mnt/g/DroneProject/sim/gazebo/variants/qav250_flight13
for m in 120 130; do if [[ $CASE == *$m ]]; then export YAW_MODEL_DIR=$PWD/$m; fi; done
export NUM=13
if [[ $CASE == second* ]]; then export NUM=11; fi
export GZ_PARTITION=flight13_$CASE
dir=$(mktemp -d)
export PX4_ISOLATED_WORKDIR=$dir/work
export PX4_GZ_MODELS=$YAW_MODEL_DIR
export SIMHERE=$PWD
python3 - "$dir/start" <<'PY'
from pathlib import Path
import sys
s=Path('../../flight-review-2026-12-12-1333/gazebo-yaw-isolated.sh').read_text()
s=s[s.index('source=Path'):s.index("Path(sys.argv")]
exec(s)
source=source.replace('if gz topic -l 2>/dev/null | grep -q','source "$SIMHERE/match$NUM.sh"\nif [[ $CASE == alt* ]]; then export PX4_PARAM_EKF2_REQ_GPS_H=12; fi\nif [[ $CASE == altShort* ]]; then export PX4_PARAM_EKF2_REQ_GPS_H=23; fi\nif [[ $CASE == *Baro* ]]; then export PX4_PARAM_EKF2_HGT_REF=0; fi\nif gz topic -l 2>/dev/null | grep -q',1)
Path(sys.argv[1]).write_text(source)
PY
bash "$dir/start" --model qav250 --headless --no-qgc --camera stock --world shirt_lawn > "$CASE.log" 2>&1 &
sleep 4
python3 -u drive.py > "$CASE.txt" 2>&1 || tail "$CASE.txt"
sleep 2
find "$dir/work" -name '*.ulg' -exec cp {} "$CASE.ulg" \;
