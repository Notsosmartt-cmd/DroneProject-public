// Unit tests for the node's core logic: controller maths, lost-target timers, state machine, config, sweep source.
// A small self-contained harness (no test library to install). Run: ctest, or ./node_tests
#include <cmath>
#include <cstdio>
#include <fstream>
#include <functional>
#include <string>
#include <vector>

#include "config.hpp"
#include "control/controller.hpp"
#include "safety/state_machine.hpp"
#include "target/sweep_source.hpp"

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
