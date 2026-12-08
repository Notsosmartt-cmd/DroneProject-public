// shirt_node: the owner's C++ node: MAVSDK link, controller, safety state machine and CSV log, driven by
//   source = sweep   a scripted target (phase 4)
//   source = udp     sightings over UDP, such as the target's true position (phase 5, tools/truth_bridge.py)
//   source = vision  camera frames, detector, tracker, identity check and lock-and-remember (phase 6,
//                    src/vision/pipeline.hpp); needs a build with OpenCV
//
//   shirt_node <config file> [key=value ...]
//
// Signals: Ctrl-C or SIGTERM stops cleanly and asks PX4 for Hold. SIGKILL or a stalled loop stops the setpoints
// without warning; PX4's offboard-loss failsafe (COM_OF_LOSS_T, COM_OBL_RC_ACT) must then take over.
//
// standby = true: tracking turns on and off with the pilot's Offboard switch. Selecting Offboard engages it (holding
// the height it was engaged at); selecting any other mode hands the aircraft back and the node waits again. A 3 s
// target loss also returns it to waiting (after asking PX4 for Hold, with on_lost_stop = hold).
#include <atomic>
#include <chrono>
#include <cmath>
#include <csignal>
#include <cstdio>
#include <iostream>
#include <string>
#include <thread>

#include "config.hpp"
#include "control/altitude_hold.hpp"
#include "control/controller.hpp"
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
    SafetyParams sp;
    sp.lost_coast_s = cfg.num("lost_coast_s", sp.lost_coast_s);
    sp.lost_stop_s = cfg.num("lost_stop_s", sp.lost_stop_s);
    sp.standby = cfg.flag("standby", sp.standby);
    const bool lost_asks_hold = cfg.str("on_lost_stop", "hold") == "hold";

    Controller controller(cp);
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
    if (source_kind != "udp" && source_kind != "sweep" && source_kind != "vision") {
        std::cerr << "unknown source " << source_kind << " (sweep | udp | vision)\n";
        return 2;
    }
#ifndef HAVE_VISION
    if (source_kind == "vision") {
        std::cerr << "this build has no vision pipeline (OpenCV not found)\n";
        return 2;
    }
#endif
    const bool hold_alt = cfg.flag("hold_altitude", true);
    AltitudeParams ap;
    ap.target_m = cfg.num("hold_alt_m", cfg.num("takeoff_alt_m", ap.target_m));
    ap.gain = cfg.num("alt_gain", ap.gain);
    ap.max_speed = cfg.num("max_vertical_m_s", ap.max_speed);
    AltitudeHold altitude(ap);
    const double loop_hz = cfg.num("loop_hz", 20.0);
    const double run_s = cfg.num("run_s", 0.0);

    const auto t0 = Clock::now();
    CsvLog log;
    if (!log.open(cfg.str("log_dir", "/tmp/node_logs"))) {
        std::cerr << "cannot open log in " << cfg.str("log_dir", "/tmp/node_logs") << "\n";
        return 1;
    }
    say(0, "log " + log.path());
#ifdef HAVE_VISION
    VisionPipeline vision;
    if (source_kind == "vision") {
        const std::string err = vision.setup(cfg, [t0] { return seconds_since(t0); }, log.path(), sp.lost_stop_s);
        if (!err.empty()) {
            std::cerr << "vision: " << err << "\n";
            return 1;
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

    if (cfg.flag("auto_takeoff", false) && !px4.in_air()) {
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
    if (cfg.flag("start_offboard", false)) {
        if (!px4.in_air()) {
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
            say(seconds_since(t0), "waiting for the vision lock before requesting Offboard");
            const double w0 = seconds_since(t0);
            while (!g_stop_requested && seconds_since(t0) - w0 < wait_s) {
                const VisionOut vo = vision.latest(seconds_since(t0));
                if (vo.locked && vo.s.seen && std::fabs(vo.s.error_x) <= band) {
                    break;
                }
                std::this_thread::sleep_for(std::chrono::milliseconds(50));
            }
            const VisionOut vo = vision.latest(seconds_since(t0));
            if (!(vo.locked && vo.s.seen && std::fabs(vo.s.error_x) <= band)) {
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

    while (true) {
        next += std::chrono::duration_cast<Clock::duration>(period);
        const double t = seconds_since(t0);
        const double dt = t - last_t;
        last_t = t;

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
            if (sp.standby && hold_alt) {
                altitude.set_target(px4.relative_alt_m());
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

        Command cmd;
        if (st == State::Tracking) {
            cmd = controller.update(s.error_x, s.error_h, dt);
        } else if (st == State::Lost) {
            const double k = safety.coast_scale(t);
            cmd.yaw_rate_deg_s = controller.last().yaw_rate_deg_s * k;
            cmd.forward_m_s = controller.last().forward_m_s * k;
        } else {
            controller.reset();
        }

        LogRow row;
        row.t_s = t;
        row.error_x = s.error_x;
        row.error_h = s.error_h;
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
        const double down = hold_alt ? altitude.down_speed(px4.relative_alt_m()) : 0.0;
        if (safety.sends_setpoints()) {
            row.sent = px4.send_velocity(cmd.forward_m_s, cmd.yaw_rate_deg_s, down);
            row.command_sent_s = seconds_since(t0);
            row.yaw_rate_cmd = cmd.yaw_rate_deg_s;
            row.forward_cmd = cmd.forward_m_s;
        } else if (safety.ready_to_engage() && !offboard && px4.in_air()) {
            // Out of Offboard: stream zero setpoints so the pilot (or the request above) can switch to it.
            // Never while PX4 is still in an Offboard the node has just left, or the stream would keep it there.
            if (sp.standby) {
                px4.resume();
            }
            row.sent = px4.send_velocity(0.0, 0.0, down);
        }
        row.identity_mode = source_kind == "udp" ? "truth" : "sweep";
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
