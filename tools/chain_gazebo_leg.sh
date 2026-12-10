#!/usr/bin/env bash
# The Gazebo leg of the sequential test chain (docs/STAGED_PLAN.md vision track step 13, chain step 4; added 2026-12-09):
# closed-loop sets in the Gazebo copies with the people ported from the renders (MPFB figures, sim/gazebo/mpfb_figures.py)
# and the Pi's own models, one set after another, each with a time limit, its wall time written to a manifest.
# Run in WSL, in the background (it takes hours):
#
#   BUILD=~/build/shirt_node_chain bash tools/chain_gazebo_leg.sh <out dir> [set ...]     (default: every set below)
#
# Sets (identity: the 128 px shirt classifier, version 3.2 batch a seed 1; lock: the node's default per-frame rule):
#   gt_cam640       Grass and trees copy, target in the shirt and a red crosser; stock YOLO11n at 640 with the 4:3
#                   picture squeezed (the AI Camera's model, float on the PC), PC speed; 10 runs, run 1 recorded
#   gt_pi320        the same with the Pi's fallback (stock YOLO11n NCNN 320 letterboxed) at the Pi's speed
#                   (one frame per 0.13 s, 0.2 s extra delay, as SIM_PLAN phases 7-8)
#   gt_tuned640     the same with the detector fine-tuned on version 3.2 renders, run the camera's way
#   follow_cam640   slow follow (shirt_follow course with the MPFB people), camera model, PC speed; 5 runs of 180 s
#   gt_look_cam640  Grass and trees with the look-alike crosser (the shirt's cloth without the print), camera model
#   follow_pi320    slow follow with the Pi's fallback at the Pi's speed
#   gt_cam640_n3    gt_cam640 with camera noise added in the node, sd 3 levels of 255 (sim_noise_sd); 5 runs
#   gt_cam640_n6    the same at sd 6
#   pr_cam640       Pine Ridge copy with the MPFB people, camera model; 5 runs
#   pr_tuned640     Pine Ridge, the tuned detector the camera's way; 5 runs
# Follow-distance ladder, not in the default list (name them; added 2026-12-09 with the shared flight profile,
# sim/flight_profile.json): the follow course at one rung of the profile, 2 runs of 100 s, the camera's detector and
# the colour check as the identity (it holds the shirt figure from every side, so the lock rule and the classifier do
# not decide the result; identity = truth answers "can't tell" on a back view as the label rule does, and a track
# swap at a crossing then ends the run). This measures the camera's framing, the range estimate and the control:
#   lad_r9 lad_r6 lad_r4 lad_r3 lad_r2      the 9 m limits (follow.far_limits: 30 deg/s turn, 0.5 m/s back, 0.5 m/s2)
#   lad_r6_near ... lad_r2_near             the goal's limits (follow.near_limits), passed on the command line
#   lad_<rung>_conf                         no limits passed: the config file's own, which --sync keeps at the goal's
#                                           (the check that the node alone flies the goal as lad_<rung>_near does)
#   lad_r2_near_pi                          the goal rung at the Pi's speed (one frame per 0.13 s, 0.2 s extra delay)
#   lad_<rung>_near_drift                   the same follow while the height the node reads drifts up by 1 cm a second to
#                                           0.8 m (sim_alt_drift_m_s; a drifting barometer), so the drone sinks
#   lad_<rung>_near_drift_vh                the same with the height taken from the picture (visual_height = true, part
#                                           of the goal's limits since round R007; _near_drift turns it off)
# Every follow set flies a rung: follow_* the baseline rung (r9: 9 m behind at 5 m) unless RUNG is set in the
# environment; every phase 6 set hovers at the profile's height. All sets use the profile's camera.
# Crop comparison, not in the default list (added 2026-12-10, round R008): gt_cam640 with 5 runs,
#   gt5_cam640          the classifier's crop as training cuts it (classifier_crop = padded, the node's default now)
#   gt5_cam640_centre   the node's earlier crop (classifier_crop = centre: the middle of the box)
#   gt5_cam640_ps       gt5_cam640 under the per-second lock rule (round R009)
# Comparison sets, not in the default list (name them): the same with the per-second lock rule proposed 2026-12-08
# (evidence_mode = per_second; the settings of tools/audit/gazebo_lock_check.sh), to see what the lock rule changes:
#   gt_cam640_ps    gt_cam640 under the per-second rule; 10 runs
#   follow_cam640_ps  follow_cam640 under the per-second rule; 5 runs
#
# Before each set: no PX4 running (another session's simulation is never stopped) and at least 6 GB free in WSL,
# else the set is skipped and marked so. A set over its time limit is stopped (stop_sim.sh) and marked "timeout".
# Manifest: <out dir>/manifest.tsv (set, start, end, seconds, status, log folder). Score afterwards with
# tools/audit/gazebo_lock_review.py --split and tools/score_follow.py.
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
OUT=${1:?out dir}
shift
mkdir -p "$OUT"
export BUILD=${BUILD:-$HOME/build/shirt_node_chain}
N=/mnt/g/DroneProject/sources/downloads/yolo/ncnn
CLS=(identity=classifier "classifier_model=$N/shirt_cls_v3.2_a_128_s1_ncnn_model" classifier_size=128)
CAM640=("detector_model=$N/yolo11n_640_ncnn_model" detector_size=640 detector_resize=squeeze)
TUNED640=("detector_model=$N/det_v32ft416_640_ncnn_model" detector_size=640 detector_resize=squeeze)
PERSEC=(evidence_mode=per_second evidence_rate_hz=4 evidence_cap=20 evidence_clip_neg=1.5 lock_drop_at=-6)
COLOURID=(identity=colour)
DRIFT=(sim_alt_drift_m_s=0.01 sim_alt_err_max_m=0.8)
PI320=("detector_model=$N/yolo11n_320_ncnn_model" detector_size=320 detector_resize=letterbox
       vision_min_period_s=0.13 vision_extra_delay_s=0.2)
SETS=(gt_cam640 gt_pi320 gt_tuned640 follow_cam640 gt_look_cam640 follow_pi320 gt_cam640_n3 gt_cam640_n6 pr_cam640 pr_tuned640)
[ $# -gt 0 ] && SETS=("$@")
MAN=$OUT/manifest.tsv
[ -f "$MAN" ] || printf "set\tstart\tend\tseconds\tstatus\tlogs\n" > "$MAN"

phase6() {   # scene people runs secs [VIDEO] -- node keys
  local scene=$1 people=$2 runs=$3 secs=$4 video=$5
  shift 5
  PEOPLE=$people VIDEO_RUN1=$video BUILD=$BUILD bash "$REPO/tools/scene_phase6.sh" "$scene" "$runs" "$secs" "$@"
}

follow() {   # runs secs -- node keys
  local runs=$1 secs=$2 world=shirt_follow_mpfb
  shift 2
  [ -f "$REPO/sim/gazebo/worlds/$world.sdf" ] || python3 -I "$REPO/sim/gazebo/mpfb_figures.py" "$REPO/sim/gazebo/worlds/shirt_follow.sdf" mpfb
  local log=$HOME/node_logs/follow_mpfb_$(date +%Y%m%d_%H%M)
  mkdir -p "$log"
  export GZ_PARTITION=${GZ_PARTITION:-px4sim}
  bash "$REPO/sim/gazebo/run_sim.sh" --world "$world" --headless --no-qgc > "$log/sim.log" 2>&1 &
  local ok=0
  for _ in $(seq 1 240); do
    grep -q "Startup script returned successfully" "$log/sim.log" && grep -q "home set" "$log/sim.log" && { ok=1; break; }
    sleep 1
  done
  if [ $ok = 0 ]; then echo "PX4 not ready after 240 s"; bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null; return 1; fi
  sleep 3
  python3 -I "$REPO/tools/truth_bridge.py" --world "$world" --quiet > "$log/bridge.log" 2>&1 &
  local bridge=$!
  sleep 2
  python3 -I "$REPO/tools/gz_rate.py" "$world" 10 x500_mono_cam_0 | tee "$log/summary.txt"
  LOG_DIR=$log BUILD=$BUILD WORLD=$world FIGURE=mpfb bash "$REPO/node/tests/follow_test.sh" "$runs" "$secs" "$@" 2>&1 | tee -a "$log/summary.txt"
  python3 -I "$REPO/tools/gz_rate.py" "$world" 10 x500_mono_cam_0 | tee -a "$log/summary.txt"
  kill "$bridge" 2>/dev/null
  local bin=${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin
  "$bin/px4-commander" land > /dev/null 2>&1
  for _ in $(seq 1 60); do "$bin/px4-listener" vehicle_status -n 1 2>/dev/null | grep -q "arming_state: 1" && break; sleep 1; done
  bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null 2>&1
  echo "logs in $log"
}

rung_of() { local r=${1#lad_}; echo "${r%%_*}"; }   # lad_r25_near_pi -> r25

run_set() {
  case "$1" in
    gt_cam640)      phase6 grass_trees mpfb 10 125 1 "${CLS[@]}" "${CAM640[@]}" ;;
    gt_pi320)       phase6 grass_trees mpfb 10 125 0 "${CLS[@]}" "${PI320[@]}" ;;
    gt_tuned640)    phase6 grass_trees mpfb 10 125 0 "${CLS[@]}" "${TUNED640[@]}" ;;
    gt_look_cam640) phase6 grass_trees mpfb_lookalike 10 125 0 "${CLS[@]}" "${CAM640[@]}" ;;
    gt_cam640_n3)   phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" sim_noise_sd=3 ;;
    gt_cam640_n6)   phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" sim_noise_sd=6 ;;
    pr_cam640)      phase6 pine_ridge mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" ;;
    pr_tuned640)    phase6 pine_ridge mpfb 5 125 0 "${CLS[@]}" "${TUNED640[@]}" ;;
    follow_cam640)  follow 5 180 "${CLS[@]}" "${CAM640[@]}" ;;
    follow_pi320)   follow 5 180 "${CLS[@]}" "${PI320[@]}" ;;
    lad_r[0-9]*_near_drift_vh) RUNG=$(rung_of "$1") NEAR=1 follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" "${DRIFT[@]}" visual_height=true ;;
    lad_r[0-9]*_near_drift) RUNG=$(rung_of "$1") NEAR=1 follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" "${DRIFT[@]}" visual_height=false ;;
    lad_r[0-9]*_near_pi) RUNG=$(rung_of "$1") NEAR=1 follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    lad_r[0-9]*_near) RUNG=$(rung_of "$1") NEAR=1 follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" ;;
    lad_r[0-9]*_conf) RUNG=$(rung_of "$1") LIMITS=config follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" ;;
    lad_r[0-9]*)    RUNG=$(rung_of "$1") follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" ;;
    gt5_cam640)     phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" ;;
    gt5_cam640_centre) phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" classifier_crop=centre ;;
    gt5_cam640_ps)  phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" ;;
    gt_cam640_ps)   phase6 grass_trees mpfb 10 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" ;;
    follow_cam640_ps) follow 5 180 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" ;;
    *) echo "unknown set $1"; return 2 ;;
  esac
}

limit_s() {   # generous: runs x (seconds + 3 min) + 10 min start-up and scoring
  case "$1" in
    lad_*) echo $((2 * (100 + 330) + 600)) ;;
    follow_*) echo $((5 * (180 + 330) + 600)) ;;
    gt_cam640|gt_pi320|gt_tuned640|gt_look_cam640|gt_cam640_ps) echo $((10 * (125 + 180) + 600)) ;;
    *) echo $((5 * (125 + 180) + 900)) ;;
  esac
}

for s in "${SETS[@]}"; do
  start=$(date +%s)
  stamp=$(date +%H:%M:%S)
  if pgrep -x px4 > /dev/null; then
    printf "%s\t%s\t%s\t0\tskipped: PX4 already running\t-\n" "$s" "$stamp" "$stamp" >> "$MAN"
    echo "[$stamp] $s skipped: PX4 already running"
    continue
  fi
  avail=$(free -g | awk '/^Mem:/ {print $7}')
  if [ "${avail:-0}" -lt 6 ]; then
    printf "%s\t%s\t%s\t0\tskipped: %s GB free\t-\n" "$s" "$stamp" "$stamp" "$avail" >> "$MAN"
    echo "[$stamp] $s skipped: only $avail GB free"
    continue
  fi
  echo "[$stamp] $s start (limit $(limit_s "$s") s)"
  timeout --signal=TERM "$(limit_s "$s")" bash -c "$(declare -f phase6 follow rung_of run_set); $(declare -p REPO BUILD N CLS CAM640 TUNED640 PI320 PERSEC COLOURID DRIFT); run_set $s" \
    > "$OUT/$s.log" 2>&1
  rc=$?
  status=done
  if [ $rc = 124 ]; then
    status=timeout
    pkill -f "$BUILD/shirt_node" 2>/dev/null
    pkill -f "tools/truth_bridge.py" 2>/dev/null
    bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null 2>&1
  elif [ $rc != 0 ]; then
    status="exit $rc"
  fi
  logs=$(grep -o "logs in .*" "$OUT/$s.log" | tail -1 | sed 's/^logs in //')
  end=$(date +%s)
  printf "%s\t%s\t%s\t%s\t%s\t%s\n" "$s" "$stamp" "$(date +%H:%M:%S)" $((end - start)) "$status" "${logs:--}" >> "$MAN"
  echo "[$(date +%H:%M:%S)] $s $status in $((end - start)) s, logs ${logs:--}"
  sleep 5
done
echo "[$(date +%H:%M:%S)] chain gazebo leg finished"
