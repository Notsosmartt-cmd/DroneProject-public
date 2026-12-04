// Unit tests for the node's core logic: controller maths, lost-target timers, state machine, config, sweep source.
// A small self-contained harness (no test library to install). Run: ctest, or ./node_tests
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <functional>
#include <string>
#include <vector>

#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <unistd.h>

#include "config.hpp"
#include "control/altitude_hold.hpp"
#include "control/controller.hpp"
#include "safety/state_machine.hpp"
#include "target/sweep_source.hpp"
#include "target/udp_source.hpp"

namespace {
int g_failures = 0;
int g_checks = 0;
std::vector<std::pair<std::string, std::function<void()>>>& registry()
{
    static std::vector<std::pair<std::string, std::function<void()>>> r;
    return r;
}
struct Register {
    Register(const char* name, std::function<void()> f) { registry().emplace_back(name, std::move(f)); }
};
void check(bool ok, const char* expr, const char* file, int line)
{
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::printf("  FAIL %s:%d: %s\n", file, line, expr);
    }
}
bool near(double a, double b, double tol = 1e-9) { return std::fabs(a - b) <= tol; }
} // namespace

#define CHECK(expr) check((expr), #expr, __FILE__, __LINE__)
#define TEST(name) \
    static void name(); \
    static Register reg_##name(#name, name); \
    static void name()

ControllerParams unfiltered()
{
    ControllerParams p;
    p.filter_tau_s = 0.0;
    return p;
}

// ---------- controller ----------

TEST(deadband_is_continuous)
{
    CHECK(near(Controller::apply_deadband(0.04, 0.05), 0.0));
    CHECK(near(Controller::apply_deadband(-0.05, 0.05), 0.0));
    CHECK(near(Controller::apply_deadband(0.06, 0.05), 0.01));
    CHECK(near(Controller::apply_deadband(-0.30, 0.05), -0.25));
}

TEST(target_right_turns_right)
{
    Controller c(unfiltered());
    CHECK(c.update(0.3, 0.0, 0.05).yaw_rate_deg_s > 0.0);   // MAVSDK: positive yaw rate = clockwise = right
    CHECK(c.update(-0.3, 0.0, 0.05).yaw_rate_deg_s < 0.0);
}

TEST(centred_target_gives_zero)
{
    Controller c(unfiltered());
    const Command cmd = c.update(0.02, 0.05, 0.05);
    CHECK(near(cmd.yaw_rate_deg_s, 0.0));
    CHECK(near(cmd.forward_m_s, 0.0));
}

TEST(yaw_gain_value)
{
    Controller c(unfiltered());  // 40 deg/s per unit beyond a 0.05 deadband
    CHECK(near(c.update(0.30, 0.0, 0.05).yaw_rate_deg_s, 40.0 * 0.25));
}

TEST(yaw_rate_capped_both_ways)
{
    Controller c(unfiltered());
    CHECK(near(c.update(1.0, 0.0, 0.05).yaw_rate_deg_s, 30.0));
    CHECK(near(c.update(-1.0, 0.0, 0.05).yaw_rate_deg_s, -30.0));
    CHECK(near(c.update(50.0, 0.0, 0.05).yaw_rate_deg_s, 30.0));   // absurd input still capped
}

TEST(forward_off_by_default)
{
    Controller c(unfiltered());
    CHECK(near(c.update(0.0, 0.9, 0.05).forward_m_s, 0.0));
}

TEST(forward_signs_and_caps)
{
    ControllerParams p = unfiltered();
    p.forward_enabled = true;
    p.forward_gain_m_s = 5.0;
    Controller c(p);
    CHECK(near(c.update(0.0, 0.9, 0.05).forward_m_s, 1.5));     // target small (far): forward, capped at 1.5
    CHECK(near(c.update(0.0, -0.9, 0.05).forward_m_s, -0.5));   // target large (close): back, capped at 0.5
    CHECK(near(c.update(0.0, 0.05, 0.05).forward_m_s, 0.0));    // inside the 0.10 deadband
}

TEST(filter_moves_towards_target_without_overshoot)
{
    ControllerParams p;
    p.filter_tau_s = 0.3;
    Controller c(p);
    double prev = 0.0;
    for (int i = 0; i < 200; ++i) {
        const double y = c.update(1.0, 0.0, 0.05).yaw_rate_deg_s;
        CHECK(y >= prev - 1e-12);
        CHECK(y <= 30.0 + 1e-9);
        prev = y;
    }
    CHECK(near(prev, 30.0, 1e-3));
    // first step: a = dt / (tau + dt) = 0.05 / 0.35
    Controller d(p);
    CHECK(near(d.update(1.0, 0.0, 0.05).yaw_rate_deg_s, 30.0 * 0.05 / 0.35, 1e-9));
}

TEST(reset_clears_filter)
{
    ControllerParams p;
    Controller c(p);
    for (int i = 0; i < 50; ++i) {
        c.update(1.0, 0.0, 0.05);
    }
    c.reset();
    CHECK(near(c.last().yaw_rate_deg_s, 0.0));
}

// ---------- state machine ----------

TEST(idle_until_offboard)
{
    StateMachine sm(SafetyParams{});
    CHECK(sm.update(0.0, true, false, true) == State::Idle);
    CHECK(!sm.sends_setpoints());
    CHECK(sm.update(0.1, true, true, true) == State::Tracking);
    CHECK(sm.sends_setpoints());
}

TEST(lost_timers_coast_hold_stop)
{
    StateMachine sm(SafetyParams{});  // 0.5 s coast, 3 s stop
    sm.update(0.0, true, true, true);
    CHECK(sm.update(1.00, false, true, true) == State::Lost);
    CHECK(near(sm.coast_scale(1.00), 1.0));
    CHECK(near(sm.coast_scale(1.25), 0.5));
    CHECK(sm.update(1.49, false, true, true) == State::Lost);
    CHECK(sm.update(1.50, false, true, true) == State::Holding);
    CHECK(sm.sends_setpoints());
    CHECK(sm.update(3.99, false, true, true) == State::Holding);
    CHECK(sm.update(4.00, false, true, true) == State::Stopped);
    CHECK(!sm.sends_setpoints());
}

TEST(short_dropout_recovers)
{
    StateMachine sm(SafetyParams{});
    sm.update(0.0, true, true, true);
    sm.update(1.0, false, true, true);
    CHECK(sm.update(1.3, true, true, true) == State::Tracking);
    // a new loss restarts the timers
    CHECK(sm.update(5.0, false, true, true) == State::Lost);
    CHECK(sm.update(7.9, false, true, true) == State::Holding);
}

TEST(stopped_is_final)
{
    StateMachine sm(SafetyParams{});
    sm.update(0.0, true, true, true);
    sm.update(1.0, false, true, true);
    sm.update(4.0, false, true, true);
    CHECK(sm.state() == State::Stopped);
    CHECK(sm.update(5.0, true, true, true) == State::Stopped);   // target back, still stopped
}

TEST(pilot_leaving_offboard_stops_node)
{
    StateMachine sm(SafetyParams{});
    sm.update(0.0, true, true, true);
    CHECK(sm.update(0.5, true, false, true) == State::Stopped);
    CHECK(sm.update(0.6, true, true, true) == State::Stopped);   // never re-enters Offboard by itself
}

TEST(link_loss_stops_node)
{
    StateMachine sm(SafetyParams{});
    sm.update(0.0, true, true, true);
    CHECK(sm.update(0.5, true, true, false) == State::Stopped);
}

TEST(offboard_without_target_holds_then_stops)
{
    StateMachine sm(SafetyParams{});
    CHECK(sm.update(0.0, false, true, true) == State::Holding);
    CHECK(sm.update(2.9, false, true, true) == State::Holding);
    CHECK(sm.update(3.0, false, true, true) == State::Stopped);
}

SafetyParams standby_params()
{
    SafetyParams p;
    p.standby = true;
    return p;
}

TEST(standby_pilot_hands_back_and_reengages)
{
    StateMachine sm(standby_params());
    CHECK(sm.update(0.0, true, false, true) == State::Idle);
    CHECK(sm.ready_to_engage());
    CHECK(sm.update(0.1, true, true, true) == State::Tracking);
    CHECK(sm.engagements() == 1);
    CHECK(sm.update(5.0, true, false, true) == State::Idle);       // pilot selects Position
    CHECK(!sm.sends_setpoints());
    CHECK(sm.reason().rfind("PX4 left Offboard", 0) == 0);
    CHECK(!sm.dropped_for_target_loss());
    CHECK(sm.ready_to_engage());                                   // already out of Offboard
    CHECK(sm.update(20.0, true, false, true) == State::Idle);      // flying by hand
    CHECK(sm.update(20.1, true, true, true) == State::Tracking);   // Offboard again
    CHECK(sm.engagements() == 2);
}

TEST(standby_target_loss_returns_to_idle)
{
    StateMachine sm(standby_params());
    sm.update(0.0, true, true, true);
    sm.update(1.0, false, true, true);
    CHECK(sm.update(4.0, false, true, true) == State::Idle);
    CHECK(sm.dropped_for_target_loss());
    CHECK(!sm.sends_setpoints());
}

TEST(standby_waits_for_px4_to_leave_offboard)
{
    // After a drop PX4 may still report Offboard for a moment (Hold request in flight, or the offboard-loss timer):
    // the node must not engage again until PX4 has been seen out of Offboard.
    StateMachine sm(standby_params());
    sm.update(0.0, true, true, true);
    sm.update(1.0, false, true, true);
    sm.update(4.0, false, true, true);                              // dropped, PX4 still says Offboard
    CHECK(!sm.ready_to_engage());
    CHECK(sm.update(4.05, true, true, true) == State::Idle);        // target back, still Offboard: stay idle
    CHECK(sm.update(4.10, true, true, true) == State::Idle);
    CHECK(sm.update(4.20, true, false, true) == State::Idle);       // PX4 in Hold
    CHECK(sm.ready_to_engage());
    CHECK(sm.update(9.00, true, true, true) == State::Tracking);    // pilot selects Offboard
    CHECK(sm.engagements() == 2);
}

TEST(standby_link_loss_is_still_final)
{
    StateMachine sm(standby_params());
    sm.update(0.0, true, true, true);
    CHECK(sm.update(0.5, true, true, false) == State::Stopped);
    CHECK(sm.update(1.0, true, true, true) == State::Stopped);
}

TEST(standby_engage_without_target_holds)
{
    StateMachine sm(standby_params());
    CHECK(sm.update(0.0, false, true, true) == State::Holding);
    CHECK(sm.update(3.0, false, true, true) == State::Idle);
    CHECK(sm.update(3.1, true, false, true) == State::Idle);
    CHECK(sm.update(3.2, true, true, true) == State::Tracking);
}

// ---------- config and sweep source ----------

TEST(config_parses_comments_and_overrides)
{
    const char* path = "/tmp/node_test.conf";
    {
        std::ofstream f(path);
        f << "# comment\nconnection = udpin://0.0.0.0:14540   # trailing\nloop_hz=20\nforward_enabled = false\nempty =\n";
    }
    Config c = Config::load(path);
    CHECK(c.str("connection", "") == "udpin://0.0.0.0:14540");
    CHECK(near(c.num("loop_hz", 0), 20.0));
    CHECK(!c.flag("forward_enabled", true));
    CHECK(near(c.num("empty", 7.0), 7.0));
    CHECK(near(c.num("missing", 3.0), 3.0));
    c.set("loop_hz", "10");
    CHECK(near(c.num("loop_hz", 0), 10.0));
}

TEST(sweep_dropouts)
{
    SweepSource s(12.0, 0.4, "20:0.3, 35:1.5");
    CHECK(s.at(3.0).seen);
    CHECK(near(s.at(3.0).error_x, 0.4));            // quarter period: peak
    CHECK(!s.at(20.1).seen);
    CHECK(s.at(20.31).seen);
    CHECK(!s.at(36.0).seen);
    CHECK(s.dropouts().size() == 2);
}

// ---------- altitude hold ----------

TEST(altitude_hold_signs_caps_deadband)
{
    AltitudeHold a(AltitudeParams{});  // 2.5 m, gain 0.8, cap 0.5, deadband 0.05
    CHECK(near(a.down_speed(2.52), 0.0));                  // inside the deadband
    CHECK(a.down_speed(2.8) > 0.0);                         // too high: descend (down is positive)
    CHECK(a.down_speed(2.2) < 0.0);                         // too low: climb
    CHECK(near(a.down_speed(2.8), 0.8 * 0.25, 1e-9));
    CHECK(near(a.down_speed(10.0), 0.5));                   // capped
    CHECK(near(a.down_speed(0.0), -0.5));
    a.set_target(4.0);                                      // standby: hold the engage height
    CHECK(near(a.target(), 4.0));
    CHECK(near(a.down_speed(4.02), 0.0));
    CHECK(a.down_speed(3.0) < 0.0);
}

// ---------- UDP sightings ----------

TEST(udp_line_parsing)
{
    auto l = parse_udp_line("12.500 1 700.0 420.5 180.0\n");
    CHECK(l.has_value());
    CHECK(l && l->seen && near(l->u, 700.0) && near(l->h, 180.0) && near(l->t, 12.5));
    CHECK(!parse_udp_line("garbage").has_value());
    CHECK(!parse_udp_line("1.0 2 3 4 5").has_value());      // seen must be 0 or 1
    auto off = parse_udp_line("3.0 0 -1 -1 0");
    CHECK(off && !off->seen);
}

TEST(udp_line_to_errors)
{
    ImageGeometry g;  // 1280 x 960, desired box 0.35 of height = 336 px
    UdpLine l;
    l.seen = true;
    l.u = 960.0;      // halfway to the right edge
    l.h = 168.0;      // half the desired height: too far
    const Sighting s = to_sighting(l, g);
    CHECK(s.seen);
    CHECK(near(s.error_x, 0.5));
    CHECK(near(s.error_h, 0.5));
    l.seen = false;
    CHECK(!to_sighting(l, g).seen);
}

TEST(udp_source_receives_and_goes_stale)
{
    const int port = 15599;
    UdpSource src(port, 0.3, ImageGeometry{});
    CHECK(src.open());
    const int tx = socket(AF_INET, SOCK_DGRAM, 0);
    sockaddr_in to{};
    to.sin_family = AF_INET;
    to.sin_port = htons(port);
    to.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    const char* first = "1.0 1 100 480 200\n";
    const char* second = "1.1 1 1180 480 200\n";
    sendto(tx, first, std::strlen(first), 0, reinterpret_cast<sockaddr*>(&to), sizeof(to));
    sendto(tx, second, std::strlen(second), 0, reinterpret_cast<sockaddr*>(&to), sizeof(to));
    close(tx);
    usleep(20000);
    src.poll(10.0);
    CHECK(src.received() == 2);
    CHECK(src.latest(10.1).seen);
    CHECK(src.latest(10.1).error_x > 0.8);                  // the newest line wins
    CHECK(!src.latest(10.31).seen);                         // older than 0.3 s: not seen
}

int main()
{
    for (const auto& [name, fn] : registry()) {
        const int before = g_failures;
        fn();
        std::printf("%s %s\n", g_failures == before ? "ok  " : "FAIL", name.c_str());
    }
    std::printf("%d checks, %d failed, %zu tests\n", g_checks, g_failures, registry().size());
    return g_failures == 0 ? 0 : 1;
}
