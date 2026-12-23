// shirt_node: the owner's C++ node: MAVSDK link, controller, safety state machine and CSV log, driven by
//   source = sweep   a scripted target (phase 4)
//   source = udp     sightings over UDP, such as the target's true position (phase 5, tools/truth_bridge.py)
//   source = vision  camera frames, detector, tracker, identity check and lock-and-remember (phase 6,
//                    src/vision/pipeline.hpp); needs a build with OpenCV
//   source = route   no target: fly route_file (route.json) as position setpoints at a fixed height, facing along
//                    the route, with the same speed and yaw caps and hand-back rules (control/route.hpp; phase 10A)
//
//   shirt_node <config file> [key=value ...]
//
// Signals: Ctrl-C or SIGTERM stops cleanly and asks PX4 for Hold. SIGKILL or a stalled loop stops the setpoints
// without warning; PX4's offboard-loss failsafe (COM_OF_LOSS_T, COM_OBL_RC_ACT) must then take over.
//
// standby = true: tracking turns on and off with the pilot's Offboard switch. Selecting Offboard engages it (holding
// the height it was engaged at); selecting any other mode hands the aircraft back and the node waits again. A 3 s
// target loss also returns it to waiting (after asking PX4 for Hold, with on_lost_stop = hold).
#include <vector>
#include <deque>
#include <algorithm>
#include <atomic>
#include <fstream>
#include <chrono>
#include <cmath>
#include <csignal>
#include <cstdio>
#include <iostream>
#include <string>
#include <thread>

#include "config.hpp"
#include "log/system_stats.hpp"
#include "control/approach.hpp"
#include "control/carried_range.hpp"
#include "control/altitude_hold.hpp"
#include "control/controller.hpp"
#include "control/escape_climb.hpp"
#include "control/follow.hpp"
#include "control/find_again.hpp"
#include "control/first_look.hpp"
#include "control/lost_turn.hpp"
#include "control/pose_history.hpp"
#include "control/ground_flow_geom.hpp"
#include "control/route.hpp"
#include "control/target_geometry.hpp"
#include "control/shoulders.hpp"
#include "control/turned_round.hpp"
#include "control/walk_on.hpp"
#include "control/upright.hpp"
#include "link/px4_link.hpp"
#include "log/csv_log.hpp"
#include "safety/state_machine.hpp"
#include "target/sweep_source.hpp"
#include "target/udp_source.hpp"
#ifdef HAVE_VISION
#include "vision/pipeline.hpp"
#endif

namespace {
std::atomic<bool> g_stop_requested{false};
void on_signal(int) { g_stop_requested = true; }

using Clock = std::chrono::steady_clock;
double seconds_since(Clock::time_point t0) { return std::chrono::duration<double>(Clock::now() - t0).count(); }

void say(double t, const std::string& msg)
{
    std::printf("[%8.2f] %s\n", t, msg.c_str());
    std::fflush(stdout);
}
} // namespace

int main(int argc, char** argv)
{
    if (argc < 2) {
        std::cerr << "usage: shirt_node <config file> [key=value ...]\n";
        return 2;
    }
    Config cfg;
    try {
        cfg = Config::load(argv[1]);
        for (int i = 2; i < argc; ++i) {
            const std::string a = argv[i];
            const auto eq = a.find('=');
            if (eq == std::string::npos) {
                throw std::runtime_error("expected key=value, got " + a);
            }
            cfg.set(a.substr(0, eq), a.substr(eq + 1));
        }
    } catch (const std::exception& e) {
        std::cerr << e.what() << "\n";
        return 2;
    }
    std::signal(SIGINT, on_signal);
    std::signal(SIGTERM, on_signal);

    ControllerParams cp;
    cp.yaw_gain_deg_s = cfg.num("yaw_gain_deg_s", cp.yaw_gain_deg_s);
    cp.forward_gain_m_s = cfg.num("forward_gain_m_s", cp.forward_gain_m_s);
    cp.deadband_x = cfg.num("deadband_x", cp.deadband_x);
    cp.deadband_h = cfg.num("deadband_h", cp.deadband_h);
    cp.max_yaw_rate_deg_s = cfg.num("max_yaw_rate_deg_s", cp.max_yaw_rate_deg_s);
    cp.max_forward_m_s = cfg.num("max_forward_m_s", cp.max_forward_m_s);
    cp.max_backward_m_s = cfg.num("max_backward_m_s", cp.max_backward_m_s);
    cp.filter_tau_s = cfg.num("filter_tau_s", cp.filter_tau_s);
    cp.forward_enabled = cfg.flag("forward_enabled", cp.forward_enabled);
    cp.max_forward_accel_m_s2 = cfg.num("max_forward_accel_m_s2", cp.max_forward_accel_m_s2);
    cp.brake_filter_tau_s = cfg.num("brake_filter_tau_s", cp.brake_filter_tau_s);
    cp.max_unback_accel_m_s2 = cfg.num("max_unback_accel_m_s2", cp.max_unback_accel_m_s2);
    cp.max_brake_accel_m_s2 = cfg.num("max_brake_accel_m_s2", cp.max_brake_accel_m_s2);
    SafetyParams sp;
    sp.lost_coast_s = cfg.num("lost_coast_s", sp.lost_coast_s);
    sp.lost_stop_s = cfg.num("lost_stop_s", sp.lost_stop_s);
    sp.standby = cfg.flag("standby", sp.standby);
    sp.first_look_s = cfg.num("first_look_s", sp.first_look_s);
    sp.find_again_s = cfg.num("find_again_s", sp.find_again_s);
    const bool lost_asks_hold = cfg.str("on_lost_stop", "hold") == "hold";

    Controller controller(cp);
    // Turn correction (yaw) and slow follow (forward): both pair each frame with the drone's pose when it was taken.
    CameraModel cam;
    cam.width = cfg.num("image_width", cam.width);
    cam.height = cfg.num("image_height", cam.height);
    cam.fx = cfg.num("camera_fx", cam.fx);
    cam.fy = cfg.num("camera_fy", cam.fx);
    cam.cx = cfg.num("camera_cx", cam.width / 2.0);
    cam.cy = cfg.num("camera_cy", cam.height / 2.0);
    cam.mount_pitch_deg = cfg.num("camera_pitch_deg", cam.mount_pitch_deg);
    cam.above_body_m = cfg.num("camera_above_body_m", cam.above_body_m);
    cam.ahead_of_body_m = cfg.num("camera_ahead_of_body_m", cam.ahead_of_body_m);
    // The camera turned off the nose, clockwise + (ours looks a little left: negative; problem F14). The wearer is kept in the middle of
    // the picture, so the drone flies along the camera's axis, not the nose's: poses are kept as the camera sees them.
    const double camera_yaw_deg = cfg.num("camera_yaw_deg", 0.0);
    const double camera_delay_s = cfg.num("camera_delay_s", 0.0);
    const bool turn_correction = cfg.flag("turn_correction", true);
    // L8 (2026-12-10): the lens's tilt in the turn correction and the follow's bearing (false: the level-lens form)
    const bool yaw_tilt = cfg.flag("yaw_tilt", false);
    // F3 (2026-12-10): the target's own turn rate fed forward into the yaw rate: yaw_ff_gain x the rate of the
    // target's bearing in the world (the drone's yaw at the frame + the bearing in the picture), fitted over
    // yaw_ff_window_s; 0 turns it off
    const double yaw_ff_gain = cfg.num("yaw_ff_gain", 0.0);
    const double yaw_ff_window_s = cfg.num("yaw_ff_window_s", 0.5);
    std::deque<std::pair<double, double>> world_bearings;
    double yaw_ff = 0.0;
    const std::string forward_mode = cfg.str("forward_mode", "range");  // range | box
    if (forward_mode != "range" && forward_mode != "box") {
        std::cerr << "unknown forward_mode " << forward_mode << " (range | box)\n";
        return 2;
    }
    RangeParams rp;
    rp.person_height_m = cfg.num("person_height_m", rp.person_height_m);
    rp.max_disagree = cfg.num("range_max_disagree", rp.max_disagree);
    rp.feet_offset_m = cfg.num("range_feet_offset_m", rp.feet_offset_m);
    rp.head_above_min_m = cfg.num("range_head_above_min_m", rp.head_above_min_m);
    rp.cut_nearest = cfg.flag("range_cut_nearest", rp.cut_nearest);
    rp.cut_width_frac = cfg.num("range_cut_width_frac", rp.cut_width_frac);
    rp.far_height_from_m = cfg.num("range_far_height_from_m", rp.far_height_from_m);
    rp.far_height_to_m = cfg.num("range_far_height_to_m", rp.far_height_to_m);
    CutRangeLimit cut_limit(cfg.num("range_cut_rate_m_s", 0.0));  // 0 = off
    // The cut-off-feet rules only brake: the follow keeps the plain reading, and when the corrected one is this much nearer
    // the forward speed is kept to what stops short of that (0 = the rules' distance is the follow's own, as in round grid2)
    const double cut_brake_gap = cfg.num("range_cut_brake_gap_m", 0.0);
    RangeParams rp_plain = rp;
    rp_plain.cut_nearest = false;
    const bool learn_width = cfg.flag("range_learn_width", true);
    // Feet out of the picture: the distance carried on from where they were last seen, with the width (F18, control/carried_range.hpp)
    CarriedRangeParams crp;
    crp.on = cfg.flag("range_carry", crp.on);
    crp.accel_m_s2 = cfg.num("range_carry_accel_m_s2", crp.accel_m_s2);
    crp.width_share = cfg.num("range_carry_width_share", crp.width_share);
    crp.head_err_m = cfg.num("range_carry_head_err_m", crp.head_err_m);
    crp.slowing_s = cfg.num("range_carry_slowing_s", crp.slowing_s);
    crp.keep_coming = cfg.flag("range_carry_keep_coming", crp.keep_coming);
    crp.mistrust = cfg.num("range_carry_mistrust", crp.mistrust);
    CarriedRange carried(crp);
    // Slowing down in time and backing away from a wearer who comes (F20, control/approach.hpp)
    ApproachParams apr;
    apr.lead = cfg.num("approach_lead", apr.lead);
    apr.lead_out = cfg.num("approach_lead_out", apr.lead_out);
    apr.lead_from_m_s = cfg.num("approach_lead_from_m_s", apr.lead_from_m_s);
    apr.turn_wider = cfg.num("approach_turn_wider", apr.turn_wider);
    apr.turn_back_m_s = cfg.num("approach_turn_back_m_s", apr.turn_back_m_s);
    apr.turn_keep_s = cfg.num("approach_turn_keep_s", apr.turn_keep_s);
    double wearer_bearing_deg = 0.0, wearer_bearing_t = -1e9;  // where the wearer was last seen, clockwise from north
    // Feet out of the picture: they are nearer than the set distance, and the distance carried on may read long (walk14, flight 6: 2.2 m
    // read for 1.7, and the drone crept up to them again just before they turned and came). No speed towards them until the feet are back.
    const bool feet_before_approach = cfg.flag("approach_needs_feet", false);
    bool feet_now = true;
    double feet_gone_t = 0.0;
    const double feet_gone_s = cfg.num("approach_needs_feet_s", 0.5);  // braking tips the nose up and hides the feet for a moment
    const double under_within_m = cfg.num("lost_under_within_m", 0.0);
    const double approach_min_height = cfg.num("approach_min_height_m", 0.0);  // 0 = off
    const bool announce = cfg.flag("announce", false);  // a sound and a message: the Pi is ready, the wearer is seen (on the ground only)
    const bool video_always = cfg.flag("flight_video_always", false);  // bench only: film without the motors armed
    double announced_seen_t = -1e9;
    bool announced_ready = false;
    const bool up_by_width = cfg.flag("visual_height_up_by_width", false);
    apr.back_away = cfg.num("approach_back_away", apr.back_away);
    FollowParams fp;
    fp.standoff_m = cfg.num("follow_standoff_m", fp.standoff_m);
    fp.gain = cfg.num("follow_gain", fp.gain);
    fp.deadband_m = cfg.num("follow_deadband_m", fp.deadband_m);
    fp.feedforward = cfg.num("follow_feedforward", fp.feedforward);
    fp.window_s = cfg.num("follow_window_s", fp.window_s);
    LostTurnParams ltp;
    ltp.rate_deg_s = cfg.num("lost_turn_deg_s", ltp.rate_deg_s);
    ltp.max_turn_deg = cfg.num("lost_turn_max_deg", ltp.max_turn_deg);
    ltp.min_error = cfg.num("lost_turn_min_error", ltp.min_error);
    LostTurn lost_turn(ltp);
    // the slow look after a quick turn that did not find them goes on the same way (F20, walk15 flight 8); false: clockwise, as before
    const bool look_on_after_turn = cfg.flag("look_on_after_turn", false);
    // the slow look after a loss in the follow at this speed (0: first_look_deg_s, as before; walk15 flight 6)
    const double find_again_deg_s = cfg.num("find_again_deg_s", 0.0);
    FirstLookParams flp;
    flp.rate_deg_s = cfg.num("first_look_deg_s", flp.rate_deg_s);
    flp.max_turn_deg = cfg.num("first_look_max_deg", flp.max_turn_deg);
    FirstLook first_look(flp);
    FindAgainParams fap;
    fap.window_s = cfg.num("find_by_place_s", fap.window_s);
    fap.walk_m_s = cfg.num("find_by_place_walk_m_s", fap.walk_m_s);
    fap.look_s = cfg.num("find_look_s", fap.look_s);
    FindAgain find_again(fap);
    long cand_frame = -1;
    int cand_said = -1;
    bool cand_look = false;       // somebody is worth keeping in the picture
    double cand_x = 0.0;
    FirstApproach first_approach(cfg.num("first_approach_m_s", 0.0));
    // engage: hold the height the drone was at when Follow came on (until 2026-12-16); goal: hold_alt_m, once the picture has
    // shown the true height
    GoalHeight goal_height(cfg.str("engage_height", "engage") == "goal", cfg.num("hold_alt_m", 2.5));
    fp.max_age_s = cfg.num("follow_max_age_s", fp.max_age_s);      // must be longer than a picture's delay plus its period
    fp.gate_reset_s = cfg.num("follow_gate_reset_s", fp.gate_reset_s);
    fp.ff_fade_m = cfg.num("follow_ff_fade_m", fp.ff_fade_m);
    fp.ff_fade_start_m = cfg.num("follow_ff_fade_start_m", fp.ff_fade_start_m);
    fp.brake_floor_m = cfg.num("follow_brake_floor_m", fp.brake_floor_m);
    fp.catch_floor_m = cfg.num("follow_catch_floor_m", fp.catch_floor_m);
    fp.catch_extra_m_s = cfg.num("follow_catch_extra_m_s", fp.catch_extra_m_s);
    fp.brake_accel_m_s2 = cfg.num("follow_brake_accel_m_s2", fp.brake_accel_m_s2);
    fp.brake_react_s = cfg.num("follow_brake_react_s", fp.brake_react_s);
    fp.brake_closing = cfg.flag("follow_brake_closing", fp.brake_closing);
    fp.closing_to_m_s = cfg.num("follow_closing_to_m_s", fp.closing_to_m_s);
    fp.depart_hold_m_s = cfg.num("follow_depart_hold_m_s", fp.depart_hold_m_s);
    fp.depart_hold_min_m = cfg.num("follow_depart_hold_min_m", fp.depart_hold_min_m);
    fp.ff_rise_m_s = cfg.num("follow_ff_rise_m_s", fp.ff_rise_m_s);
    fp.ff_rise_window_s = cfg.num("follow_ff_rise_window_s", fp.ff_rise_window_s);
    fp.integral_gain = cfg.num("follow_integral_gain", fp.integral_gain);
    fp.integral_max_m_s = cfg.num("follow_integral_max_m_s", fp.integral_max_m_s);
    fp.fast_window_s = cfg.num("follow_fast_window_s", fp.fast_window_s);
    fp.fast_switch_m_s = cfg.num("follow_fast_switch_m_s", fp.fast_switch_m_s);
    fp.max_forward_m_s = cp.max_forward_m_s;
    fp.max_backward_m_s = cp.max_backward_m_s;
    Follow follow(fp);
    PoseHistory poses;
    std::atomic<double> gf_alt{-1.0};   // the node's corrected height, for ground-flow velocity (problem F9)
    std::atomic<double> gf_alt_tracking{-1.0}, gf_alt_tracking_t{-1.0};   // set by the follow loop while it runs
    std::atomic<bool> gf_stop{false};
    double gf_sent_t = -1.0;
    const bool gf_send = cfg.flag("gf_send_odometry", false);   // ODOMETRY to PX4 (fused with EKF2_EV_CTRL bit 2)
    const double gf_var = std::pow(cfg.num("gf_velocity_sd", 0.05), 2);
    std::ofstream gf_log;
    std::thread gf_thread;
    StateMachine safety(sp);
    SweepSource sweep(cfg.num("sweep_period_s", 12.0), cfg.num("sweep_amplitude", 0.4), cfg.str("dropouts", ""));
    const std::string source_kind = cfg.str("source", "sweep");
    ImageGeometry geom;
    geom.width = cfg.num("image_width", geom.width);
    geom.height = cfg.num("image_height", geom.height);
    geom.desired_box_fraction = cfg.num("box_height_target", geom.desired_box_fraction);
    UdpSource udp(static_cast<int>(cfg.num("udp_port", 15550)), cfg.num("udp_max_age_s", 0.3), geom);
    if (source_kind == "udp" && !udp.open()) {
        std::cerr << "cannot open UDP port " << cfg.num("udp_port", 15550) << "\n";
        return 1;
    }
    if (source_kind != "udp" && source_kind != "sweep" && source_kind != "vision" && source_kind != "route") {
        std::cerr << "unknown source " << source_kind << " (sweep | udp | vision | route)\n";
        return 2;
    }
    // Route mode: the route file, its height (route_height_m overrides it) and the same caps as tracking.
    const bool route_mode = source_kind == "route";
    Route route;
    if (route_mode) {
        const std::string err = Route::load(cfg.str("route_file", ""), route);
        if (!err.empty()) {
            std::cerr << "route: " << err << "\n";
            return 2;
        }
        route.set_height_m(cfg.num("route_height_m", route.height_m()));
        if (route.height_m() < 1.0) {
            std::cerr << "route: height " << route.height_m() << " m is below 1 m (set route_height_m)\n";
            return 2;
        }
        RouteParams rtp;
        rtp.speed_m_s = cfg.num("route_speed_m_s", rtp.speed_m_s);
        rtp.max_speed_m_s = cp.max_forward_m_s;
        rtp.max_yaw_rate_deg_s = cp.max_yaw_rate_deg_s;
        rtp.lead_max_m = cfg.num("route_lead_max_m", rtp.lead_max_m);
        rtp.arrive_m = cfg.num("route_arrive_m", rtp.arrive_m);
        route.set_params(rtp);
    }
#ifndef HAVE_VISION
    if (source_kind == "vision") {
        std::cerr << "this build has no vision pipeline (OpenCV not found)\n";
        return 2;
    }
#endif
    const bool hold_alt = cfg.flag("hold_altitude", true);
    // Bench only (SIM_PLAN phase 9, props off): also stream the zero setpoints that let Offboard be selected while the
    // drone is on the ground. Off by default, so the node never offers Offboard on the ground in flight setups.
    const bool bench_allow_ground = cfg.flag("bench_allow_ground", false);
    AltitudeParams ap;
    EscapeClimbParams ep;   // up, when the wearer comes at the drone (0 = off)
    ep.near_m = cfg.num("escape_near_m", ep.near_m);
    ep.lead_s = cfg.num("escape_lead_s", ep.lead_s);
    ep.climb_m = cfg.num("escape_climb_m", ep.climb_m);
    ep.speed_m_s = cfg.num("escape_speed_m_s", ep.speed_m_s);
    ep.clear_m = cfg.num("escape_clear_m", ep.clear_m);
    ep.wide_share = cfg.num("escape_wide_share", ep.wide_share);
    ep.stay_low = cfg.flag("escape_stay_low", false);
    ep.unseen_s = cfg.num("escape_unseen_s", ep.unseen_s);
    ep.own_brake_m_s2 = cfg.num("escape_own_brake_m_s2", ep.own_brake_m_s2);
    ep.unseen_climb_m = cfg.num("escape_unseen_climb_m", ep.unseen_climb_m);
    ep.carried_near_m = cfg.num("escape_carried_near_m", ep.carried_near_m);
    EscapeClimb escape(ep);
    TurnedRoundParams trp;   // the wearer turns round, told by their shoulders (F22)
    trp.back_m_s = cfg.num("turned_back_m_s", trp.back_m_s);
    trp.keep_s = cfg.num("turned_keep_s", trp.keep_s);
    trp.within_m = cfg.num("turned_within_m", trp.within_m);
    trp.climb_within_m = cfg.num("turned_climb_within_m", trp.climb_within_m);
    trp.side_m_s = cfg.num("turned_side_m_s", trp.side_m_s);
    trp.aside_m_s = cfg.num("turned_aside_m_s", trp.aside_m_s);
    trp.aside_s = cfg.num("turned_aside_s", trp.aside_s);
    trp.up_m = cfg.num("turned_up_m", trp.up_m);
    trp.up_s = cfg.num("turned_up_s", trp.up_s);
    trp.up_within_m = cfg.num("turned_up_within_m", trp.up_within_m);
    TurnedRound turned_round(trp);
    long turned_seq = -1;
    WalkOnParams wop;        // out of view they walk on (F22)
    wop.rate_deg_s = cfg.num("walk_on_deg_s", wop.rate_deg_s);
    wop.for_s = cfg.num("walk_on_s", wop.for_s);
    wop.stay_s = cfg.num("walk_on_stay_s", wop.stay_s);
    WalkOn walk_on(wop);
    const double stay_with_s = cfg.num("stay_with_s", 0.0);   // somebody in view and not ruled out is not turned away from for this long (find_again.hpp); 0 = off
    ap.target_m = cfg.num("hold_alt_m", cfg.num("takeoff_alt_m", ap.target_m));
    ap.gain = cfg.num("alt_gain", ap.gain);
    ap.max_speed = cfg.num("max_vertical_m_s", ap.max_speed);
    AltitudeHold altitude(ap);
    // Height from the picture (problem F4): the height hold and the feet-row range use PX4's height less the
    // difference the picture shows. sim_alt_*: a height error added to what the node reads from PX4, to test it
    // (simulation only; it starts when tracking engages and grows by the drift, up to the maximum).
    const bool visual_height = cfg.flag("visual_height", false);
    VisualHeightParams vhp;
    vhp.person_height_m = rp.person_height_m;
    vhp.tau_s = cfg.num("visual_height_tau_s", vhp.tau_s);
    VisualHeight seen_height(vhp);
    UprightParams upp;                        // "higher than believed" only from a wearer known to be upright (F21, low1)
    upp.on = cfg.flag("visual_height_upright", upp.on);
    upp.drop = cfg.num("upright_drop", upp.drop);
    upp.squat = cfg.num("upright_squat", upp.squat);
    upp.walk_m_s = cfg.num("upright_walk_m_s", upp.walk_m_s);
    upp.walk_s = cfg.num("upright_walk_s", upp.walk_s);
    upp.at_once = cfg.num("upright_at_once", upp.at_once);
    upp.wary_m = cfg.num("upright_wary_m", upp.wary_m);
    upp.wary_s = cfg.num("upright_wary_s", upp.wary_s);
    UprightWatch upright(upp);
    WaryHeight wary(upp);
    // Distance and height from the wearer's shoulders while they face the drone or have their back to it (control/shoulders.hpp)
    ShoulderParams shp;
    shp.on = visual_height && !cfg.str("shoulder_model", "").empty();
    shp.apart_frac = cfg.num("shoulder_apart_frac", shp.apart_frac);
    shp.feet_ahead_m = rp.feet_offset_m;
    const double shoulder_sure = cfg.num("shoulder_min_sure", 0.5);
    const double shoulder_facing = cfg.num("shoulder_facing", 0.65);   // wide over torso, below it: too far side-on
    const double shoulder_keep_s = cfg.num("shoulder_keep_s", 0.35);   // a distance stands this long, moved on with the drone
    const double shoulder_tau = cfg.num("shoulder_tau_s", 0.3);        // the height from them is smooth already
    const double box_tau = vhp.tau_s;
    shp.leave_again_s = cfg.num("shoulder_leave_again_s", shp.leave_again_s);
    shp.hidden_after_s = cfg.num("shoulder_hidden_after_s", shp.hidden_after_s);
    ShoulderHeight shoulder_height(shp);
    ShoulderDistance shoulder_distance(shp);
    long shoulder_seq = -1;
    double shoulder_t = -1e9, shoulder_dist = -1.0;
    Pose shoulder_pose;
    const double sim_alt_bias_m = cfg.num("sim_alt_bias_m", 0.0);
    const double sim_alt_drift_m_s = cfg.num("sim_alt_drift_m_s", 0.0);
    const double sim_alt_err_max_m = cfg.num("sim_alt_err_max_m", 1.0);
    double alt_err = 0.0;            // what the node's height reads over PX4's
    std::atomic<double> alt_err_shared{0.0};   // alt_err for the ground-flow thread
    int height_jumps = 0;            // the jumps of the height in use that the follow knows of
    double cam_height_pic = -1.0;    // the camera's height over the feet from the last whole box
    std::deque<double> widths;       // the person's width from frames with a good feet-row range
    if (route_mode) {
        altitude.set_target(route.height_m());  // the zero setpoints streamed before Offboard hold the route height
    }
    const double loop_hz = cfg.num("loop_hz", 20.0);
    const double run_s = cfg.num("run_s", 0.0);

    const auto t0 = Clock::now();
    CsvLog log;
    if (!log.open(cfg.str("log_dir", "/tmp/node_logs"))) {
        std::cerr << "cannot open log in " << cfg.str("log_dir", "/tmp/node_logs") << "\n";
        return 1;
    }
    say(0, "log " + log.path());
    // The Pi's own figures once a second (P12): run_*_system.csv beside the run log. Off unless system_log = true (the drone's settings).
    SystemStats sys_stats;
    std::ofstream sys_log;
    double sys_next_t = 0.0;
    if (cfg.flag("system_log", false)) {
        std::string sp_path = log.path();
        sp_path = sp_path.substr(0, sp_path.size() - 4) + "_system.csv";
        sys_log.open(sp_path);
        sys_log << "t_s,cpu_pct,core0_pct,core1_pct,core2_pct,core3_pct,temp_c,arm_mhz,throttled,under_voltage,hot,mem_avail_mb,chip_dnn_ms,chip_dsp_ms,camera_dropped\n";
        sys_stats.start();
        say(0, "system log " + sp_path);
    }
#ifdef HAVE_VISION
    VisionPipeline vision;
    if (source_kind == "vision") {
        const std::string err = vision.setup(cfg, [t0] { return seconds_since(t0); }, log.path(), sp.lost_stop_s);
        if (!err.empty()) {
            std::cerr << "vision: " << err << "\n";
            return 1;
        }
        vision.set_attitude_source([&poses](double t, double& yaw, double& pitch) {
            Pose p;
            if (!poses.at(t, p)) {
                return false;
            }
            yaw = p.yaw_deg;
            pitch = p.pitch_deg;
            return true;
        });
        if (vision.ground_flow_enabled()) {
            // Ground-flow velocity (problem F9): the attitude at the frame's time and the camera's height above the
            // ground, the node's corrected height (alt_used) plus the camera's mounting height (finding 123)
            const double mount = cfg.num("gf_height_offset_m", 0.24);
            gf_log.open(log.path().substr(0, log.path().size() - 4) + "_gf.csv");
            gf_log << "t_s,vn,ve,vd,span_s,points,rms_px,sent,height_m,px4_rel_alt_m\n";
            vision.set_ground_flow_source([&poses, &gf_alt, mount](double t, GfAttitude& att, double& h) {
                Pose p;
                const double alt = gf_alt.load();
                if (!poses.at(t, p) || !std::isfinite(alt) || alt <= 0.0) {  // NaN until PX4 has a home position
                    return false;
                }
                att = GfAttitude{p.yaw_deg, p.pitch_deg, p.roll_deg};
                h = alt + mount;
                return true;
            });
        }
        vision.start();
        say(seconds_since(t0), "vision: " + vision.describe());
    }
#endif

    Px4Link px4;
    const std::string url = cfg.str("connection", "udpin://0.0.0.0:14540");
    if (!px4.connect(url, cfg.str("component", "companion"), 20.0)) {
        return 1;
    }
    say(seconds_since(t0), "connected to PX4 on " + url + ", mode " + px4.flight_mode());
    auto sample_pose = [&](double t) {
        Pose p;
        p.t = t;
        if (px4.pose(p.north_m, p.east_m, p.down_m, p.yaw_deg, p.pitch_deg, &p.roll_deg)) {
            p.down_m -= alt_err;  // a simulated height error reaches everything that uses the pose's height
            poses.add(as_camera_sees(p, camera_yaw_deg));
        }
    };
    // The height the hold works with. With the height from the picture it must be the very one the picture is compared with, the
    // pose's: the autopilot's other height, over "home", differs from it by a fixed amount each flight (home is set at arming, the
    // barometer drifts), and correcting one by what was measured on the other left the drone 0.2 m too low or too high (wiki
    // finding 214, flights hand3).
    // The drone's own speed along the direction bearing_deg off its nose, from PX4's positions of the last 0.2 s.
    const auto own_speed = [&](double t, double bearing) {
        Pose a, b;
        if (!poses.at(t, b) || !poses.at(t - 0.2, a) || b.t - a.t < 0.05) {
            return 0.0;
        }
        const double w = (b.yaw_deg + bearing) * 3.14159265358979323846 / 180.0;
        return ((b.north_m - a.north_m) * std::cos(w) + (b.east_m - a.east_m) * std::sin(w)) / (b.t - a.t);
    };
    auto read_alt_m = [&] {
        Pose p;
        return visual_height && poses.latest(p) ? -p.down_m : px4.relative_alt_m() + alt_err;
    };
#ifdef HAVE_VISION
    struct GfJoin {
        std::atomic<bool>& stop;
        std::thread& th;
        ~GfJoin()
        {
            stop = true;
            if (th.joinable()) {
                th.join();
            }
        }
    } gf_join{gf_stop, gf_thread};
    if (source_kind == "vision") {
        if (vision.ground_flow_enabled()) {
            // Ground-flow velocity from take-off on, whatever the node's state (problem F9: with GPS fusion off PX4 needs it
            // before the follow starts): the height is the follow loop's corrected one while it runs, else PX4's
            // relative altitude; each new estimate goes to PX4 and to <run>_gf.csv.
            gf_thread = std::thread([&] {
                while (!gf_stop) {
                    std::this_thread::sleep_for(std::chrono::milliseconds(10));
                    const double now = seconds_since(t0);
                    {   // keep the pose history filled during take-off and the blocking moves too, with the same simulated
                        // height error as sample_pose (a history mixing two heights broke the picture-height correction:
                        // finding 131's high height came from this, 2026-12-11)
                        Pose p;
                        p.t = now;
                        if (px4.pose(p.north_m, p.east_m, p.down_m, p.yaw_deg, p.pitch_deg, &p.roll_deg)) {
                            p.down_m -= alt_err_shared.load();
                            poses.add(as_camera_sees(p, camera_yaw_deg));
                        }
                    }
                    gf_alt = (gf_alt_tracking_t >= 0.0 && now - gf_alt_tracking_t < 0.5) ? gf_alt_tracking.load()
                                                                                        : px4.relative_alt_m() + alt_err_shared.load();
                    const GroundFlowOut g = vision.ground_flow_latest();
                    if (!g.ok || g.t <= gf_sent_t) {
                        continue;
                    }
                    gf_sent_t = g.t;
                    Pose pg;
                    if (!poses.at(g.t, pg)) {
                        continue;
                    }
                    pg = as_camera_sees(pg, -camera_yaw_deg);  // back to the body's own axes
                    const Vec3 vb = gf_ned_to_body(Vec3{g.vn, g.ve, g.vd}, GfAttitude{pg.yaw_deg, pg.pitch_deg, pg.roll_deg});
                    const bool sent = gf_send && px4.send_vision_velocity(vb[0], vb[1], vb[2], gf_var);
                    gf_log << g.t << ',' << g.vn << ',' << g.ve << ',' << g.vd << ',' << g.span_s << ',' << g.points << ','
                           << g.rms_px << ',' << (sent ? 1 : 0) << ',' << g.height_m << ',' << px4.relative_alt_m() << '\n';
                }
            });
        }
    }
#endif

    // PX4's state arrives a moment after the connection; until then in_air() reads false. Without this wait the
    // simulation node sent arm and take-off to a drone already hovering from the last run (found 2026-12-08: 7 of
    // 24 start-up runs; PX4 stayed in the air, but each one switched modes needlessly).
    for (int i = 0; i < 60; ++i) {
        double n, e, d, y, p;
        if (px4.pose(n, e, d, y, p)) {
            break;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    // The landed state and the relative altitude come in other, slower messages and could still read "on the ground"
    // after this wait, so a local-position height above 1 m (the message waited for above) counts as flying too.
    auto flying = [&px4] {
        double n, e, d, y, p;
        return px4.in_air() || (px4.pose(n, e, d, y, p) && -d >= 1.0);
    };
    if (cfg.flag("auto_takeoff", false) && !flying()) {
        say(seconds_since(t0), "simulation: waiting for PX4 health checks");
        if (!px4.wait_ready(60.0)) {
            std::cerr << "PX4 not ready to arm\n";
            return 1;
        }
        const double alt = cfg.num("takeoff_alt_m", 2.5);
        say(seconds_since(t0), "simulation: arm and take off to " + std::to_string(alt) + " m");
        if (!px4.arm_and_takeoff(alt, 30.0)) {
            return 1;
        }
    }
    if (cfg.flag("start_at_home", false) && flying()) {
        // Simulation only: every test run starts over the take-off point facing the course, as a pilot would line up.
        // Route mode: facing along the first leg unless start_yaw_deg is given.
        const double yaw = cfg.num("start_yaw_deg", route_mode ? route.leg_heading_deg(0.0) : 90.0);
        say(seconds_since(t0), "simulation: flying back over the take-off point, facing " + std::to_string(yaw));
        if (!px4.goto_home(cfg.num("takeoff_alt_m", 2.5), yaw, 60.0)) {
            return 1;
        }
    }
    if (cfg.flag("start_offboard", false)) {
        if (!flying()) {
            std::cerr << "not in the air; refusing to start Offboard\n";
            return 1;
        }
#ifdef HAVE_VISION
        // Simulation: request Offboard only once the vision pipeline has locked on and sees the target, as a pilot
        // would switch only with the target in view. Otherwise a fresh node goes from Offboard straight into the
        // lost-target timers while it is still gathering evidence.
        if (source_kind == "vision" && cfg.flag("offboard_needs_lock", true)) {
            const double wait_s = cfg.num("lock_wait_s", 30.0);
            // Not with the target at the edge of the picture: it would walk out of view before Offboard is active
            // (found 2026-12-06: runs that began with the drone still turned away from the last run's target).
            const double band = cfg.num("offboard_lock_band", 0.4);
            // Nor with the person cut off by the top or bottom of the picture (found 2026-12-08 in the follow world:
            // a run began as the target walked past 6 m below the hovering drone, and it left the view in 1 s).
            const double img_h = cfg.num("image_height", 960.0);
            // F8 (2026-12-10): with forward motion on, engage only with the person inside follow_engage_max_m (0: any
            // distance). A person 35 m off gives a range that jumps from frame to frame and the lock is doubted away.
            const double engage_max = cfg.num("follow_engage_max_m", 0.0);
            auto near_enough = [&](const VisionOut& v) {
                if (engage_max <= 0.0 || !cp.forward_enabled) {
                    return true;
                }
                Pose p;
                if (!poses.latest(p)) {
                    return false;
                }
                const RangeEstimate r = estimate_range(v.box.x1, v.box.y1, v.box.x2, v.box.y2, -p.down_m + cam.above_body_m,
                                                       p.pitch_deg, cam, rp);
                return r.range_m > 0.0 && r.range_m <= engage_max;
            };
            auto engage_ok = [&](const VisionOut& v) {
                return v.locked && v.s.seen && std::fabs(v.s.error_x) <= band && v.box.y1 > 3.0 &&
                       v.box.y2 < img_h - 3.0 && near_enough(v);
            };
            say(seconds_since(t0), "waiting for the vision lock before requesting Offboard");
            const double w0 = seconds_since(t0);
            while (!g_stop_requested && seconds_since(t0) - w0 < wait_s) {
                sample_pose(seconds_since(t0));
                const VisionOut vo = vision.latest(seconds_since(t0));
                if (engage_ok(vo)) {
                    break;
                }
                std::this_thread::sleep_for(std::chrono::milliseconds(50));
            }
            const VisionOut vo = vision.latest(seconds_since(t0));
            if (!engage_ok(vo)) {
                std::cerr << "no vision lock within " << wait_s << " s; not starting Offboard\n";
                return 1;
            }
            say(seconds_since(t0), "locked on track " + std::to_string(vo.track_id));
        }
#endif
        say(seconds_since(t0), "requesting Offboard");
        if (!px4.start_offboard()) {
            return 1;
        }
    } else {
        say(seconds_since(t0), "waiting for the pilot to switch to Offboard");
    }
    if (sp.standby) {
        say(seconds_since(t0), "standby on: Offboard engages tracking, any other mode hands back");
    }

    const auto period = std::chrono::duration<double>(1.0 / loop_hz);
    auto next = Clock::now();
    double last_t = seconds_since(t0);
    double track_t0 = -1.0;
    State prev = State::Idle;
    bool requested_hold = false;
    long last_frame = -1;
    long last_track = -1;
    RangeEstimate last_range;

    while (true) {
        next += std::chrono::duration_cast<Clock::duration>(period);
        const double t = seconds_since(t0);
        const double dt = t - last_t;
        last_t = t;
        sample_pose(t);

        if (g_stop_requested) {
            say(t, "stop requested: asking PX4 for Hold");
            if (safety.sends_setpoints()) {
                px4.stop_offboard();
            }
            requested_hold = true;
            break;
        }
        if (run_s > 0 && track_t0 >= 0 && t - track_t0 >= run_s) {
            say(t, "run time reached: asking PX4 for Hold");
            px4.stop_offboard();
            requested_hold = true;
            break;
        }

        const bool offboard = px4.offboard_active();
        if (offboard && track_t0 < 0) {
            track_t0 = t;
            say(t, "Offboard active");
#ifdef HAVE_VISION
            vision.set_track_start(t);
#endif
        }
        Sighting s;
#ifdef HAVE_VISION
        VisionOut vo;
        if (source_kind == "vision") {
            vo = vision.latest(t);
            s = vo.s;
        }
#endif
        if (source_kind == "udp") {
            udp.poll(t);
            s = udp.latest(t);
        } else if (source_kind == "sweep" && track_t0 >= 0) {
            s = sweep.at(t - track_t0);
        } else if (route_mode) {
            s.seen = true;  // no target to lose: only the pilot's mode switch and the link end a route
        }
        const State st = safety.update(t, s.seen, offboard, px4.link_ok());
        const bool was_active = prev == State::Tracking || prev == State::Lost || prev == State::Holding;
        if (st != prev) {
            const bool dropped = st == State::Stopped || (was_active && st == State::Idle);
            say(t, std::string("state ") + to_string(prev) + " -> " + to_string(st) +
                       (dropped ? " (" + safety.reason() + ")" : ""));
        }
        if (prev == State::Idle && safety.sends_setpoints()) {
            say(t, "tracking engaged (" + std::to_string(safety.engagements()) + ")");
            {   // seen on the ground or in the climb, and just gone out of the picture: look to that side first
                Pose p;
                const bool known = t - wearer_bearing_t < 15.0 && poses.latest(p);
                first_look.engaged(known ? std::remainder(wearer_bearing_deg - p.yaw_deg, 360.0) : 0.0);
            }
            find_again.reset();
            goal_height.engaged();
            first_approach.engaged();
            Pose pe;
            if (route_mode && poses.latest(pe)) {
                route.engage(pe.north_m, pe.east_m, pe.yaw_deg - camera_yaw_deg);
                say(t, "route engaged at " + std::to_string(route.progress()) + " of " + std::to_string(route.length()) +
                           " m, height " + std::to_string(route.height_m()) + " m");
            }
            if (sp.standby && hold_alt && !route_mode) {
                altitude.set_target(read_alt_m());
                say(t, "holding " + std::to_string(altitude.target()) + " m");
            }
        }
        if (was_active && st == State::Idle) {
            // Standby: hand the aircraft back. After a target loss, ask for Hold if configured; after the pilot's
            // own mode change, send no mode request so their choice stands.
            if (safety.dropped_for_target_loss() && lost_asks_hold) {
                say(t, "standby: asking PX4 for Hold; select Offboard again to re-engage");
                px4.stop_offboard();
            } else {
                say(t, "standby: setpoints stopped, PX4 keeps the pilot's mode; select Offboard again to re-engage");
                px4.release();
            }
        }
        prev = st;
        if (track_t0 >= 0.0 && (sim_alt_bias_m != 0.0 || sim_alt_drift_m_s != 0.0)) {
            alt_err = std::clamp(sim_alt_bias_m + sim_alt_drift_m_s * (t - track_t0), -sim_alt_err_max_m, sim_alt_err_max_m);
            alt_err_shared = alt_err;
        }

        // Turn correction and slow follow. Vision only: its frames carry their arrival time on the node's clock.
        double ex = s.error_x;
        FollowOut fo;
        Pose pnow;
        const bool have_now = poses.latest(pnow);
#ifdef HAVE_VISION
        if (source_kind == "vision" && vo.s.seen && !vo.held) {
            Pose pcap;
            const double tc = vo.capture_s - camera_delay_s;
            const bool have_cap = have_now && poses.at(tc, pcap);
            if (turn_correction && have_cap) {
                // Where the target is now in the picture, after the turn the drone made since the frame was taken.
                ex = yaw_tilt ? turn_corrected_error_x(s.error_x, pnow.yaw_deg - pcap.yaw_deg, cam, vo.box.cy(), pcap.pitch_deg)
                              : turn_corrected_error_x(s.error_x, pnow.yaw_deg - pcap.yaw_deg, cam);
            }
            if (vo.track_id != last_track) {
                follow.reset();  // a different track: its positions are not the old one's
                cut_limit.reset();
                carried.reset();
                last_track = vo.track_id;
            }
            if (vo.seq != last_frame && have_cap) {
                last_frame = vo.seq;
                const double cam_h_read = -pcap.down_m + cam.above_body_m;  // as the autopilot (and any test error) has it
                if (const ShoulderPoints& q = vo.shoulders; turned_round.on() && q.ok && q.seq != turned_seq && q.track_id == vo.track_id) {
                    turned_seq = q.seq;
                    turned_round.see(q.capture_s, q.u1, q.u2, q.sure, q.wide_over_torso);
                }
                if (const ShoulderPoints& q = vo.shoulders; shp.on && q.ok && q.seq != shoulder_seq && q.track_id == vo.track_id) {
                    shoulder_seq = q.seq;
                    Pose ps;
                    const double ts = q.capture_s - camera_delay_s;
                    const auto in = [&](double u, double v) { return u > rp.edge_px && u < cam.width - rp.edge_px && v > rp.edge_px && v < cam.height - rp.edge_px; };
                    if (q.sure >= shoulder_sure && q.wide_over_torso >= shoulder_facing && in(q.u1, q.v1) && in(q.u2, q.v2) && seen_height.settled() && poses.at(ts, ps)) {
                        const ShoulderFix fix = shoulder_fix(q.u1, q.v1, q.u2, q.v2, ps.pitch_deg, cam, rp.person_height_m, shp);
                        const double read = -ps.down_m + cam.above_body_m;
                        double believed = -1.0;
                        if (fix.ok) {
                            const bool cut = q.box.y2 >= cam.height - rp.edge_px;
                            const double edge = cut ? ground_range_m(cam.height, read - seen_height.bias_m(), ps.pitch_deg, cam) : -1.0;
                            const double sx = (0.5 * (q.u1 + q.u2) - cam.width / 2.0) / (cam.width / 2.0), sy = 0.5 * (q.v1 + q.v2);
                            const double a = (ps.yaw_deg + (yaw_tilt ? bearing_deg(sx, cam, sy, ps.pitch_deg) : bearing_deg(sx, cam))) * 3.14159265358979323846 / 180.0;
                            believed = shoulder_distance.take(ts, fix.dist_m, edge > 0.0 ? edge + rp.feet_offset_m : -1.0,
                                                              (ps.north_m - shoulder_pose.north_m) * std::cos(a) + (ps.east_m - shoulder_pose.east_m) * std::sin(a));
                        }
                        if (believed > 0.0 && !shoulder_distance.as_measured()) {
                            shoulder_t = ts;
                            shoulder_dist = believed;
                            shoulder_pose = ps;
                        } else if (believed > 0.0) {
                            const double h = shoulder_height.update(ts, shoulder_heights(fix, q.box.y2 < cam.height - rp.edge_px ? q.box.y2 : -1.0, ps.pitch_deg, cam,
                                                                                        rp.person_height_m, shp), read, read - seen_height.bias_m());
                            if (h > 0.0) {
                                seen_height.set_tau(shoulder_tau);
                                seen_height.update(ts, read, h, true, true);
                                seen_height.set_tau(box_tau);
                                cam_height_pic = h;
                            }
                            shoulder_t = ts;
                            shoulder_dist = believed;
                            shoulder_pose = ps;
                        }
                    }
                }
                const bool by_shoulders = shp.on && tc - shoulder_t <= shoulder_keep_s;
                const double cam_h = cam_h_read - (visual_height ? seen_height.bias_m() : 0.0);
                last_range = estimate_range(vo.box.x1, vo.box.y1, vo.box.x2, vo.box.y2, cam_h, pcap.pitch_deg, cam, rp);
                // A whole box gives the camera's height over the feet from the picture alone.
                const bool whole = vo.box.y1 > rp.edge_px && vo.box.y2 < cam.height - rp.edge_px &&
                                   vo.box.x1 > rp.edge_px && vo.box.x2 < cam.width - rp.edge_px;
                if (whole && !by_shoulders) {
                    const double h_pic = VisualHeight::camera_height_m(vo.box.y1, vo.box.y2, rp.person_height_m,
                                                                       pcap.pitch_deg, cam);
                    if (h_pic > 0.0) {
                        cam_height_pic = h_pic;
                        if (visual_height && shp.on && seen_height.settled() && tc - shoulder_t < 5.0) {
                            // side-on since a moment: their whole box only as far as it fits what the shoulders gave
                            if (believable_standing(h_pic, cam_h, shp)) {
                                seen_height.update(tc, cam_h_read, h_pic, true, true);
                            }
                        } else if (visual_height) {
                            // their width, learned while all was well, gives the distance on its own: does it fit the height the picture gives?
                            const double tall = height_range_m(vo.box.y1, vo.box.y2, rp.person_height_m, pcap.pitch_deg, cam);
                            const double wide = rp.person_width_m > 0.0 ? width_range_m(vo.box.x2 - vo.box.x1, rp.person_width_m, h_pic, pcap.pitch_deg, cam,
                                                                                        rp.body_mid_frac * rp.person_height_m) : -1.0;
                            if (upp.on && last_range.ground_m > 0.0) {
                                const double at = (pcap.yaw_deg + bearing_deg(s.error_x, cam, vo.box.y2, pcap.pitch_deg)) * 3.14159265358979323846 / 180.0;
                                const double by_width = rp.person_width_m > 0.0 ? width_range_m(vo.box.x2 - vo.box.x1, rp.person_width_m, cam_h, pcap.pitch_deg, cam,
                                                                                                rp.body_mid_frac * rp.person_height_m) : -1.0;
                                const double g = last_range.ground_m, near_m = by_width > 0.0 ? std::min(g, by_width) : g;
                                upright.update(tc, cam_h_read, h_pic, seen_height.bias_m(), pcap.north_m + g * std::cos(at), pcap.east_m + g * std::sin(at),
                                               pcap.north_m + near_m * std::cos(at), pcap.east_m + near_m * std::sin(at),
                                               tall > 0.0 && wide > 0.0 ? wide / tall : 0.0, (vo.box.y2 - vo.box.y1) / std::max(1.0, vo.box.x2 - vo.box.x1));
                                if (upright.just_lost()) {
                                    seen_height.not_below(upright.bias_floor());
                                    wary.lost(t);
                                    say(t, "the wearer lost height at once: the drone does not come down for it");
                                }
                            }
                            if (upright.lower_m() > 0.0) {
                                seen_height.not_below(seen_height.bias_m() + upright.lower_m());
                            }
                            seen_height.update(tc, cam_h_read, h_pic, up_by_width && tall > 0.0 && wide > 0.0 && std::fabs(wide - tall) <= 0.2 * tall,
                                               upright.upright());
                        }
                    }
                }
                // Crouching, or their legs hidden behind something whose edge passes for their feet: the nearer of that and what their width says.
                const bool not_upright = upp.on && !by_shoulders && !upright.upright();
                if (upp.on && last_range.ground_m > 0.0 && rp.person_width_m > 0.0 && vo.box.y2 < cam.height - rp.edge_px && vo.box.x1 > rp.edge_px &&
                    vo.box.x2 < cam.width - rp.edge_px) {
                    const double by_width = width_range_m(vo.box.x2 - vo.box.x1, rp.person_width_m, cam_h, pcap.pitch_deg, cam, rp.body_mid_frac * rp.person_height_m);
                    const double by_feet = last_range.ground_m + rp.feet_offset_m;
                    const double d = not_upright ? distance_not_upright(by_feet, last_range.height_m, by_width, last_range.source != "disagree")
                                     : far_nearer_by_width(by_feet, by_width, upp.at_once) ? by_width : -1.0;
                    if (d > 0.0) {
                        last_range.range_m = d;
                        last_range.source = "width";
                    }
                }
                if (by_shoulders) {
                    // the drone has moved since that picture
                    const double a = (pcap.yaw_deg + (yaw_tilt ? bearing_deg(s.error_x, cam, vo.box.cy(), pcap.pitch_deg) : bearing_deg(s.error_x, cam))) * 3.14159265358979323846 / 180.0;
                    const double on = (pcap.north_m - shoulder_pose.north_m) * std::cos(a) + (pcap.east_m - shoulder_pose.east_m) * std::sin(a);
                    last_range.range_m = std::max(0.3, shoulder_dist - on);
                    last_range.source = "shoulders";
                }
                else if (shp.on && shoulder_dist > 0.0 && vo.box.y2 < cam.height - rp.edge_px) {
                    const bool hidden = shoulder_height.way() == ShoulderHeight::Way::Kept;
                    const double a = (pcap.yaw_deg + (yaw_tilt ? bearing_deg(s.error_x, cam, vo.box.cy(), pcap.pitch_deg) : bearing_deg(s.error_x, cam))) * 3.14159265358979323846 / 180.0;
                    const double on = (pcap.north_m - shoulder_pose.north_m) * std::cos(a) + (pcap.east_m - shoulder_pose.east_m) * std::sin(a);
                    const bool sides = vo.box.x1 > rp.edge_px && vo.box.x2 < cam.width - rp.edge_px;
                    const double wide = sides && rp.person_width_m > 0.0 ? width_range_m(vo.box.x2 - vo.box.x1, rp.person_width_m, cam_h, pcap.pitch_deg, cam, rp.body_mid_frac * rp.person_height_m) : -1.0;
                    const double box = last_range.range_m, d = without_shoulders(tc - shoulder_t, hidden, shoulder_dist - on, wide, box, shp);
                    if (d > 0.0 && d != box) {
                        last_range.range_m = d;
                        last_range.source = "width";    // not "ground": no new width is learned from it, and no jump of it doubts the lock
                    }
                }
                // The person's width, while the feet-row range is good: the range when the frame later cuts them.
                if (learn_width && !not_upright && (last_range.source == "ground" || (by_shoulders && vo.box.x1 > rp.edge_px && vo.box.x2 < cam.width - rp.edge_px))) {
                    // from the feet's row itself, not the box height's range that takes over far off (range_far_height_*)
                    widths.push_back(width_from_range_m(vo.box.x2 - vo.box.x1, by_shoulders ? last_range.range_m : last_range.ground_m + rp.feet_offset_m, cam_h, pcap.pitch_deg,
                                                        cam, rp.body_mid_frac * rp.person_height_m));
                    if (widths.size() > 90) {
                        widths.pop_front();
                    }
                    if (widths.size() >= 20) {
                        std::vector<double> w(widths.begin(), widths.end());
                        std::nth_element(w.begin(), w.begin() + w.size() / 2, w.end());
                        rp.person_width_m = w[w.size() / 2];
                    }
                }
                // A position no walking person could reach from the last ones: the track has probably slid onto
                // someone else. Left out of the follow, and the lock is told to doubt the track.
                const double brg = yaw_tilt ? bearing_deg(s.error_x, cam, vo.box.cy(), pcap.pitch_deg) : bearing_deg(s.error_x, cam);
                wearer_bearing_deg = pcap.yaw_deg + brg;
                wearer_bearing_t = t;
                if (yaw_ff_gain > 0.0) {
                    world_bearings.emplace_back(tc, pcap.yaw_deg + brg);
                    while (!world_bearings.empty() && tc - world_bearings.front().first > yaw_ff_window_s) {
                        world_bearings.pop_front();
                    }
                    yaw_ff = 0.0;
                    if (world_bearings.size() >= 3 && world_bearings.back().first - world_bearings.front().first > 0.6 * yaw_ff_window_s) {
                        double st = 0, sb = 0, stt = 0, stb = 0;
                        const double t0w = world_bearings.front().first, b0w = world_bearings.front().second;
                        for (const auto& [tt, bb] : world_bearings) {
                            double db = bb - b0w;
                            while (db > 180.0) db -= 360.0;
                            while (db < -180.0) db += 360.0;
                            st += tt - t0w; sb += db; stt += (tt - t0w) * (tt - t0w); stb += (tt - t0w) * db;
                        }
                        const double n = static_cast<double>(world_bearings.size());
                        const double den = n * stt - st * st;
                        if (den > 1e-9) {
                            yaw_ff = yaw_ff_gain * (n * stb - st * sb) / den;
                        }
                    }
                }
                if (crp.on) {
                    const bool cut = vo.box.y2 >= cam.height - rp.edge_px;
                    if (cut && feet_now) {
                        feet_gone_t = tc;
                    }
                    feet_now = !cut;
                    const bool from_feet = by_shoulders || last_range.source == "ground" || last_range.source == "ground_only" || (!cut && last_range.source == "width");
                    const bool sides = vo.box.x1 > rp.edge_px && vo.box.x2 < cam.width - rp.edge_px;
                    if (cut || from_feet) {
                        const double wide = (cut || crp.mistrust > 0.0) && sides ? width_range_m(vo.box.x2 - vo.box.x1, rp.person_width_m, cam_h, pcap.pitch_deg, cam,
                                                                         rp.body_mid_frac * rp.person_height_m) : -1.0;
                        const double drop = cam_h - rp.person_height_m;
                        // Crouching, their head is lower than a standing one's and reads far too near: the drone climbed from them (low7 flight 4)
                        const double head = cut && !not_upright && vo.box.y1 > rp.edge_px && drop > 0.15 ? ground_range_m(vo.box.y1, drop, pcap.pitch_deg, cam, 2.0) : -1.0;
                        const double edge = cut ? ground_range_m(cam.height, cam_h, pcap.pitch_deg, cam) : -1.0;
                        const double r = carried.update(tc, from_feet ? last_range.range_m : -1.0, wide, edge, pcap.yaw_deg + brg, pcap.north_m, pcap.east_m, head, drop);
                        if (cut && r > 0.0 && !by_shoulders) {
                            last_range.range_m = r;
                            last_range.source = "carried";
                        }
                    }
                }
                if (last_range.range_m > 0.0) {
                    const bool feet_cut = vo.box.y2 >= cam.height - rp.edge_px && !by_shoulders;
                    const double careful = cut_limit.limit(tc, last_range.range_m, feet_cut, pcap.yaw_deg + brg, pcap.north_m, pcap.east_m);
                    if (cut_brake_gap <= 0.0) {
                        last_range.range_m = careful;
                    } else if (feet_cut) {
                        rp_plain.person_width_m = rp.person_width_m;
                        last_range = estimate_range(vo.box.x1, vo.box.y1, vo.box.x2, vo.box.y2, cam_h, pcap.pitch_deg, cam, rp_plain);
                        if (last_range.range_m - careful > cut_brake_gap) {
                            follow.maybe_nearer(tc, careful + cam.ahead_of_body_m, brg, pcap);
                        }
                    }
                }
                // The follow works from PX4's position; the range was measured from the lens, ahead of it.
                const double range_body = last_range.range_m > 0.0 ? last_range.range_m + cam.ahead_of_body_m : last_range.range_m;
                if (visual_height && seen_height.jumps() != height_jumps) {
                    // the height just jumped, and this distance with it: no speed of the wearer may come out of that
                    height_jumps = seen_height.jumps();
                    follow.reset();
                    cut_limit.reset();
                    carried.reset();
                }
                escape.width(tc, vo.box.x1 > rp.edge_px && vo.box.x2 < cam.width - rp.edge_px ? vo.box.x2 - vo.box.x1 : -1.0);
                escape.measure(tc, range_body, last_range.source + (height_jumps ? "#" + std::to_string(height_jumps) : ""), own_speed(tc, brg));
                if (!follow.measure(tc, range_body, brg, pcap) &&
                    last_range.source == "ground") {
                    vision.doubt_lock(vo.track_id);
                    last_range.source = "jump";
                }
                if (range_body > 0.0 && vo.evidence > 0.0) {
                    const double a = (pcap.yaw_deg + brg) * 3.14159265358979323846 / 180.0;
                    find_again.seen(tc, pcap.north_m + range_body * std::cos(a), pcap.east_m + range_body * std::sin(a));
                    walk_on.seen(tc, pcap.north_m + range_body * std::cos(a), pcap.east_m + range_body * std::sin(a));
                }
            }
        }
        // The wearer is out of view and somebody is there whose top tells nothing: them, by where they are?
        if (source_kind == "vision" && !vo.s.seen && (vo.cand_id >= 0 || vo.look_id >= 0) && fap.window_s > 0.0) {
            Pose pcap;
            const double tc = vo.capture_s - camera_delay_s;
            if (vo.seq != cand_frame && poses.at(tc, pcap)) {
                cand_frame = vo.seq;
                cand_x = (vo.cand_box.cx() - cam.width / 2.0) / (cam.width / 2.0);
                const double cam_h = -pcap.down_m + cam.above_body_m - (visual_height ? seen_height.bias_m() : 0.0);
                const RangeEstimate re = estimate_range(vo.cand_box.x1, vo.cand_box.y1, vo.cand_box.x2, vo.cand_box.y2, cam_h, pcap.pitch_deg, cam, rp);
                const double brg = yaw_tilt ? bearing_deg(cand_x, cam, vo.cand_box.cy(), pcap.pitch_deg) : bearing_deg(cand_x, cam);
                const double a = (pcap.yaw_deg + brg) * 3.14159265358979323846 / 180.0, r = re.range_m + cam.ahead_of_body_m;
                if (vo.cand_id >= 0 && re.range_m > 0.0 && find_again.can_be(tc, pcap.north_m + r * std::cos(a), pcap.east_m + r * std::sin(a), r)) {
                    vision.adopt(vo.cand_id);
                    if (vo.cand_id != cand_said)
                        say(t, "nobody else it could be, and near where they were: taken for the wearer");
                    cand_said = vo.cand_id;
                }
                cand_look = find_again.worth_a_look(t, vo.cand_id >= 0 ? vo.cand_id : vo.look_id);
            }
        } else {
            cand_look = false;
        }
#endif
        if (cp.forward_enabled && forward_mode == "range" && have_now && !vo.held) {
            fo = follow.command(t, pnow, ex, escape.closing());  // no recent range: 0; held (L3): turn only
            if (fo.active) {
                fo.forward_m_s = first_approach.limit(fo.forward_m_s, fo.range_now_m, fp.standoff_m, fo.target_along_m_s);
                if (apr.turn_wider > 0.0 && fo.range_now_m < apr.turn_within_m && carried.turning(t - camera_delay_s, apr.turn_wider, apr.turn_keep_s)) {
                    fo.forward_m_s = std::min(fo.forward_m_s, -apr.turn_back_m_s);
                }
                fo.forward_m_s = back_away(apr, fo.forward_m_s, escape.theirs(), fo.range_now_m, fp.standoff_m, fp.gain);
                fo.forward_m_s = turned_round.limit(t, fo.forward_m_s, fo.range_now_m);
            }
        }

        // "Under the drone" for the turn after a loss: the climb is on and they were last read near. Farther, the climb may have been for a
        // turn-round (walk14, flight 9: 2.1 m in front, it turned 330 degrees away from them, 13 s lost). 0 = whenever it climbed, as before.
        const bool under_now = escape.active() && (under_within_m <= 0.0 || (last_range.range_m > 0.0 && last_range.range_m < under_within_m));
#ifdef HAVE_VISION
        const bool vo_maybe = source_kind == "vision" && vo.maybe;
#else
        const bool vo_maybe = false;
#endif
        auto search_turn = [&]() {
            double on = 0.0;
#ifdef HAVE_VISION
            if (source_kind == "vision" && !cand_look && find_again.stay_with(t, vo.there_id, stay_with_s)) {
                return std::clamp(40.0 * vo.there_x, -45.0, 45.0);
            }
#endif
            if (!cand_look && !vo_maybe && !first_look.looking() && have_now && walk_on.turn(t, pnow.north_m, pnow.east_m, pnow.yaw_deg, on)) {
                return on;
            }
            // Lost, and the quick turn after them has not found them: look slowly right round, as after the take-off, and come up to them
            // gently again (walking wearer, 2026-12-16)
            if (sp.find_again_s > 0.0 && st == State::Holding && !first_look.looking() && lost_turn.done(under_now)) {
                first_look.engaged(walk_on.way() != 0.0 ? walk_on.way() : look_on_after_turn ? lost_turn.side() : 0.0, find_again_deg_s);
                first_approach.engaged();
                say(t, "not found yet: looking round for them");
            }
            if (cand_look) {
                return std::clamp(30.0 * cand_x, -30.0, 30.0);
            }
            if (first_look.looking()) {
#ifdef HAVE_VISION
                if (source_kind == "vision" && vo.maybe) {
                    return first_look.towards(vo.maybe_x);
                }
#endif
                return first_look.rate(dt);
            }
#ifdef HAVE_VISION
            if (source_kind == "vision" && vo.maybe) {
                return lost_turn.towards(vo.maybe_x);
            }
#endif
            return lost_turn.rate(dt, under_now);
        };
        const double search_most = std::max(cp.max_yaw_rate_deg_s, walk_on.most_deg_s());
        Command cmd;
        if (st == State::Tracking) {
            const double fwd = fo.forward_m_s;
            cmd = controller.update(ex, s.error_h, dt, forward_mode == "range" ? &fwd : nullptr);
            if (fo.active) {
                cmd.forward_m_s = lag_lead(apr, cmd.forward_m_s, own_speed(t, 0.0), cp.max_backward_m_s);
            }
            if (feet_before_approach && !feet_now && t - camera_delay_s - feet_gone_t >= feet_gone_s) {
                cmd.forward_m_s = std::min(0.0, cmd.forward_m_s);
            }
            cmd.forward_m_s = not_while_low(cmd.forward_m_s, approach_min_height, !visual_height || seen_height.settled(),
                                            read_alt_m() - (visual_height ? seen_height.bias_m() : 0.0));
            lost_turn.seen(ex);
            if (first_look.looking()) {
                say(t, "seen after " + std::to_string(static_cast<int>(first_look.turned_deg())) + " degrees of looking round");
            }
            first_look.seen();
            if (yaw_ff_gain > 0.0) {
                cmd.yaw_rate_deg_s = std::clamp(cmd.yaw_rate_deg_s + yaw_ff, -cp.max_yaw_rate_deg_s, cp.max_yaw_rate_deg_s);
            }
        } else if (st == State::Lost) {
#ifdef HAVE_VISION
            // The lock was given up (the person turned out not to be the wearer): the side they were on is the wrong side to
            // turn to. Once this turned the drone away from the wearer, round cutreg, 2026-12-12.
            if (source_kind == "vision" && !vo.locked) {
                lost_turn.reset();
            }
#endif
            const double k = safety.coast_scale(t);
            cmd.yaw_rate_deg_s = controller.last().yaw_rate_deg_s * k;
            cmd.forward_m_s = controller.last().forward_m_s * k;
            if (const double turn = search_turn(); turn != 0.0) {
                cmd.yaw_rate_deg_s = std::clamp(turn, -search_most, search_most);
            }
        } else {
            controller.reset();
#ifdef HAVE_VISION
            if (source_kind == "vision" && !vo.locked) {
                lost_turn.reset();
            }
#endif
            if (st == State::Holding) {
                cmd.yaw_rate_deg_s = std::clamp(search_turn(), -search_most, search_most);
            } else {
                lost_turn.reset();
            }
        }

#ifdef HAVE_VISION
        if (announce && source_kind == "vision" && st == State::Idle && !px4.in_air()) {
            if (!announced_ready && vo.seq >= 14) {  // pictures come and are looked at
                announced_ready = true;
                px4.announce("Pi ready: camera and shirt check running", false);
                say(t, "announced: ready");
            } else if (announced_ready && vo.locked && vo.s.seen && t - announced_seen_t > 10.0) {
                announced_seen_t = t;
                px4.announce("Pi sees the wearer", true);
                say(t, "announced: wearer seen");
            }
        }
#endif

        if (sys_log.is_open() && t >= sys_next_t) {      // the system log, once a second (P12)
            sys_next_t = t + 1.0;
            const SystemSnapshot ss = sys_stats.latest();
            double dnn = -1.0, dsp = -1.0;
            long dropped = -1;
#ifdef HAVE_VISION
            if (source_kind == "vision") {
                vision.chip_stats(dnn, dsp, dropped);
            }
#endif
            if (ss.valid) {
                char b[320];
                std::snprintf(b, sizeof(b), "%.2f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.0f,0x%lx,%d,%d,%.0f,%.1f,%.1f,%ld\n", t, ss.cpu_pct, ss.core_pct[0], ss.core_pct[1],
                              ss.core_pct[2], ss.core_pct[3], ss.temp_c, ss.arm_mhz, ss.throttled < 0 ? 0L : ss.throttled, ss.under_voltage_now ? 1 : 0, ss.hot_now ? 1 : 0,
                              ss.mem_avail_mb, dnn, dsp, dropped);
                sys_log << b << std::flush;
            }
        }
#ifdef HAVE_VISION
        if (source_kind == "vision" && vision.recorder().on()) {
            // the videos: from arming to a few seconds after the motors stop, whoever flies
            // The owner's standard since 2026-12-20 (problem P11): "IN SIGHT  4.5 m" / "SEARCHING  12 s" / "NOT IN SIGHT" in colour (the
            // recorder adds the people in view), then mode, height, speed, pictures a second, delay and volts. Drawing only: nothing here steers.
            static long cap_seq = -1;
            static double cap_lost_t = -1.0;
            static std::deque<std::pair<double, double>> cap_frames;    // when a result came, and how long it took (s)
            if (vo.seq != cap_seq) {
                cap_seq = vo.seq;
                if (vo.done_s > 0.0 && vo.capture_s > 0.0) {
                    cap_frames.emplace_back(t, vo.done_s - vo.capture_s);
                }
            }
            while (!cap_frames.empty() && t - cap_frames.front().first > 1.0) {
                cap_frames.pop_front();
            }
            double delay_s = 0.0;
            for (const auto& q : cap_frames) {
                delay_s += q.second / double(cap_frames.size());
            }
            const bool on_now = st == State::Tracking || st == State::Lost || st == State::Holding;
            const bool in_sight = vo.locked && vo.s.seen;
            cap_lost_t = on_now && !in_sight ? (cap_lost_t < 0.0 ? t : cap_lost_t) : -1.0;
            char cap[200];
            if (in_sight) {
                std::snprintf(cap, sizeof(cap), last_range.range_m > 0.0 ? "G|IN SIGHT  %.1f m" : "G|IN SIGHT", last_range.range_m);
            } else if (on_now) {
                std::snprintf(cap, sizeof(cap), "A|SEARCHING  %.0f s", t - cap_lost_t);
            } else {
                std::snprintf(cap, sizeof(cap), "R|NOT IN SIGHT");
            }
            std::string line = cap;
            const std::string pm = px4.flight_mode();
            const std::string mode = pm == "Offboard" ? "FOLLOW" : pm == "Hold" ? "HOVER" : pm == "Land" ? "LAND" : pm == "Takeoff" ? "TAKEOFF" : pm;
            const double up_m = read_alt_m() - (visual_height ? seen_height.bias_m() : 0.0);
            const double speed = px4.ground_speed_m_s(), volts = px4.battery_v();
            std::snprintf(cap, sizeof(cap), "\n%s  %.1f m up  %.1f m/s  %d fps  %.0f ms", mode.c_str(), std::isfinite(up_m) ? up_m : 0.0,
                          std::isfinite(speed) ? speed : 0.0, int(cap_frames.size()), 1000.0 * delay_s);
            if (const SystemSnapshot ss = sys_stats.latest(); ss.valid) {   // CPU and any warning on the first line (P12); line holds only that line here
                char w[32];
                std::snprintf(w, sizeof(w), "\tCPU %.0f%%", ss.cpu_pct < 0 ? 0.0 : ss.cpu_pct);
                line += w;
                const std::string warn = std::string(ss.under_voltage_now ? "LOW V" : "") + (ss.under_voltage_now && ss.hot_now ? " " : "") + (ss.hot_now ? "HOT" : "");
                if (!warn.empty()) {
                    line += "\t" + warn;
                }
            }
            line += cap;
            if (std::isfinite(volts)) {
                std::snprintf(cap, sizeof(cap), "  %.1f V", volts);
                line += cap;
            }
            vision.recorder().armed(px4.armed() || video_always, t, line);
            if (const std::string n = vision.recorder().take_news(); !n.empty()) {
                say(t, n);
                if (n.rfind("recording", 0) != 0) {      // saved, or no video: a sound, on the ground only
                    px4.announce(n, false);
                }
            }
        }
#endif

        LogRow row;
        row.t_s = t;
        row.error_x = s.error_x;
        row.error_h = s.error_h;
        row.error_x_used = ex;
        row.range_m = last_range.range_m;
        row.range_source = last_range.source;
        row.ground_range_m = last_range.ground_m;
        row.height_range_m = last_range.height_m;
        if (fo.active) {
            row.follow_range_m = fo.range_now_m;
            row.target_along_m_s = fo.target_along_m_s;
        }
        if (have_now) {
            row.has_pose = true;
            row.pitch_deg = pnow.pitch_deg;
            row.north_m = pnow.north_m;
            row.east_m = pnow.east_m;
            row.yaw_deg = std::remainder(pnow.yaw_deg - camera_yaw_deg, 360.0);
        }
        row.state = to_string(st);
        if (source_kind == "udp") {
            const UdpLine& l = udp.last_line();
            row.capture_s = l.t;  // simulation time of the sighting (truth bridge)
            if (s.seen) {
                row.box_cx = l.u;
                row.box_cy = l.v;
                row.box_h = l.h;
                row.true_px = l.u;
                row.true_py = l.v;
            }
        }
        if (hold_alt && st == State::Tracking && goal_height.take(visual_height && seen_height.settled())) {
            altitude.set_target(goal_height.goal_m());
            say(t, "the picture puts the autopilot's height " + std::to_string(seen_height.bias_m()) + " m too high: going to " +
                       std::to_string(altitude.target()) + " m");
        }
        const double alt_used = read_alt_m() - (visual_height ? seen_height.bias_m() : 0.0);
        double down = hold_alt ? altitude.down_speed(alt_used - wary.more_m(t, upright.upright() || (shp.on && t - shoulder_t < 1.0))) : 0.0;
        if (ep.near_m > 0.0) {
            const bool was = escape.active();
            if (!was && st == State::Tracking && turned_round.climb(t, fo.active ? fo.range_now_m : -1.0)) {
                escape.go();
            }
            if (st != State::Tracking && st != State::Lost && st != State::Holding) {
                escape.reset();
            } else if (escape.update(t, st == State::Tracking, own_speed(t, 0.0))) {
                down = escape.down_speed(alt_used, altitude.target());
            } else if (const double up = turned_round.up(t, fo.active ? fo.range_now_m : -1.0); up > 0.0) {
                down = -std::clamp(3.0 * (altitude.target() + up - alt_used), -0.5, ep.speed_m_s);
            }
            if (escape.active() != was) {
                say(t, was ? "the wearer is clear: back down" : "the wearer is coming at the drone: up");
            }
        }
        row.alt_m = px4.relative_alt_m();
        row.alt_seen_m = alt_used;
        gf_alt_tracking = alt_used;
        gf_alt_tracking_t = seconds_since(t0);
        row.alt_bias_est_m = seen_height.bias_m();
        row.cam_height_pic_m = cam_height_pic;
        row.person_width_m = rp.person_width_m > 0.0 ? rp.person_width_m : -1.0;
        bool route_done = false;
        if (route_mode && safety.sends_setpoints()) {
            // Route mode: a position setpoint on the route at the route height, facing along it.
            if (have_now && !route.engaged()) {
                route.engage(pnow.north_m, pnow.east_m, pnow.yaw_deg - camera_yaw_deg);
            }
            if (have_now) {
                const RouteSetpoint rs = route.update(dt, pnow.north_m, pnow.east_m);
                row.sent = px4.send_position(rs.north_m, rs.east_m, -route.height_m(), rs.yaw_deg, rs.vn_m_s, rs.ve_m_s);
                row.forward_cmd = rs.speed_m_s;
                route_done = rs.done;
                static double last_report = -1e9;
                if (t - last_report >= 5.0 || rs.done) {
                    last_report = t;
                    char buf[160];
                    std::snprintf(buf, sizeof buf, "route: %.1f of %.1f m, %.2f m off the route, height %.2f m",
                                  rs.progress_m, route.length(), rs.cross_track_m, px4.relative_alt_m());
                    say(t, buf);
                }
            } else {
                row.sent = px4.send_velocity(0.0, 0.0, down);  // no position from PX4 this step: hover
            }
            row.command_sent_s = seconds_since(t0);
        } else if (safety.sends_setpoints()) {
            double fwd = 0.0, right = 0.0;
            along_axis(cmd.forward_m_s, camera_yaw_deg, fwd, right);
            if (const double aside = turned_round.aside(t, dt, s.error_x, fo.active ? fo.range_now_m : -1.0); aside != 0.0) {
                double f2 = 0.0, r2 = 0.0;
                along_axis(aside, camera_yaw_deg + 90.0, f2, r2);
                fwd += f2;
                right += r2;
            }
            row.sent = px4.send_velocity(fwd, cmd.yaw_rate_deg_s, down, right);
            row.command_sent_s = seconds_since(t0);
            row.yaw_rate_cmd = cmd.yaw_rate_deg_s;
            row.forward_cmd = cmd.forward_m_s;
        } else if (safety.ready_to_engage() && !offboard && (px4.in_air() || bench_allow_ground)) {
            // Out of Offboard: stream zero setpoints so the pilot (or the request above) can switch to it.
            // Never while PX4 is still in an Offboard the node has just left, or the stream would keep it there.
            if (sp.standby) {
                px4.resume();
            }
            row.sent = px4.send_velocity(0.0, 0.0, down);
        }
        row.identity_mode = source_kind == "udp" ? "truth" : route_mode ? "route" : "sweep";
#ifdef HAVE_VISION
        if (source_kind == "vision") {
            row.identity_mode = vision.mode();
            row.frame_id = vo.seq;
            row.capture_s = vo.capture_s;
            row.detect_done_s = vo.done_s;
            row.track_id = vo.track_id;
            row.identity_score = vo.locked ? vo.evidence : -1.0;
            if (vo.s.seen) {
                row.box_cx = vo.box.cx();
                row.box_cy = vo.box.cy();
                row.box_h = vo.box.h();
                row.confidence = vo.confidence;
            }
            row.true_px = vo.true_u;
            row.true_py = vo.true_v;
        }
#endif
        log.write(row);
        if (route_done) {
            say(t, "route complete: asking PX4 for Hold");
            px4.stop_offboard();
            requested_hold = true;
            break;
        }

        if (st == State::Stopped) {
            if (safety.dropped_for_target_loss() && lost_asks_hold) {
                say(t, "asking PX4 for Hold and stopping setpoints");
                px4.stop_offboard();
            } else {
                // The pilot took over, the link dropped, or the test wants PX4's own failsafe: go quiet only.
                say(t, "stopping setpoints without a mode request; PX4 decides");
                px4.release();
            }
            break;
        }
        std::this_thread::sleep_until(next);
    }

    // Report what PX4 did with the vehicle after the node let go.
    std::this_thread::sleep_for(std::chrono::seconds(requested_hold ? 1 : 3));
    say(seconds_since(t0), "PX4 mode " + px4.flight_mode() + ", altitude " + std::to_string(px4.relative_alt_m()) + " m");
    return 0;
}
