// shirt_node: the owner's C++ node. Phase 4 skeleton: MAVSDK link, controller, safety state machine and CSV log,
// driven by a scripted sweep target instead of a detector.
//
//   shirt_node <config file> [key=value ...]
//
// Signals: Ctrl-C or SIGTERM stops cleanly and asks PX4 for Hold. SIGKILL or a stalled loop stops the setpoints
// without warning; PX4's offboard-loss failsafe (COM_OF_LOSS_T, COM_OBL_RC_ACT) must then take over.
#include <atomic>
#include <chrono>
#include <csignal>
#include <cstdio>
#include <iostream>
#include <string>
#include <thread>

#include "config.hpp"
#include "control/controller.hpp"
#include "link/px4_link.hpp"
#include "log/csv_log.hpp"
#include "safety/state_machine.hpp"
#include "target/sweep_source.hpp"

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

    Controller controller(cp);
    StateMachine safety(sp);
    SweepSource source(cfg.num("sweep_period_s", 12.0), cfg.num("sweep_amplitude", 0.4), cfg.str("dropouts", ""));
    const double loop_hz = cfg.num("loop_hz", 20.0);
    const double run_s = cfg.num("run_s", 0.0);

    const auto t0 = Clock::now();
    CsvLog log;
    if (!log.open(cfg.str("log_dir", "/tmp/node_logs"))) {
        std::cerr << "cannot open log in " << cfg.str("log_dir", "/tmp/node_logs") << "\n";
        return 1;
    }
    say(0, "log " + log.path());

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
        say(seconds_since(t0), "requesting Offboard");
        if (!px4.start_offboard()) {
            return 1;
        }
    } else {
        say(seconds_since(t0), "waiting for the pilot to switch to Offboard");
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
        }
        const Sighting s = track_t0 >= 0 ? source.at(t - track_t0) : Sighting{};
        const State st = safety.update(t, s.seen, offboard, px4.link_ok());
        if (st != prev) {
            say(t, std::string("state ") + to_string(prev) + " -> " + to_string(st) +
                       (st == State::Stopped ? " (" + safety.stop_reason() + ")" : ""));
            prev = st;
        }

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
        if (safety.sends_setpoints()) {
            row.sent = px4.send_velocity(cmd.forward_m_s, cmd.yaw_rate_deg_s);
            row.command_sent_s = seconds_since(t0);
            row.yaw_rate_cmd = cmd.yaw_rate_deg_s;
            row.forward_cmd = cmd.forward_m_s;
        } else if (st == State::Idle && px4.in_air()) {
            // Before Offboard, stream zero setpoints so the pilot (or the request above) can switch to it.
            row.sent = px4.send_velocity(0.0, 0.0);
        }
        log.write(row);

        if (st == State::Stopped) {
            const bool target_lost = safety.stop_reason().rfind("target lost", 0) == 0;
            if (target_lost && cfg.str("on_lost_stop", "hold") == "hold") {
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
