#!/usr/bin/env bash
# Isolated startup experiment; network and PID namespace MUST be created by caller.
set -euo pipefail
ip link set lo up
export GZ_PARTITION=yaw_audit_20261213
export PX4_ISOLATED_WORKDIR="$(mktemp -u -d /tmp/px4-yaw-audit-20261213-XXXXXX)"
export PX4_GZ_MODELS=/mnt/g/DroneProject/sim/gazebo/models
launcher=/tmp/yaw-audit-launcher-20261213-$PPID.sh
python3 - "$launcher" <<'PY'
from pathlib import Path
import sys
source=Path('/mnt/g/DroneProject/sim/gazebo/run_sim.sh').read_text()
source=source.replace('HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)', 'HERE=/mnt/g/DroneProject/sim/gazebo')
source=source.replace('[ "$MODEL" = gz_x500_mono_cam ] || { echo "Isolated startup requires the x500 camera model" >&2; exit 2; }', '[ "$MODEL" = gz_qav250 ] || exit 2')
source=source.replace('export PX4_SYS_AUTOSTART=4010 PX4_SIM_MODEL="$MODEL" GZ_IP=127.0.0.1', 'export PX4_SYS_AUTOSTART=4010 PX4_SIM_MODEL="$MODEL" PX4_GZ_MODELS="${YAW_MODEL_DIR:-$HERE/models}" GZ_IP=127.0.0.1')
source=source.replace('if gz topic -l 2>/dev/null | grep -q', '''if [ "${YAW_ALLOCATOR_TILT10:-0}" = 1 ]; then
  for i in 0 1 2 3; do export "PX4_PARAM_CA_ROTOR${i}_AX=0.17364818" "PX4_PARAM_CA_ROTOR${i}_AY=0" "PX4_PARAM_CA_ROTOR${i}_AZ=-0.98480775"; done
fi
if gz topic -l 2>/dev/null | grep -q''', 1)
Path(sys.argv[1]).write_text(source)
PY
bash "$launcher" --model qav250 --headless --no-qgc --camera stock --world shirt_lawn
