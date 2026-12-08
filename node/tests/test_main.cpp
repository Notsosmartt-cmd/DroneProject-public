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
#include "vision/frame_wire.hpp"
#include "vision/identity_rules.hpp"
#include "vision/lock.hpp"
#include "vision/tracker.hpp"
#include "vision/truth_source.hpp"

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

// ---- Phase 6: truth stream, tracker, identity rules, lock and remember ----

TEST(truth_line_parsing)
{
    auto f = parse_truth_line("F 12.500 target_blue 1 100.0 200.0 140.0 320.0 35 8.20 1 0.10");
    CHECK(f.has_value());
    CHECK(f && f->name == "target_blue" && f->visible && f->is_target);
    CHECK(f && std::fabs(f->box.h() - 120.0) < 1e-9 && std::fabs(f->facing_deg - 35.0) < 1e-9);
    CHECK(!parse_truth_line("F 12.5 target_blue 1 100 200").has_value());
    CHECK(!parse_truth_line("12.5 1 640 480 100").has_value());  // the phase 5 line is not a figure line
}

TEST(truth_source_picks_nearest_time)
{
    TruthSource ts(0);
    for (double t : {1.000, 1.033, 1.066}) {
        TruthFigure f;
        f.t = t;
        f.name = "a";
        ts.add({f});
    }
    const auto near = ts.at(1.040);
    CHECK(near.size() == 1 && std::fabs(near[0].t - 1.033) < 1e-9);
    CHECK(ts.at(5.0).empty());  // nothing within 0.1 s
}

namespace {
Detection det(double cx, double cy, double h, double score = 0.9)
{
    Detection d;
    d.box = Box::from_centre(cx, cy, 0.4 * h, h);
    d.score = score;
    return d;
}
} // namespace

TEST(tracker_follows_a_moving_person)
{
    Tracker tk;
    for (int i = 0; i < 60; ++i) {
        tk.update({det(200 + 6.0 * i, 400, 150)}, i / 30.0);
    }
    CHECK(tk.tracks().size() == 1);
    CHECK(tk.tracks()[0].id == 1 && tk.tracks()[0].matched);
    CHECK(std::fabs(tk.tracks()[0].kx.v - 180.0) < 20.0);  // learnt about 180 px/s
}

TEST(tracker_regains_a_hidden_person_then_forgets_after_keep_lost)
{
    TrackerParams p;
    p.keep_lost_s = 3.0;
    Tracker tk(p);
    int f = 0;
    for (; f < 45; ++f) {
        tk.update({det(300 + 3.0 * f, 400, 150)}, f / 30.0);
    }
    for (; f < 45 + 60; ++f) {  // hidden 2 s
        tk.update({}, f / 30.0);
    }
    CHECK(tk.tracks().size() == 1 && tk.tracks()[0].lost);
    tk.update({det(300 + 3.0 * f, 400, 150)}, f / 30.0);  // reappears where it was heading
    CHECK(tk.tracks().size() == 1 && tk.tracks()[0].id == 1 && !tk.tracks()[0].lost);
    ++f;
    for (int k = 0; k < 100; ++k, ++f) {  // hidden 3.3 s: longer than keep_lost_s
        tk.update({}, f / 30.0);
    }
    CHECK(tk.tracks().empty());
    tk.update({det(300 + 3.0 * f, 400, 150)}, f / 30.0);
    CHECK(tk.tracks().size() == 1 && tk.tracks()[0].id == 2);  // a fresh track: it must earn its evidence again
}

TEST(tracker_keeps_identities_through_a_crossing)
{
    // Far person walks right; a nearer, taller person walks left in front and hides them for 0.4 s.
    Tracker tk;
    int far_id = -1, near_id = -1;
    for (int f = 0; f < 90; ++f) {
        const double t = f / 30.0;
        const double far_x = 300 + 4.0 * f, near_x = 900 - 5.0 * f;
        std::vector<Detection> d{det(near_x, 450, 260)};
        const bool hidden = std::fabs(far_x - near_x) < 60;
        if (!hidden) {
            d.push_back(det(far_x, 400, 140));
        }
        tk.update(d, t);
        if (f == 5) {
            for (const auto& tr : tk.tracks()) {
                (tr.last_box.h() > 200 ? near_id : far_id) = tr.id;
            }
        }
    }
    CHECK(far_id > 0 && near_id > 0 && far_id != near_id);
    for (const auto& tr : tk.tracks()) {
        if (tr.id == far_id) {
            CHECK(tr.last_box.h() < 200 && tr.matched);
        }
        if (tr.id == near_id) {
            CHECK(tr.last_box.h() > 200 && tr.matched);
        }
    }
    CHECK(tk.tracks().size() == 2);
}

TEST(tracker_second_pass_uses_weak_boxes_but_never_starts_from_them)
{
    Tracker tk;
    tk.update({det(400, 400, 150)}, 0.0);
    tk.update({det(402, 400, 150, 0.3)}, 1 / 30.0);  // weak box on the live track
    CHECK(tk.tracks().size() == 1 && tk.tracks()[0].matched);
    tk.update({det(402, 400, 150, 0.3), det(900, 400, 150, 0.3)}, 2 / 30.0);
    CHECK(tk.tracks().size() == 1);  // the weak box elsewhere starts nothing
}

TEST(tracker_weak_box_takes_back_a_recently_lost_track)
{
    Tracker tk;
    int f = 0;
    for (; f < 30; ++f) {
        tk.update({det(500, 400, 150)}, f / 30.0);  // standing still
    }
    for (int k = 0; k < 15; ++k, ++f) {
        tk.update({}, f / 30.0);  // half a second unseen
    }
    Detection narrow;  // half of them visible beside a box: a narrow, weak box
    narrow.box = Box{485, 325, 515, 475};
    narrow.score = 0.3;
    tk.update({narrow}, f / 30.0);
    CHECK(tk.tracks().size() == 1 && tk.tracks()[0].id == 1 && tk.tracks()[0].matched);
}

TEST(frame_header_roundtrip_and_validation)
{
    const auto h = pack_frame_header(1280, 960, 7, 123.456);
    auto p = parse_frame_header(h.data());
    CHECK(p.has_value());
    CHECK(p && p->width == 1280 && p->height == 960 && p->seq == 7);
    CHECK(p && std::fabs(p->stamp_s - 123.456) < 1e-12);
    CHECK(p && p->payload == 1280u * 960u * 3u / 2u);
    auto bad = h;
    bad[0] = 'X';
    CHECK(!parse_frame_header(bad.data()).has_value());               // wrong magic
    CHECK(!parse_frame_header(pack_frame_header(1281, 960, 0, 0).data()).has_value());   // odd width
    CHECK(!parse_frame_header(pack_frame_header(1280, 0, 0, 0).data()).has_value());     // no height
    CHECK(!parse_frame_header(pack_frame_header(100000, 960, 0, 0).data()).has_value()); // absurdly large
    auto wrong_len = h;
    wrong_len[24] ^= 1;  // payload no longer width * height * 3 / 2
    CHECK(!parse_frame_header(wrong_len.data()).has_value());
}

TEST(truth_identity_follows_the_label_rule)
{
    TruthIdParams p;
    TruthFigure f;
    f.is_target = true;
    f.facing_deg = 20;
    IdScores s = truth_identity(f, p);
    CHECK(s.valid && s.p_target > 0.8);
    f.facing_deg = 90;  // side on: a sleeve shows
    s = truth_identity(f, p);
    CHECK(s.p_target > s.p_not && s.p_target < 0.8);
    f.facing_deg = 170;  // back: can't tell
    s = truth_identity(f, p);
    CHECK(s.p_cant > 0.8);
    f.is_target = false;
    f.facing_deg = 10;
    s = truth_identity(f, p);
    CHECK(s.p_not > 0.8);
}

TEST(colour_identity_is_weak_for_a_match_and_strong_against)
{
    ColourIdParams p;
    ColourStats st;
    st.pixels = 400;
    st.saturated = 0.8;
    st.matching = 0.7;
    const double for_match = LockManager::frame_evidence(colour_identity(st, p), 3.0);
    st.matching = 0.02;
    const double for_other = LockManager::frame_evidence(colour_identity(st, p), 3.0);
    CHECK(for_match > 0.3 && for_match < 1.0);
    CHECK(for_other < -1.0);
    st.pixels = 10;
    CHECK(colour_identity(st, p).p_cant >= 0.8);
}

TEST(lock_evidence_per_frame)
{
    IdScores s;
    s.valid = true;
    s.p_target = 0.90, s.p_not = 0.05, s.p_cant = 0.05;
    CHECK(std::fabs(LockManager::frame_evidence(s, 3.0) - 0.95 * std::log(18.0)) < 1e-9);
    s.p_target = 0.999, s.p_not = 0.0005, s.p_cant = 0.0005;
    CHECK(std::fabs(LockManager::frame_evidence(s, 3.0) - 0.9995 * 3.0) < 1e-9);  // clipped
    s.p_target = 0.05, s.p_not = 0.05, s.p_cant = 0.90;
    CHECK(std::fabs(LockManager::frame_evidence(s, 3.0)) < 1e-9);  // can't tell adds nothing
}

namespace {
IdScores ids(double t, double n, double c)
{
    IdScores s;
    s.p_target = t;
    s.p_not = n;
    s.p_cant = c;
    s.valid = true;
    return s;
}
} // namespace

TEST(lock_on_needs_a_clear_leader)
{
    LockManager lm;
    for (int i = 0; i < 3; ++i) {
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), i / 30.0);
        lm.add_evidence(2, ids(0.9, 0.05, 0.05), i / 30.0);
        lm.decide({1, 2}, i / 30.0);
    }
    CHECK(!lm.locked());  // two candidates above +2: keep looking
    for (int i = 3; i < 6; ++i) {
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), i / 30.0);
        lm.add_evidence(2, ids(0.05, 0.9, 0.05), i / 30.0);
        lm.decide({1, 2}, i / 30.0);
    }
    CHECK(lm.locked() && lm.locked_id() == 1);
    CHECK(lm.take_event() == "lock 1");
}

TEST(lock_holds_through_a_long_back_view_and_drops_on_clear_not_target)
{
    LockManager lm;
    double t = 0;
    for (int i = 0; i < 3; ++i, t += 1 / 30.0) {
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
        lm.decide({1}, t);
    }
    CHECK(lm.locked());
    for (int i = 0; i < 30 * 30; ++i, t += 1 / 30.0) {  // 30 s of plain back
        lm.add_evidence(1, ids(0.05, 0.05, 0.90), t);
        lm.decide({1}, t);
    }
    CHECK(lm.locked() && lm.evidence(1) > 0.0);  // faded toward neutral, still locked
    int frames = 0;
    while (lm.locked() && frames < 100) {
        lm.add_evidence(1, ids(0.05, 0.9, 0.05), t);
        lm.decide({1}, t);
        t += 1 / 30.0;
        ++frames;
    }
    CHECK(!lm.locked() && frames <= 4);  // a few clear "not target" frames drop it
}

TEST(evidence_is_capped_so_a_wrong_lock_drops_fast)
{
    LockManager lm;
    double t = 0;
    for (int i = 0; i < 300; ++i, t += 1 / 30.0) {  // 10 s of clear "target" at 30 fps
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
        lm.decide({1}, t);
    }
    CHECK(lm.evidence(1) <= 8.0 + 1e-9);
    int frames = 0;
    while (lm.locked() && frames < 100) {  // the track has picked up someone else
        lm.add_evidence(1, ids(0.10, 0.75, 0.15), t);  // colour's "not target"
        lm.decide({1}, t);
        t += 1 / 30.0;
        ++frames;
    }
    CHECK(!lm.locked() && frames <= 7);  // about a quarter of a second at 30 fps
}

TEST(tracker_size_is_not_extrapolated_after_a_partial_box)
{
    Tracker tk;
    int f = 0;
    for (; f < 30; ++f) {
        tk.update({det(600, 500, 120)}, f / 30.0);
    }
    Detection half = det(600, 530, 60);  // only the lower half detected once
    tk.update({half}, f / 30.0);
    ++f;
    for (int k = 0; k < 15; ++k, ++f) {  // then nothing for half a second
        tk.update({}, f / 30.0);
    }
    // The half-height box is too unlike the track to match (it starts a short-lived track of its own); the person's
    // track keeps its size instead of shrinking toward nothing.
    const Track* one = tk.find(1);
    CHECK(one && one->predicted().h() > 100.0);
    tk.update({det(600, 500, 120)}, f / 30.0);  // the whole person again
    one = tk.find(1);
    CHECK(one && one->matched);
}

TEST(evidence_drop_time_is_similar_at_the_pi_frame_rate)
{
    // A wrong lock (colour's "not target" answers): about a quarter of a second at 30 fps, and not four times that at 7.7 fps.
    auto drop_time = [](double fps) {
        LockManager lm;
        double t = 0;
        for (int i = 0; i < 100; ++i, t += 1 / fps) {
            lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
            lm.decide({1}, t);
        }
        const double t0 = t;
        for (int i = 0; i < 200 && lm.locked(); ++i, t += 1 / fps) {
            lm.add_evidence(1, ids(0.10, 0.75, 0.15), t);
            lm.decide({1}, t);
        }
        return t - t0;
    };
    const double at30 = drop_time(30.0), at8 = drop_time(7.7);
    CHECK(at30 < 0.35);
    CHECK(at8 < 0.6);  // about 0.42 s: three or four frames, the weight 2 per frame
}

TEST(lock_passes_to_a_new_track_when_the_locked_track_is_empty)
{
    LockManager lm;
    double t = 0;
    for (int i = 0; i < 4; ++i, t += 1 / 30.0) {
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
        lm.decide({1}, t, nullptr);
    }
    CHECK(lm.locked() && lm.locked_id() == 1);
    lm.take_event();
    // Track 1 loses its box; the same person returns as track 2, with the target's colour.
    lm.add_evidence(2, ids(0.9, 0.05, 0.05), t);
    std::vector<int> matched{2};
    lm.decide({1, 2}, t, &matched);
    CHECK(lm.locked_id() == 1);  // one clear frame is not enough (+2.7, the score needed is +4)
    t += 1 / 30.0;
    lm.add_evidence(2, ids(0.9, 0.05, 0.05), t);
    lm.decide({1, 2}, t, &matched);
    CHECK(lm.locked_id() == 2);  // two are, as for a first lock-on
    CHECK(lm.take_event() == "lock 2 (replaces empty 1)");
}

TEST(lock_is_not_taken_while_the_locked_track_has_a_box_or_by_a_stranger)
{
    LockManager lm;
    double t = 0;
    for (int i = 0; i < 4; ++i, t += 1 / 30.0) {
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
        lm.decide({1}, t, nullptr);
    }
    for (int i = 0; i < 20; ++i, t += 1 / 30.0) {  // track 2 looks like the target, but track 1 still has its box
        lm.add_evidence(1, ids(0.05, 0.05, 0.90), t);
        lm.add_evidence(2, ids(0.9, 0.05, 0.05), t);
        std::vector<int> matched{1, 2};
        lm.decide({1, 2}, t, &matched);
    }
    CHECK(lm.locked_id() == 1);
    for (int i = 0; i < 20; ++i, t += 1 / 30.0) {  // track 1 empty; track 3 is another person (colour says not target)
        lm.add_evidence(3, ids(0.10, 0.75, 0.15), t);
        std::vector<int> matched{3};
        lm.decide({1, 3}, t, &matched);
    }
    CHECK(lm.locked_id() == 1);
}

TEST(lock_drops_when_the_tracker_removes_the_track)
{
    LockManager lm;
    for (int i = 0; i < 3; ++i) {
        lm.add_evidence(7, ids(0.9, 0.05, 0.05), i / 30.0);
        lm.decide({7}, i / 30.0);
    }
    lm.take_event();
    lm.tracks_removed({7}, 1.0);
    CHECK(!lm.locked());
    CHECK(lm.take_event() == "drop 7 track lost");
    CHECK(lm.evidence(7) == 0.0);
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
