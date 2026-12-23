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
#   gt5_hold_ps_cd, fol_r25_hold_ps_cd: L2 and L3 (evidence_drop_floor, hold_after_drop_s=10; round R013)
#   gt5_tilt_ps_cd, fol_r25_tilt_ff, fol_r25_base: L8, F3, F8 (yaw_tilt, yaw_ff_gain, follow_engage_max_m; round R014)
#   fol_r25_gps1, fol_r25_gps3: S8, the goal follow with the GPS error presets (open ground, under trees; PX4 built
#                       with sim/gazebo/px4_patches in ~/PX4-gpsnoise) and the height drift, the height from the picture on
#   fol_r25_skip_ps_cd, gt5_skip_cd: F2 and L5, no identity answer for boxes cut by the edge or covered (round R018)
#   gt5_tex_ps_cd: S3, the textured copy (ground and bark from the scene's textures; round R016)
#   gt5_turn90_ps_cd: S4, the figures turn at most 90 deg/s (round R015); gt5_torso_ps_cd and the like: C21 (round R012, the torso's more certain answer); *_torso2_*: the torso only when the whole crop can't tell (R012b)
#   *_cd                the same with crossing_doubt = true (round R011): gt5_cam640_ps_cd, gt5_cam640_cd (per frame),
#                       gt5_look_ps(_cd), gt5_look_cd (the look-alike world), fol_r25_ps_cd, fol_r25_cd (the 2.5 m follow
#                       with the shirt classifier, 3 runs of 100 s)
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
# REPO_OVERRIDE: the repo when a frozen copy of this script runs from elsewhere (so this file can be edited meanwhile)
REPO=${REPO_OVERRIDE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}
OUT=${1:?out dir}
shift
mkdir -p "$OUT"
export BUILD=${BUILD:-$HOME/build/shirt_node_chain}
N=${DRONE_REPO:-/mnt/g/DroneProject}/sources/downloads/yolo/ncnn
CLS=(identity=classifier "classifier_model=$N/shirt_cls_v3.2_a_128_s1_ncnn_model" classifier_size=128)
CAM640=("detector_model=$N/yolo11n_640_ncnn_model" detector_size=640 detector_resize=squeeze)
TUNED640=("detector_model=$N/det_v32ft416_640_ncnn_model" detector_size=640 detector_resize=squeeze)
TORSO=("classifier_torso_model=$N/shirt_cls_torso1_128_s1_ncnn_model" classifier_torso_min_h=200)   # C21: adopted in wiki round R014 (queue r012b) with the default mode when_unsure
PERSEC=(evidence_mode=per_second evidence_rate_hz=4 evidence_cap=20 evidence_clip_neg=1.5 lock_drop_at=-6)
# From round R011 the node's config files hold the per-second rule with crossing_doubt (problem L7, 2026-12-10). The sets
# that flew the earlier rule name it, so they fly as they did: PERFRAME is the per-frame rule without crossing doubt, and
# a per-second set without "_cd" in its name turns crossing doubt off. (The fol_r25_yaw120* sets of the queue's round r019
# flew the colour check with PERFRAME at 05:56-06:11 and ended at the course's crossing; they now fly ADOPT.)
PERFRAME=(evidence_mode=frame evidence_cap=8 evidence_clip_neg=3 lock_drop_at=-3 crossing_doubt=false)
# The adopted identity and lock stack (2026-12-10): the shirt classifier, the torso crop where the whole crop can't tell,
# the per-second rule with crossing doubt. The follow-tuning sets fly on it.
ADOPT=("${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true "${TORSO[@]}")
# Version 3.5's classifier (192 px), exported by tools/export_cls_ncnn.sh after its training; same stack otherwise
CLS35=(identity=classifier "classifier_model=$N/shirt_cls_v3.5_pilot1_192_best_ncnn_model" classifier_size=192)
ADOPT35=("${CLS35[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true "${TORSO[@]}")
COLOURID=(identity=colour)
# PX4 keeps a parameter set at run time across restarts: pin the estimator's GPS and vision settings at every start, so a
# set that turned GPS fusion off (ground-flow test 6, LATE_PARAMS) cannot leave the next one without a position
# (2026-12-11: it did, "PX4 not ready after 240 s"). A set may still override them on its own line.
export PX4_PARAM_EKF2_GPS_CTRL=${PX4_PARAM_EKF2_GPS_CTRL:-7}
export PX4_PARAM_EKF2_EV_CTRL=${PX4_PARAM_EKF2_EV_CTRL:-0}
export PX4_PARAM_EKF2_EV_DELAY=${PX4_PARAM_EKF2_EV_DELAY:-0}   # pinned too: gfn11 set 60 and PX4 keeps parameters
export PX4_PARAM_EKF2_MAG_TYPE=${PX4_PARAM_EKF2_MAG_TYPE:-0}   # pinned too: the heading tests (problem F12) set 1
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
  local runs=$1 secs=$2 world=${FOLLOW_WORLD:-shirt_follow_mpfb}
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
  # one bridge at a time: one left over from an earlier set would send truth for that set's camera as well (found 2026-12-11,
  # nine were running: its process number was taken after later jobs had started, so the wrong one was stopped)
  # (matched from the start of the command: this shell's own command line holds the text of this function)
  pkill -f "^python3 -I [^ ]*/tools/truth_bridge[.]py" 2>/dev/null
  python3 -I "$REPO/tools/truth_bridge.py" --world "$world" --quiet > "$log/bridge.log" 2>&1 &
  local bridge=$!
  local evb=""
  if [ -n "${EV_BRIDGE:-}" ]; then
    # EV_BRIDGE="--noise 0.03 ...": ground-flow test 6, PX4 fed a vision velocity (tools/ground_flow/ev_velocity_bridge.py)
    # shellcheck disable=SC2086
    python3 -I "$REPO/tools/ground_flow/ev_velocity_bridge.py" "$world" $EV_BRIDGE --log "$log/ev_bridge.csv" > "$log/ev_bridge.txt" 2>&1 &
    evb=$!
  fi
  if [ -n "${LATE_PARAMS:-}" ]; then
    # LATE_PARAMS="NAME=value ...": set 10 s after the first arming (as GPS_ZONE_LATE), e.g. EKF2_GPS_CTRL=0
    ( zb=${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin
      for _ in $(seq 1 600); do "$zb/px4-listener" vehicle_status -n 1 2>/dev/null | grep -q "arming_state: 2" && break; sleep 1; done
      sleep 10; for kv in $LATE_PARAMS; do "$zb/px4-param" set "${kv%%=*}" "${kv#*=}"; done > "$log/late_params.txt" 2>&1; date +%T >> "$log/late_params.txt"
      sleep 5; { "$zb/px4-listener" estimator_status_flags -n 1; "$zb/px4-listener" vehicle_visual_odometry -n 1; "$zb/px4-listener" vehicle_local_position -n 1; } > "$log/estimator_after.txt" 2>&1 ) &
  fi
  local flog=""
  if [ -n "${FLIGHT_LOG:-}" ]; then
    # FLIGHT_LOG=path.json: the drone's true pose for ground-flow test 2 (tools/ground_flow/gazebo_test2.py)
    python3 -I "$REPO/tools/flight_log.py" "$world" "$FLIGHT_LOG" --fps "${FLIGHT_FPS:-60}" --drone x500_mono_cam_0 > "$log/flight_log.txt" 2>&1 &
    flog=$!
  fi
  sleep 2
  python3 -I "$REPO/tools/gz_rate.py" "$world" 10 x500_mono_cam_0 | tee "$log/summary.txt"
  local zone_watch=""
  if [ -n "${GPS_ZONE_LATE:-}" ]; then
    # S8: PX4 starts with the stock GPS (its preflight checks refuse the error presets at start-up, as a real drone gets
    # its fix in the open before take-off); the error preset is switched on 10 s after the first arming
    ( zb=${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin
      for _ in $(seq 1 600); do "$zb/px4-listener" vehicle_status -n 1 2>/dev/null | grep -q "arming_state: 2" && break; sleep 1; done
      sleep 10; "$zb/px4-param" set SIM_GPS_ZONE "$GPS_ZONE_LATE" > "$log/gps_zone.txt" 2>&1; date +%T >> "$log/gps_zone.txt" ) &
    zone_watch=$!
  fi
  LOG_DIR=$log BUILD=$BUILD WORLD=$world FIGURE=mpfb bash "$REPO/node/tests/follow_test.sh" "$runs" "$secs" "$@" 2>&1 | tee -a "$log/summary.txt"
  python3 -I "$REPO/tools/gz_rate.py" "$world" 10 x500_mono_cam_0 | tee -a "$log/summary.txt"
  [ -n "$flog" ] && kill "$flog" 2>/dev/null
  [ -n "$evb" ] && kill "$evb" 2>/dev/null
  if [ -n "${LATE_PARAMS:-}${EV_BRIDGE:-}" ]; then
    # PX4 keeps parameters set at run time: put the estimator's back, so the next set starts with GPS fused
    "${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin/px4-param" reset EKF2_GPS_CTRL EKF2_EV_CTRL > /dev/null 2>&1
    "${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin/px4-param" save > /dev/null 2>&1   # else PX4 stops before it is written
  fi
  kill "$bridge" 2>/dev/null
  [ -n "$zone_watch" ] && kill "$zone_watch" 2>/dev/null
  local bin=${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin
  "$bin/px4-commander" land > /dev/null 2>&1
  for _ in $(seq 1 60); do "$bin/px4-listener" vehicle_status -n 1 2>/dev/null | grep -q "arming_state: 1" && break; sleep 1; done
  bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null 2>&1
  echo "logs in $log"
}

place() {   # place_<gps|nogps>_<lens height, cm>_<distance, cm>_<n>; PLACE_ARGS: more node settings
  local mode lens dist hold up
  IFS=_ read -r _ mode lens dist _ <<< "$1"
  hold=$(awk -v h="$lens" 'BEGIN { printf "%.2f", h / 100 - 0.24 }')      # the simulated lens is 0.24 m above PX4's point
  up=$(awk -v h="$hold" 'BEGIN { printf "%.2f", (h < 1.76) ? 1.76 : h }')  # PX4 does not finish its return lower than this
  local gps=()
  export DRONE_CAM=asbuilt SIM_CAMERA=asbuilt FOLLOW_WORLD=${PLACE_WORLD:-shirt_follow_mpfb_textured} RUNG=r25 LIMITS=config
  export FLIGHT_LOG=$HOME/node_logs/place_flight.json FLIGHT_FPS=30
  rm -f "$FLIGHT_LOG"
  if [ "$mode" = nogps ]; then
    export PX4_PARAM_EKF2_EV_CTRL=4 PX4_PARAM_EKF2_EV_DELAY=60 PX4_PARAM_EKF2_MAG_TYPE=${NOGPS_MAG:-1} LATE_PARAMS="EKF2_GPS_CTRL=0"
    gps=(ground_flow=true gf_scale=0.5 gf_send_odometry=true)
  fi
  # shellcheck disable=SC2086
  follow 1 "${PLACE_SECS:-100}" "${DRIFT[@]}" "${PI320[@]}" takeoff_alt_m="$up" hold_alt_m="$hold" \
    follow_standoff_m="$(awk -v d="$dist" 'BEGIN { printf "%.2f", d / 100 }')" "${gps[@]}" ${PLACE_ARGS:-}
}

rung_of() { local r=${1#lad_}; echo "${r%%_*}"; }   # lad_r25_near_pi -> r25

run_set() {
  case "$1" in
    gt_cam640)      phase6 grass_trees mpfb 10 125 1 "${CLS[@]}" "${CAM640[@]}" "${PERFRAME[@]}" ;;
    gt_pi320)       phase6 grass_trees mpfb 10 125 0 "${CLS[@]}" "${PI320[@]}" "${PERFRAME[@]}" ;;
    gt_tuned640)    phase6 grass_trees mpfb 10 125 0 "${CLS[@]}" "${TUNED640[@]}" "${PERFRAME[@]}" ;;
    gt_look_cam640) phase6 grass_trees mpfb_lookalike 10 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERFRAME[@]}" ;;
    gt_cam640_n3)   phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" sim_noise_sd=3 "${PERFRAME[@]}" ;;
    gt_cam640_n6)   phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" sim_noise_sd=6 "${PERFRAME[@]}" ;;
    pr_cam640)      phase6 pine_ridge mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERFRAME[@]}" ;;
    pr_tuned640)    phase6 pine_ridge mpfb 5 125 0 "${CLS[@]}" "${TUNED640[@]}" "${PERFRAME[@]}" ;;
    follow_cam640)  follow 5 180 "${CLS[@]}" "${CAM640[@]}" "${PERFRAME[@]}" ;;
    follow_pi320)   follow 5 180 "${CLS[@]}" "${PI320[@]}" "${PERFRAME[@]}" ;;
    lad_r[0-9]*_near_drift_vh) RUNG=$(rung_of "$1") NEAR=1 follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" "${DRIFT[@]}" visual_height=true "${PERFRAME[@]}" ;;
    lad_r[0-9]*_near_drift) RUNG=$(rung_of "$1") NEAR=1 follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" "${DRIFT[@]}" visual_height=false "${PERFRAME[@]}" ;;
    lad_r[0-9]*_near_pi) RUNG=$(rung_of "$1") NEAR=1 follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" vision_min_period_s=0.13 vision_extra_delay_s=0.2 "${PERFRAME[@]}" ;;
    lad_r[0-9]*_near) RUNG=$(rung_of "$1") NEAR=1 follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" "${PERFRAME[@]}" ;;
    # P6, round R025: the node with its config files alone, no model or rule arguments (the stack the drone would fly)
    # L11, round R026: overlaps with a far smaller person are not crossings (crossing_min_height_ratio)
    # 2026-12-12: the settings adopted that day taken back, all or the tracker one, to see which cost two early losses
    fol_r25_far_pi_old) RUNG=r25 NEAR=1 follow 5 100 vision_min_period_s=0.13 vision_extra_delay_s=0.2 crossing_min_height_ratio=0.7 tracker_first_miss_gate_h=0 lost_turn_deg_s=0 lost_stop_s=3 follow_max_age_s=0.6 vision_max_age_s=0.5 ;;
    fol_r25_far_pi_nogate) RUNG=r25 NEAR=1 follow 5 100 vision_min_period_s=0.13 vision_extra_delay_s=0.2 crossing_min_height_ratio=0.7 tracker_first_miss_gate_h=0 ;;
    fol_r25_far_pi_cut[ab]) RUNG=r25 NEAR=1 follow 5 100 vision_min_period_s=0.13 vision_extra_delay_s=0.2 crossing_min_height_ratio=0.7 tracker_cut_regain=true ;;
    gt5_print_cut) phase6 grass_trees mpfb_print 5 125 0 tracker_cut_regain=true ;;
    gt5_wait_cut)  phase6 grass_trees mpfb 5 125 0 tracker_cut_regain=true ;;
    fol_r25_far_pi) RUNG=r25 NEAR=1 follow 5 100 vision_min_period_s=0.13 vision_extra_delay_s=0.2 crossing_min_height_ratio=0.7 ;;
    fol_r25_base_pi) RUNG=r25 NEAR=1 follow 5 100 vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    gt5_far)        phase6 grass_trees mpfb 5 125 0 crossing_min_height_ratio=0.7 ;;
    # S14, round R027: the print look-alike crossing, and the camera with sensor noise (the adopted stack from the config)
    gt5_print)      phase6 grass_trees mpfb_print 5 125 0 ;;
    gt5_print_regain) phase6 grass_trees mpfb_print 5 125 0 regain_doubt_s=1.0 ;;
    # L13, round R029: a takeover only after the locked track has had no box for 0.5 s
    # L17, 2026-12-16: the lock passes to another track only when that one is in view, after 0.5 s (and the same build without)
    gt5_l17base) phase6 grass_trees mpfb 5 125 0 takeover_seen_only=false takeover_min_empty_s=0 ;;
    gt5_l17)     phase6 grass_trees mpfb 5 125 0 takeover_seen_only=true takeover_min_empty_s=0.5 ;;
    gt5_print_l17) phase6 grass_trees mpfb_print 5 125 0 takeover_seen_only=true takeover_min_empty_s=0.5 ;;
    # L13, round R030: "target" answers capped at 0.5 a second for 3 s after a doubt (doubt_clip_pos)
    # F9, ground-flow test 2: one hover-and-turn run over the textured ground, with the frames recorded and the true pose
    gf_follow)      FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/gf_follow_flight.json RUNG=r25 LIMITS=config follow 1 100 record_video=$HOME/node_logs/gf_follow.avi ;;
    gf_follow_forest|gf_follow_mud|gf_follow_sparse|gf_follow_snow) FOLLOW_WORLD=shirt_follow_mpfb_${1#gf_follow_} FLIGHT_LOG=$HOME/node_logs/${1}_flight.json RUNG=r25 LIMITS=config follow 1 100 record_video=$HOME/node_logs/${1}.avi ;;
    # F9, ground-flow test 6, step 1: the follow with GPS fusion off 10 s after arming, PX4 fed a vision velocity with
    # ground-flow's measured error (0.03 m/s), and the barometer drift on
    ev_follow)      PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" EV_BRIDGE="--noise 0.03" RUNG=r25 LIMITS=config follow 3 100 "${DRIFT[@]}" ;;
    ev_follow5_n0)  PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" EV_BRIDGE="--noise 0.0" RUNG=r25 LIMITS=config follow 5 100 "${DRIFT[@]}" ;;
    ev_follow5_fast) PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" EV_BRIDGE="--noise 0.0 --rate 30 --window 0.034" RUNG=r25 LIMITS=config follow 5 100 "${DRIFT[@]}" ;;
    ev_follow5_fastn) PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" EV_BRIDGE="--noise 0.03 --rate 30 --window 0.034" RUNG=r25 LIMITS=config follow 5 100 "${DRIFT[@]}" ;;
    ev_follow5)     PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" EV_BRIDGE="--noise 0.03" RUNG=r25 LIMITS=config follow 5 100 "${DRIFT[@]}" ;;
    ev_follow_bad)  PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" EV_BRIDGE="--noise 0.1 --bias 0.05 --drop 0.1 --delay 0.1" RUNG=r25 LIMITS=config follow 3 100 "${DRIFT[@]}" ;;
    nogps_follow)   LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 3 100 "${DRIFT[@]}" ;;
    # F9, the estimator in the node: on, not sending (GPS fused), checked against the true pose; then sending with GPS off
    gfn_check)      FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/gfn_check_flight.json RUNG=r25 LIMITS=config follow 1 100 ground_flow=true ;;
    # one run per PX4 start: between runs the node exits and PX4, with GPS off, gets no velocity and lands blind
    gfn_one_[a-e])  FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_send_odometry=true ;;
    gfn_check_half) FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/gfn_check_half_flight.json RUNG=r25 LIMITS=config follow 1 100 ground_flow=true gf_scale=0.5 ;;
    gfn_pind_[a-c]) FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 ground_flow=true gf_send_odometry=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    # S15 and F13: the camera as mounted (level, 960 x 1280 once turned) against the assumed one, the Pi's own detector, at
    # its speed. The name gives the lens height and the distance; the simulated lens sits 0.24 m above PX4's point.
    # where to follow from: place_<gps|nogps>_<lens height, cm>_<distance, cm>_<n> with the camera as mounted, at the Pi's
    # speed with the Pi's own detector, the barometer drift on and the cut-off-feet rules of finding 144 (tools/follow_places.py)
    place_*)        place "$1" ;;
    # F9 and F12 with the camera as mounted: GPS off, the ground-flow velocity, the compass setting on and off
    cam_nogpsmag_18_30_[a-e]) FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/${1}_flight.json FLIGHT_FPS=30 DRONE_CAM=asbuilt SIM_CAMERA=asbuilt PX4_PARAM_EKF2_EV_CTRL=4 PX4_PARAM_EKF2_EV_DELAY=60 PX4_PARAM_EKF2_MAG_TYPE=1 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" "${PI320[@]}" takeoff_alt_m=1.76 hold_alt_m=1.56 follow_standoff_m=3.0 ground_flow=true gf_scale=0.5 gf_send_odometry=true ;;
    cam_nogps_18_30_[a-e]) FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/${1}_flight.json FLIGHT_FPS=30 DRONE_CAM=asbuilt SIM_CAMERA=asbuilt PX4_PARAM_EKF2_EV_CTRL=4 PX4_PARAM_EKF2_EV_DELAY=60 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" "${PI320[@]}" takeoff_alt_m=1.76 hold_alt_m=1.56 follow_standoff_m=3.0 ground_flow=true gf_scale=0.5 gf_send_odometry=true ;;
    # F13: the width asked every time the feet are cut off, at the place that held and at the old goal, which did not
    cam_cutwide_18_30_[a-e]) FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/${1}_flight.json FLIGHT_FPS=30 DRONE_CAM=asbuilt SIM_CAMERA=asbuilt RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" "${PI320[@]}" takeoff_alt_m=1.56 hold_alt_m=1.56 follow_standoff_m=3.0 range_cut_nearest=true ;;
    cam_cutwide_20_25_[a-e]) FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/${1}_flight.json FLIGHT_FPS=30 DRONE_CAM=asbuilt SIM_CAMERA=asbuilt RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" "${PI320[@]}" takeoff_alt_m=1.76 hold_alt_m=1.76 follow_standoff_m=2.5 range_cut_nearest=true ;;
    cam_assumed_20_25_[a-c]) FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/${1}_flight.json FLIGHT_FPS=30 RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" "${PI320[@]}" takeoff_alt_m=1.76 hold_alt_m=1.76 follow_standoff_m=2.5 ;;
    cam_built_20_25_[a-c]) FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/${1}_flight.json FLIGHT_FPS=30 DRONE_CAM=asbuilt SIM_CAMERA=asbuilt RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" "${PI320[@]}" takeoff_alt_m=1.76 hold_alt_m=1.76 follow_standoff_m=2.5 ;;
    cam_built_16_30_[a-c]) FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/${1}_flight.json FLIGHT_FPS=30 DRONE_CAM=asbuilt SIM_CAMERA=asbuilt RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" "${PI320[@]}" takeoff_alt_m=1.76 hold_alt_m=1.36 follow_standoff_m=3.0 ;;
    cam_built_18_30_[a-c]) FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/${1}_flight.json FLIGHT_FPS=30 DRONE_CAM=asbuilt SIM_CAMERA=asbuilt RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" "${PI320[@]}" takeoff_alt_m=1.56 hold_alt_m=1.56 follow_standoff_m=3.0 ;;
    cam_built_18_35_[a-c]) FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/${1}_flight.json FLIGHT_FPS=30 DRONE_CAM=asbuilt SIM_CAMERA=asbuilt RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" "${PI320[@]}" takeoff_alt_m=1.56 hold_alt_m=1.56 follow_standoff_m=3.5 ;;
    gfn_maghdg_[a-e]) FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 PX4_PARAM_EKF2_EV_DELAY=60 PX4_PARAM_EKF2_MAG_TYPE=1 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 40 "${DRIFT[@]}" ground_flow=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 gf_send_odometry=true ;;
    gfn_sd3_[a-e])  FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 PX4_PARAM_EKF2_EV_DELAY=60 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 40 "${DRIFT[@]}" ground_flow=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 gf_send_odometry=true gf_velocity_sd=0.3 ;;
    gfn_cambrake_[a-d]) FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 PX4_PARAM_EKF2_EV_DELAY=60 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 gf_send_odometry=true camera_ahead_of_body_m=0.12 follow_brake_floor_m=1.42 ;;
    gps_cambrake_[a-d]) FOLLOW_WORLD=shirt_follow_mpfb_textured RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 gf_send_odometry=false camera_ahead_of_body_m=0.12 follow_brake_floor_m=1.42 ;;
    gfn_camoff_[a-d]) FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 PX4_PARAM_EKF2_EV_DELAY=60 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 gf_send_odometry=true camera_ahead_of_body_m=0 ;;
    gfn_camon_[a-d]) FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 PX4_PARAM_EKF2_EV_DELAY=60 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 gf_send_odometry=true camera_ahead_of_body_m=0.12 ;;
    gps_camoff_[a-d]) FOLLOW_WORLD=shirt_follow_mpfb_textured RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 gf_send_odometry=false camera_ahead_of_body_m=0 ;;
    gps_camon_[a-d]) FOLLOW_WORLD=shirt_follow_mpfb_textured RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 gf_send_odometry=false camera_ahead_of_body_m=0.12 ;;
    gfn_pidt)       FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/gfn_pidt_flight.json PX4_PARAM_EKF2_EV_CTRL=4 PX4_PARAM_EKF2_EV_DELAY=60 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_scale=0.5 gf_send_odometry=true vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    gps_pidt)       FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/gps_pidt_flight.json RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_scale=0.5 gf_send_odometry=false vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    gfn_pi_truth)   FOLLOW_WORLD=shirt_follow_mpfb_textured FLIGHT_LOG=$HOME/node_logs/gfn_pi_truth_flight.json PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_send_odometry=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    gfn_pim_[a-c])  FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_send_odometry=true gf_scale=0.5 gf_box_margin_px=150 vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    gfn_pid_[a-e])  FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 PX4_PARAM_EKF2_EV_DELAY=60 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_send_odometry=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    gfn_pi_[a-e])   FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 1 100 "${DRIFT[@]}" ground_flow=true gf_send_odometry=true gf_scale=0.5 vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    gfn_follow)     FOLLOW_WORLD=shirt_follow_mpfb_textured PX4_PARAM_EKF2_EV_CTRL=4 LATE_PARAMS="EKF2_GPS_CTRL=0" RUNG=r25 LIMITS=config follow 5 100 "${DRIFT[@]}" ground_flow=true gf_send_odometry=true ;;
    gf_hover)       LOOK=textured FLIGHT_FPS=60 FLIGHT_LOG=$HOME/node_logs/gf_hover_flight.json phase6 grass_trees mpfb 1 125 1 ;;
    gt5_print_cap|gt5_print_cap2) phase6 grass_trees mpfb_print 5 125 0 doubt_clip_pos=0.5 ;;
    gt5_cap)        phase6 grass_trees mpfb 5 125 0 doubt_clip_pos=0.5 ;;
    fol_r25_cap)    RUNG=r25 LIMITS=config follow 3 100 doubt_clip_pos=0.5 ;;
    gt5_print_wait|gt5_print_wait2) phase6 grass_trees mpfb_print 5 125 0 takeover_min_empty_s=0.5 ;;
    gt5_wait)       phase6 grass_trees mpfb 5 125 0 takeover_min_empty_s=0.5 ;;
    gt5_regain)     phase6 grass_trees mpfb 5 125 0 regain_doubt_s=1.0 ;;
    fol_r25_regain) RUNG=r25 LIMITS=config follow 3 100 regain_doubt_s=1.0 ;;
    gt5_noise)      SIM_CAMERA=profile_noisy phase6 grass_trees mpfb 5 125 0 ;;
    gt5_look_noise) SIM_CAMERA=profile_noisy phase6 grass_trees mpfb_lookalike 5 125 0 ;;
    fol_r25_noise)  SIM_CAMERA=profile_noisy RUNG=r25 LIMITS=config follow 3 100 ;;
    conf_hover)     phase6 grass_trees mpfb 5 125 0 ;;
    conf_follow)    RUNG=r25 LIMITS=config follow 3 100 ;;
    lad_r[0-9]*_conf) RUNG=$(rung_of "$1") LIMITS=config follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" "${PERFRAME[@]}" ;;
    lad_r[0-9]*)    RUNG=$(rung_of "$1") follow 2 100 "${COLOURID[@]}" "${CAM640[@]}" "${PERFRAME[@]}" ;;
    gt5_cam640)     phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERFRAME[@]}" ;;
    gt5_cam640_centre) phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" classifier_crop=centre "${PERFRAME[@]}" ;;
    gt5_cam640_ps)  phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=false ;;
    gt5_floor_ps_cd) phase6 grass_trees mpfb 5 125 0 "${ADOPT[@]}" evidence_drop_floor=true ;;
    gt5_hold2_ps_cd) phase6 grass_trees mpfb 5 125 0 "${ADOPT[@]}" evidence_drop_floor=true hold_after_drop_s=10 ;;
    fol_r25_hold2_ps_cd) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" evidence_drop_floor=true hold_after_drop_s=10 ;;
    gt5_hold_ps_cd) phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true evidence_drop_floor=true hold_after_drop_s=10 ;;
    fol_r25_hold_ps_cd) RUNG=r25 NEAR=1 follow 3 100 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true evidence_drop_floor=true hold_after_drop_s=10 ;;
    gt5_tilt_ps_cd) phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true yaw_tilt=true ;;
    fol_r25_tilt_ff) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" yaw_tilt=true yaw_ff_gain=1.0 follow_engage_max_m=10 ;;
    # F1/F2, round R023: no backing away from a person who is already walking away (follow_depart_hold_m_s)
    fol_r25_depart) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" yaw_tilt=true yaw_ff_gain=1.0 follow_engage_max_m=10 follow_depart_hold_m_s=0.2 ;;
    fol_r25_depart_pi) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" vision_min_period_s=0.13 vision_extra_delay_s=0.2 follow_depart_hold_m_s=0.2 ;;
    # F1, round R024: the person's speed kept in the command while it rises (follow_ff_rise_m_s)
    fol_r25_rise) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" yaw_tilt=true yaw_ff_gain=1.0 follow_engage_max_m=10 follow_ff_rise_m_s=0.2 ;;
    fol_r25_rise_pi) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" vision_min_period_s=0.13 vision_extra_delay_s=0.2 follow_ff_rise_m_s=0.2 ;;
    fol_r25_yaw120_ff) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" yaw_tilt=true yaw_ff_gain=1.0 max_yaw_rate_deg_s=120 ;;
    fol_r25_yaw120) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" max_yaw_rate_deg_s=120 ;;
    fol_r25_pi_adopt) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    gt5_v35)        phase6 grass_trees mpfb 5 125 0 "${ADOPT35[@]}" ;;
    gt5_look_v35)   phase6 grass_trees mpfb_lookalike 5 125 0 "${ADOPT35[@]}" ;;
    fol_r25_v35)    RUNG=r25 NEAR=1 follow 3 100 "${ADOPT35[@]}" ;;
    fol_r25_v35_pi) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT35[@]}" vision_min_period_s=0.13 vision_extra_delay_s=0.2 ;;
    fol_r25_base) RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" ;;
    gt5_torso2_ps_cd) phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true "${TORSO[@]}" classifier_torso_mode=when_unsure ;;
    gt5_look_torso2_ps_cd) phase6 grass_trees mpfb_lookalike 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true "${TORSO[@]}" classifier_torso_mode=when_unsure ;;
    fol_r25_torso2_ps_cd) RUNG=r25 NEAR=1 follow 3 100 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true "${TORSO[@]}" classifier_torso_mode=when_unsure ;;
    gt5_torso_ps_cd) phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true "${TORSO[@]}" classifier_torso_mode=more_certain ;;
    gt5_look_torso_ps_cd) phase6 grass_trees mpfb_lookalike 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true "${TORSO[@]}" classifier_torso_mode=more_certain ;;
    fol_r25_torso_ps_cd) RUNG=r25 NEAR=1 follow 3 100 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true "${TORSO[@]}" classifier_torso_mode=more_certain ;;
    gt5_tex_ps_cd) LOOK=textured phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true ;;
    fol_r25_gps1) PX4_DIR=$HOME/PX4-gpsnoise PX4_PARAM_SIM_GPS_ZONE=0 GPS_ZONE_LATE=1 RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" "${DRIFT[@]}" ;;
    fol_r25_gps3) PX4_DIR=$HOME/PX4-gpsnoise PX4_PARAM_SIM_GPS_ZONE=0 GPS_ZONE_LATE=3 RUNG=r25 NEAR=1 follow 3 100 "${ADOPT[@]}" "${DRIFT[@]}" ;;
    # S8 again with one run per PX4 start, so a failed run cannot put the next out of step with the walking figures
    fol_r25_gps1_one_[abc]) PX4_DIR=$HOME/PX4-gpsnoise PX4_PARAM_SIM_GPS_ZONE=0 GPS_ZONE_LATE=1 RUNG=r25 NEAR=1 follow 1 100 "${ADOPT[@]}" "${DRIFT[@]}" ;;
    fol_r25_gps3_one_[abc]) PX4_DIR=$HOME/PX4-gpsnoise PX4_PARAM_SIM_GPS_ZONE=0 GPS_ZONE_LATE=3 RUNG=r25 NEAR=1 follow 1 100 "${ADOPT[@]}" "${DRIFT[@]}" ;;
    fol_r25_nogps_one_[abc]) PX4_DIR=$HOME/PX4-gpsnoise PX4_PARAM_SIM_GPS_ZONE=0 RUNG=r25 NEAR=1 follow 1 100 "${ADOPT[@]}" "${DRIFT[@]}" ;;
    fol_r25_skip_ps_cd) RUNG=r25 NEAR=1 follow 3 100 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true identity_skip_cut=true identity_skip_covered=true ;;
    gt5_skip_cd)    phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" crossing_doubt=true identity_skip_covered=true "${PERFRAME[@]:0:4}" ;;
    gt5_turn90_ps_cd) TURN=90 phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true ;;
    gt5_cam640_ps_cd) phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true ;;
    gt5_cam640_cd)  phase6 grass_trees mpfb 5 125 0 "${CLS[@]}" "${CAM640[@]}" crossing_doubt=true "${PERFRAME[@]:0:4}" ;;
    gt5_look_ps)    phase6 grass_trees mpfb_lookalike 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=false ;;
    gt5_look_ps_cd) phase6 grass_trees mpfb_lookalike 5 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true ;;
    gt5_look_cd)    phase6 grass_trees mpfb_lookalike 5 125 0 "${CLS[@]}" "${CAM640[@]}" crossing_doubt=true "${PERFRAME[@]:0:4}" ;;
    fol_r25_ps_cd)  RUNG=r25 NEAR=1 follow 3 100 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=true ;;
    fol_r25_cd)     RUNG=r25 NEAR=1 follow 3 100 "${CLS[@]}" "${CAM640[@]}" crossing_doubt=true "${PERFRAME[@]:0:4}" ;;
    gt_cam640_ps)   phase6 grass_trees mpfb 10 125 0 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=false ;;
    follow_cam640_ps) follow 5 180 "${CLS[@]}" "${CAM640[@]}" "${PERSEC[@]}" crossing_doubt=false ;;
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
  timeout --signal=TERM "$(limit_s "$s")" bash -c "$(declare -f phase6 follow place rung_of run_set); $(declare -p REPO BUILD N CLS CAM640 TUNED640 PI320 PERSEC PERFRAME COLOURID DRIFT TORSO ADOPT CLS35 ADOPT35); run_set $s" \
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
