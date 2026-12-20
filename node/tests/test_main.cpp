// Unit tests for the node's core logic: controller maths, lost-target timers, state machine, config, sweep source.
// A small self-contained harness (no test library to install). Run: ctest, or ./node_tests
#include <algorithm>
#include <cmath>
#include <limits>
#include <cstdint>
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
#include "control/escape_climb.hpp"
#include "control/altitude_hold.hpp"
#include "control/controller.hpp"
#include "control/follow.hpp"
#include "control/approach.hpp"
#include "control/carried_range.hpp"
#include "control/find_again.hpp"
#include "control/first_look.hpp"
#include "control/lost_turn.hpp"
#include "control/pose_history.hpp"
#include "control/target_geometry.hpp"
#include "control/shoulders.hpp"
#include "control/turned_round.hpp"
#include "control/walk_on.hpp"
#include "control/upright.hpp"
#include "safety/state_machine.hpp"
#include "target/sweep_source.hpp"
#include "target/udp_source.hpp"
#include "control/ground_flow_geom.hpp"
#include "vision/rejoin.hpp"
#include "vision/box_shift.hpp"
#include "vision/camera_roll.hpp"
#include "vision/frame_wire.hpp"
#include "vision/identity_rules.hpp"
#include "vision/imx500_decode.hpp"
#include "vision/lock.hpp"
#include "vision/sim_noise.hpp"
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

TEST(forward_request_replaces_box_law_and_is_capped)
{
    ControllerParams p = unfiltered();
    p.forward_enabled = true;
    Controller c(p);
    double f = 0.7;
    CHECK(near(c.update(0.0, 0.9, 0.05, &f).forward_m_s, 0.7));   // error_h ignored when a request is given
    f = 4.0;
    CHECK(near(c.update(0.0, 0.0, 0.05, &f).forward_m_s, 1.5));
    f = -4.0;
    CHECK(near(c.update(0.0, 0.0, 0.05, &f).forward_m_s, -0.5));
    Controller off(unfiltered());                                   // forward disabled: request ignored
    CHECK(near(off.update(0.0, 0.0, 0.05, &f).forward_m_s, 0.0));
}

TEST(forward_acceleration_is_limited)
{
    ControllerParams p = unfiltered();
    p.forward_enabled = true;
    p.max_forward_accel_m_s2 = 0.5;
    Controller c(p);
    double f = 1.5;
    CHECK(near(c.update(0.0, 0.0, 0.1, &f).forward_m_s, 0.05));     // 0.5 m/s^2 for 0.1 s
    double v = 0.0;
    for (int i = 0; i < 40; ++i) {
        v = c.update(0.0, 0.0, 0.1, &f).forward_m_s;
    }
    CHECK(near(v, 1.5, 1e-9));                                      // reached after 3 s, then held
    f = -0.5;
    CHECK(near(c.update(0.0, 0.0, 0.1, &f).forward_m_s, 1.45));     // slowing down is limited too
    c.reset();
    f = 1.5;
    CHECK(near(c.update(0.0, 0.0, 0.1, &f).forward_m_s, 0.05));     // reset starts from zero
}

// ---------- turn correction, range, pose history, slow follow ----------

TEST(turn_correction_removes_the_drones_own_turn)
{
    CameraModel cam;
    CHECK(near(turn_corrected_error_x(0.3, 0.0, cam), 0.3, 1e-12));
    const double b = bearing_deg(0.3, cam);                         // about 19.6 degrees right
    CHECK(b > 19.0 && b < 20.0);
    CHECK(near(turn_corrected_error_x(0.3, b, cam), 0.0, 1e-9));   // turned all the way: centred now
    CHECK(turn_corrected_error_x(0.3, 2 * b, cam) < -0.25);         // turned past it: now on the left
    CHECK(near(turn_corrected_error_x(-0.3, -b, cam), 0.0, 1e-9));
    CHECK(near(turn_corrected_error_x(1.0, 0.0, cam), 1.0, 1e-12)); // image edge maps back to itself
}

TEST(ground_and_height_range)
{
    CameraModel cam;
    const double h = 5.0;
    const double v = cam.cy + cam.fy * h / 9.0;                     // feet of a person 9 m away, camera level
    CHECK(near(ground_range_m(v, h, 0.0, cam), 9.0, 1e-9));
    // Nose up 2 degrees: the same feet sit lower in the picture; the range must not change.
    const double dep = std::atan(h / 9.0) * 180.0 / 3.14159265358979323846;
    const double v_up = cam.cy + cam.fy * std::tan((dep + 2.0) * 3.14159265358979323846 / 180.0);
    CHECK(near(ground_range_m(v_up, h, 2.0, cam), 9.0, 1e-9));
    CHECK(ground_range_m(cam.cy, h, 0.0, cam) < 0);                 // at the horizon: unusable
    CHECK(near(height_range_m(cam.fy * 1.8 / 9.0, 1.8, cam), 9.0, 1e-9));
    CHECK(height_range_m(0.0, 1.8, cam) < 0);
    // The head-and-feet form equals the box-height form for a level lens ...
    const double v_head = cam.cy + cam.fy * (h - 1.8) / 9.0;
    CHECK(near(height_range_m(v_head, v, 1.8, 0.0, cam), 9.0, 1e-9));
    CHECK(height_range_m(v, v, 1.8, 0.0, cam) < 0);
}

TEST(ranges_with_a_tilted_lens)
{
    // The flight profile's camera: the AI Camera's lens tilted 25 degrees down, 2 m behind a 1.72 m person at 2 m up.
    const double pi = 3.14159265358979323846;
    CameraModel cam;
    cam.fx = cam.fy = 979.89;
    cam.mount_pitch_deg = -25.0;
    const double h = 2.0, d = 2.0, person = 1.72;
    auto row = [&](double below_horizon_m, double pitch_deg) {      // row of a point that far below the lens at d
        const double dep = std::atan(below_horizon_m / d) * 180.0 / pi;
        return cam.cy + cam.fy * std::tan((dep + pitch_deg + cam.mount_pitch_deg) * pi / 180.0);
    };
    const double y2 = row(h, 0.0), y1 = row(h - person, 0.0);
    CHECK(y1 > 0 && y2 < cam.height);                               // head and feet both in the picture
    CHECK(near(ground_range_m(y2, h, 0.0, cam), d, 1e-9));
    CHECK(near(height_range_m(y1, y2, person, 0.0, cam), d, 1e-9));
    CHECK(height_range_m(y2 - y1, person, cam) > 1.2 * d);          // the level form reads 2.6 m for 2.0 m here
    RangeParams rp;
    rp.person_height_m = person;
    RangeEstimate r = estimate_range(600, y1, 680, y2, h, 0.0, cam, rp);
    CHECK(r.source == "ground");
    CHECK(near(r.range_m, d, 1e-9));
    // Nose down 6 degrees while speeding up: the rows move, both ranges stay.
    const double y2p = row(h, -6.0), y1p = row(h - person, -6.0);
    CHECK(near(ground_range_m(y2p, h, -6.0, cam), d, 1e-9));
    CHECK(near(height_range_m(y1p, y2p, person, -6.0, cam), d, 1e-9));
}

TEST(range_from_the_head_when_the_frame_cuts_the_feet)
{
    // The profile camera 2.24 m up (the x500 at 2 m), a 1.72 m person 1.0 m ahead: the feet are below the picture.
    const double pi = 3.14159265358979323846;
    CameraModel cam;
    cam.fx = cam.fy = 979.89;
    cam.mount_pitch_deg = -25.0;
    const double h = 2.24, person = 1.72, d = 1.0;
    const double dep_head = std::atan((h - person) / d) * 180.0 / pi;
    const double y1 = cam.cy + cam.fy * std::tan((dep_head + cam.mount_pitch_deg) * pi / 180.0);
    RangeParams rp;
    rp.person_height_m = person;
    RangeEstimate r = estimate_range(500, y1, 780, cam.height, h, 0.0, cam, rp);
    CHECK(r.source == "head");
    CHECK(near(r.range_m, d, 1e-6));                                // not the 1.8 m of the bottom row
    CHECK(ground_range_m(cam.height, h, 0.0, cam) > 1.7);
    // Lens only 0.2 m above the head: the head's row is not trusted, the old answer stands.
    r = estimate_range(500, y1, 780, cam.height, person + 0.2, 0.0, cam, rp);
    CHECK(r.source == "height");
}

TEST(follow_short_fit_sees_a_stop_at_once)
{
    // 2 s of walking away at 1 m/s seen from a still drone, then 0.6 s standing still.
    FollowParams slow;
    FollowParams quick = slow;
    quick.fast_window_s = 0.5;
    Follow a(slow), b(quick);
    Pose at;
    for (int i = 0; i <= 16; ++i) {
        at.t = i * 0.125;
        a.measure(at.t, 5.0 + at.t, 0.0, at);
        b.measure(at.t, 5.0 + at.t, 0.0, at);
    }
    for (int i = 1; i <= 5; ++i) {
        at.t = 2.0 + i * 0.125;
        a.measure(at.t, 7.0, 0.0, at);
        b.measure(at.t, 7.0, 0.0, at);
    }
    double n, e, vn, ve;
    a.target_at(at.t, n, e, vn, ve);
    CHECK(vn > 0.4);                                                // the 1.5 s fit still has the person walking
    b.target_at(at.t, n, e, vn, ve);
    CHECK(std::fabs(vn) < 0.1);                                     // the short fit has them standing
    CHECK(near(n, 7.0, 0.05));
    // Steady walking: the two fits agree, so the long (smoother) one is used and the answers match.
    Follow c(slow), d(quick);
    for (int i = 0; i <= 16; ++i) {
        at.t = i * 0.125;
        c.measure(at.t, 5.0 + at.t, 0.0, at);
        d.measure(at.t, 5.0 + at.t, 0.0, at);
    }
    double n2, e2, vn2, ve2;
    c.target_at(2.0, n, e, vn, ve);
    d.target_at(2.0, n2, e2, vn2, ve2);
    CHECK(near(vn, vn2, 1e-9) && near(n, n2, 1e-9));
}

TEST(follow_slow_correction_takes_out_a_steady_offset)
{
    // A still person read 0.15 m beyond the set distance, inside the dead band: the plain law does nothing.
    FollowParams fp;
    fp.standoff_m = 2.5;
    fp.deadband_m = 0.2;
    FollowParams fi = fp;
    fi.integral_gain = 0.3;
    Follow plain(fp), slow(fi);
    Pose at;
    FollowOut o, oi;
    for (int i = 0; i <= 80; ++i) {                                  // 4 s at 20 steps a second
        at.t = i * 0.05;
        plain.measure(at.t, 2.65, 0.0, at);
        slow.measure(at.t, 2.65, 0.0, at);
        o = plain.command(at.t, at, 0.0);
        oi = slow.command(at.t, at, 0.0);
    }
    CHECK(near(o.forward_m_s, 0.0, 1e-9));
    CHECK(oi.forward_m_s > 0.1);                                    // 0.3 x 0.15 m x 4 s = 0.18 m/s
    CHECK(oi.forward_m_s <= fi.integral_max_m_s + 1e-9);
    // The person is now inside the set distance: the correction must not keep pushing forward.
    for (int i = 81; i <= 100; ++i) {
        at.t = i * 0.05;
        slow.measure(at.t, 2.2, 0.0, at);
        oi = slow.command(at.t, at, 0.0);
    }
    CHECK(slow.integral() < 0.02);
    CHECK(oi.forward_m_s < 0.0);
}

TEST(range_feet_offset_and_width)
{
    const double pi = 3.14159265358979323846;
    CameraModel cam;
    cam.fx = cam.fy = 979.89;
    cam.mount_pitch_deg = -25.0;
    const double h = 2.24, person = 1.72, d = 2.5;
    auto row = [&](double drop_m, double dist) {
        return cam.cy + cam.fy * std::tan((std::atan(drop_m / dist) * 180.0 / pi + cam.mount_pitch_deg) * pi / 180.0);
    };
    RangeParams rp;
    rp.person_height_m = person;
    rp.feet_offset_m = 0.15;
    RangeEstimate r = estimate_range(560, row(h - person, d), 720, row(h, d), h, 0.0, cam, rp);
    CHECK(r.source == "ground");
    CHECK(near(r.range_m, d + 0.15, 1e-9));                         // the feet-row range, moved to the body
    CHECK(near(r.ground_m, d, 1e-9));                               // the log keeps the feet-row figure
    // Width: what a 0.5 m wide person 1.2 m away spans, and back again.
    const double mid = 0.55 * person;
    const double box_w = 0.5 * cam.fx / (1.2 * std::cos(25.0 * pi / 180.0) + (h - mid) * std::sin(25.0 * pi / 180.0));
    CHECK(near(width_range_m(box_w, 0.5, h, 0.0, cam, mid), 1.2, 1e-9));
    CHECK(near(width_from_range_m(box_w, 1.2, h, 0.0, cam, mid), 0.5, 1e-9));
    // Feet and head both cut by the frame, sides in view: the width gives the range once it is known.
    rp.person_width_m = 0.5;
    r = estimate_range(640 - box_w / 2, 0, 640 + box_w / 2, cam.height, h, 0.0, cam, rp);
    CHECK(r.source == "width");
    CHECK(near(r.range_m, 1.2, 1e-6));
    rp.person_width_m = 0.0;                                         // not learned yet: the old answer
    r = estimate_range(640 - box_w / 2, 0, 640 + box_w / 2, cam.height, h, 0.0, cam, rp);
    CHECK(r.source == "height");
}

TEST(height_from_the_picture)
{
    const double pi = 3.14159265358979323846;
    CameraModel cam;
    cam.fx = cam.fy = 979.89;
    cam.mount_pitch_deg = -25.0;
    const double h = 2.24, person = 1.72, d = 2.5;
    auto row = [&](double drop_m, double pitch) {
        return cam.cy + cam.fy * std::tan((std::atan(drop_m / d) * 180.0 / pi + pitch + cam.mount_pitch_deg) * pi / 180.0);
    };
    CHECK(near(VisualHeight::camera_height_m(row(h - person, 0.0), row(h, 0.0), person, 0.0, cam), h, 1e-9));
    CHECK(near(VisualHeight::camera_height_m(row(h - person, -5.0), row(h, -5.0), person, -5.0, cam), h, 1e-9));  // nose down 5
    CHECK(VisualHeight::camera_height_m(400, 402, person, 0.0, cam) < 0);     // no span: no height
    // The autopilot reads 0.5 m too high: the difference settles there, and one wild box does not move it.
    VisualHeight vh;
    CHECK(near(vh.bias_m(), 0.0, 1e-12));
    for (int i = 0; i < 200; ++i) {
        vh.update(i * 0.05, h + 0.5, h);
    }
    CHECK(near(vh.bias_m(), 0.5, 1e-6));
    vh.update(10.05, h + 0.5, h - 1.5);
    CHECK(near(vh.bias_m(), 0.5, 1e-6));
    // A slow drift is followed: after 20 s at 1 cm a second the estimate is within a few centimetres.
    for (int i = 0; i < 400; ++i) {
        vh.update(10.1 + i * 0.05, h + 0.5 + 0.01 * i * 0.05, h);
    }
    CHECK(vh.bias_m() > 0.65 && vh.bias_m() < 0.71);
}

TEST(follow_keeps_braking_room)
{
    // A person 2.5 m ahead walking away at 1.5 m/s: the plain law matches their speed.
    FollowParams fp;
    fp.standoff_m = 2.5;
    fp.max_forward_m_s = 2.5;
    FollowParams fb = fp;
    fb.brake_floor_m = 1.3;                                          // 2 m/s2, 0.5 s to react
    Pose at;
    Follow plain(fp), safe(fb);
    for (int i = 0; i <= 16; ++i) {
        at.t = i * 0.125;
        at.north_m = 1.5 * at.t;
        plain.measure(at.t, 2.5, 0.0, at);
        safe.measure(at.t, 2.5, 0.0, at);
    }
    CHECK(near(plain.command(at.t, at, 0.0).forward_m_s, 1.5, 1e-6));
    // With braking room: sqrt(2 x 2 x 1.2) - 2 x 0.5 = 1.19 m/s at most from 2.5 m.
    CHECK(near(safe.command(at.t, at, 0.0).forward_m_s, std::sqrt(4.8) - 1.0, 1e-6));
    // Inside the floor the answer is to back away, whatever the person's speed.
    Follow close(fb);
    for (int i = 0; i <= 16; ++i) {
        at.t = i * 0.125;
        at.north_m = 1.5 * at.t;
        close.measure(at.t, 1.2, 0.0, at);
    }
    CHECK(close.command(at.t, at, 0.0).forward_m_s < -0.4);
}

TEST(follow_holds_instead_of_backing_from_a_departing_person)
{
    // 1.2 m from a person walking away at 1 m/s, inside the 1.3 m braking floor: the plain law backs away; with the
    // departing hold the drone holds (no backward command), and still backs from a person who is not moving away.
    FollowParams fb;
    fb.standoff_m = 2.5;
    fb.gain = 0.8;
    fb.max_backward_m_s = 1.5;
    fb.brake_floor_m = 1.3;
    FollowParams fh = fb;
    fh.depart_hold_m_s = 0.2;
    Pose at;
    Follow back(fb), hold(fh), still(fh);
    for (int i = 0; i <= 16; ++i) {
        at.t = i * 0.125;
        at.north_m = 1.0 * at.t;
        back.measure(at.t, 1.2, 0.0, at);
        hold.measure(at.t, 1.2, 0.0, at);
    }
    CHECK(back.command(at.t, at, 0.0).forward_m_s < -0.4);
    CHECK(hold.command(at.t, at, 0.0).forward_m_s >= 0.0);
    Pose fixed;
    for (int i = 0; i <= 16; ++i) {
        fixed.t = i * 0.125;
        still.measure(fixed.t, 1.2, 0.0, fixed);
    }
    CHECK(still.command(fixed.t, fixed, 0.0).forward_m_s < -0.4);
}

TEST(follow_keeps_the_speed_of_a_person_setting_off)
{
    // The drone holds 1.2 m from a person (well inside the 2.5 m standoff) who stood still and now speeds up away from it:
    // with the fade alone their speed is faded out; with ff_rise_m_s it is added while it rises.
    FollowParams fp;
    fp.standoff_m = 2.5;
    fp.gain = 0.8;
    fp.ff_fade_m = 0.5;
    fp.ff_fade_start_m = 0.3;
    FollowParams fr = fp;
    fr.ff_rise_m_s = 0.2;
    Follow fade(fp), rise(fr);
    Pose at;
    double pos = 1.2, v = 0.0, last_fade = 0.0, last_rise = 0.0;
    for (int i = 0; i <= 20; ++i) {   // to 2.5 s: 1 s after setting off, the gap still inside the fade
        at.t = i * 0.125;
        if (at.t > 1.5) {
            v = std::min(1.2, v + 2.0 * 0.125);   // sets off at 2 m/s2
        }
        pos += v * 0.125;
        fade.measure(at.t, pos, 0.0, at);
        rise.measure(at.t, pos, 0.0, at);
        last_fade = fade.command(at.t, at, 0.0).forward_m_s;
        const FollowOut ro = rise.command(at.t, at, 0.0);
        last_rise = ro.forward_m_s;
    }
    CHECK(last_rise > last_fade + 0.3);
}

TEST(follow_drops_the_targets_speed_inside_the_standoff)
{
    // A person 2.5 m ahead walking away at 1 m/s, the drone keeping pace, then the person stops and the drone has
    // closed to 1.9 m: the fit still holds most of the walking speed.
    FollowParams fp;
    fp.standoff_m = 2.5;
    fp.deadband_m = 0.2;
    fp.gain = 0.8;
    fp.max_backward_m_s = 1.5;
    Follow f(fp);
    FollowParams fade = fp;
    fade.ff_fade_m = 0.5;
    Follow g(fade);
    Pose at;
    for (int i = 0; i <= 16; ++i) {                                  // 2 s of walking, drone 2.5 m behind throughout
        at.t = i * 0.125;
        at.north_m = 1.0 * at.t;
        f.measure(at.t, 2.5, 0.0, at);
        g.measure(at.t, 2.5, 0.0, at);
    }
    for (int i = 1; i <= 5; ++i) {                                   // person stopped at 4.5 m north; the drone flies on
        at.t = 2.0 + i * 0.125;
        at.north_m = 2.0 + 0.95 * i * 0.125;
        f.measure(at.t, 4.5 - at.north_m, 0.0, at);
        g.measure(at.t, 4.5 - at.north_m, 0.0, at);
    }
    const FollowOut old = f.command(at.t, at, 0.0), now = g.command(at.t, at, 0.0);
    CHECK(old.target_along_m_s > 0.5);                               // the fit has not caught up with the stop
    CHECK(old.forward_m_s > 0.3);                                    // old law: still flying at the person
    CHECK(now.forward_m_s <= 0.0);                                   // with the fade: no forward speed inside the standoff
}

TEST(range_estimate_cross_check)
{
    CameraModel cam;
    RangeParams rp;
    const double h = 5.0, d = 9.0;
    const double y2 = cam.cy + cam.fy * h / d, y1 = y2 - cam.fy * 1.8 / d;
    RangeEstimate r = estimate_range(600, y1, 660, y2, h, 0.0, cam, rp);
    CHECK(r.source == "ground");
    CHECK(near(r.range_m, 9.0, 1e-9));
    // Lower 40% of the person hidden (box ends at the knees): the ground range reads long, the check refuses it.
    const double y2_hidden = y2 - 0.4 * (y2 - y1);
    r = estimate_range(600, y1, 660, y2_hidden, h, 0.0, cam, rp);
    CHECK(r.source == "disagree");
    CHECK(r.range_m < 0);
    // Feet below the bottom of the picture (2 m away): a range no further than the bottom row's ground.
    r = estimate_range(500, 300, 780, cam.height, h, 0.0, cam, rp);
    CHECK(r.source == "height");
    CHECK(r.range_m > 0 && r.range_m <= ground_range_m(cam.height, h, 0.0, cam) + 1e-9);
    // Head cut by the top edge, feet in view: ground only.
    r = estimate_range(600, 0, 660, y2, h, 0.0, cam, rp);
    CHECK(r.source == "ground_only");
    CHECK(near(r.range_m, 9.0, 1e-9));
}

TEST(pose_history_unwraps_and_interpolates)
{
    PoseHistory ph(3.0);
    Pose a;
    a.t = 1.0;
    a.yaw_deg = 179.0;
    a.north_m = 0.0;
    ph.add(a);
    Pose b = a;
    b.t = 1.1;
    b.yaw_deg = -179.0;   // crossed +-180: stored as 181
    b.north_m = 1.0;
    ph.add(b);
    Pose m;
    CHECK(ph.at(1.05, m));
    CHECK(near(m.yaw_deg, 180.0, 1e-9));
    CHECK(near(m.north_m, 0.5, 1e-9));
    CHECK(ph.at(1.3, m) && near(m.yaw_deg, 181.0, 1e-9));           // just past the end: last sample
    CHECK(!ph.at(2.0, m));                                          // too far past
    Pose latest;
    CHECK(ph.latest(latest) && near(latest.yaw_deg - a.yaw_deg, 2.0, 1e-9));
}

namespace {
// Feed a target walking along north at speed v (starting dist0 ahead of a drone at the origin facing north) for 2 s.
Follow walked(double dist0, double v, const FollowParams& fp)
{
    Follow f(fp);
    Pose at;
    for (int i = 0; i <= 16; ++i) {
        const double t = i * 0.125;
        at.t = t;
        f.measure(t, dist0 + v * t, 0.0, at);
    }
    return f;
}
} // namespace

TEST(follow_holds_standoff_and_matches_a_walking_target)
{
    FollowParams fp;                // standoff 9, gain 0.4, deadband 0.5
    Pose now;
    now.t = 2.0;
    FollowOut o = walked(9.0, 0.0, fp).command(2.0, now, 0.0);
    CHECK(o.active);
    CHECK(near(o.forward_m_s, 0.0, 1e-9));                          // still target at the standoff: stay
    o = walked(12.0, 0.0, fp).command(2.0, now, 0.0);
    CHECK(near(o.forward_m_s, 0.4 * 2.5, 1e-9));                    // 3 m too far, 0.5 m deadband
    o = walked(7.0, 1.0, fp).command(2.0, now, 0.0);               // walking away at 1 m/s, now 9 m off
    CHECK(near(o.target_along_m_s, 1.0, 1e-6));
    CHECK(near(o.range_now_m, 9.0, 1e-6));
    CHECK(near(o.forward_m_s, 1.0, 1e-6));                          // matches its speed
    o = walked(5.0, 0.0, fp).command(2.0, now, 0.0);
    CHECK(near(o.forward_m_s, -0.5, 1e-9));                         // too close: back off, capped
}

TEST(follow_no_forward_off_centre_or_without_range)
{
    FollowParams fp;
    Pose now;
    now.t = 2.0;
    const Follow far = walked(14.0, 0.0, fp);
    CHECK(far.command(2.0, now, 0.6).forward_m_s == 0.0);           // target at 0.6 off centre: no forward
    CHECK(near(far.command(2.0, now, 0.4).forward_m_s, 0.4 * 4.5 * 0.5, 1e-9));  // halfway: half of 1.8 m/s
    const Follow near_one = walked(5.0, 0.0, fp);
    CHECK(near(near_one.command(2.0, now, 0.8).forward_m_s, -0.5, 1e-9));  // backing off is never scaled down
    const FollowOut stale = far.command(3.0, now, 0.0);             // last range 1 s old
    CHECK(!stale.active);
    CHECK(stale.forward_m_s == 0.0);
}

TEST(follow_leaves_out_a_jump_no_walker_could_make)
{
    FollowParams fp;
    Follow f = walked(9.0, 0.0, fp);             // still target 9 m ahead, positions up to t = 2 s
    Pose at;
    at.t = 2.1;
    CHECK(!f.measure(2.1, 17.0, 0.0, at));         // 8 m further in 0.1 s: someone behind, left out
    CHECK(f.measure(2.2, 9.1, 0.0, at));           // the target again: accepted
    double n, e, vn, ve;
    CHECK(f.target_at(2.2, n, e, vn, ve) && n < 9.5);
    // Only far positions for longer than gate_reset_s: the fit starts again from them.
    bool last = false;
    for (int i = 1; i <= 14; ++i) {
        last = f.measure(2.2 + 0.125 * i, 17.0, 0.0, at);
    }
    CHECK(last);
    CHECK(f.target_at(4.0, n, e, vn, ve) && n > 16.0);
}

TEST(lock_doubt_lowers_evidence_but_keeps_the_lock)
{
    LockManager lm;
    IdScores yes;
    yes.valid = true;
    yes.p_target = 0.9;
    yes.p_not = 0.05;
    yes.p_cant = 0.05;
    for (int i = 0; i < 10; ++i) {
        lm.add_evidence(1, yes, i * 0.1);
        lm.decide({1}, i * 0.1);
    }
    CHECK(lm.locked() && lm.locked_id() == 1 && lm.evidence(1) > 4.0);
    lm.take_event();
    lm.doubt(1);
    CHECK(near(lm.evidence(1), 0.0));
    CHECK(lm.take_event().find("doubt 1") != std::string::npos);
    lm.decide({1}, 1.1);
    CHECK(lm.locked() && lm.locked_id() == 1);     // still locked until clear "not target" answers
    IdScores no;
    no.valid = true;
    no.p_target = 0.05;
    no.p_not = 0.9;
    no.p_cant = 0.05;
    lm.add_evidence(1, no, 1.2);
    lm.add_evidence(1, no, 1.3);
    lm.decide({1}, 1.3);
    CHECK(!lm.locked());                           // two clear answers now drop it (from +8 it took about five)
}

TEST(follow_target_position_uses_heading_and_bearing)
{
    FollowParams fp;
    Follow f(fp);
    Pose at;
    at.north_m = 10.0;
    at.east_m = 5.0;
    at.yaw_deg = 90.0;            // facing east
    f.measure(1.0, 8.0, 0.0, at); // straight ahead 8 m: (10, 13)
    double n, e, vn, ve;
    CHECK(f.target_at(1.0, n, e, vn, ve));
    CHECK(near(n, 10.0, 1e-9) && near(e, 13.0, 1e-9));
    Follow g(fp);
    g.measure(1.0, 8.0, 45.0, at); // 45 degrees right of east: 8 m ahead, 8 m to the right (south)
    CHECK(g.target_at(1.0, n, e, vn, ve));
    CHECK(near(n, 2.0, 1e-9) && near(e, 13.0, 1e-9));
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

TEST(tracker_knows_a_person_again_after_the_top_of_the_picture_cut_them)
{
    // From the early losses of 2026-12-12: a far person 190 px tall, the nose dips and only their lower 89 px show at the
    // top of the picture, two frames with nothing, then the whole person again.
    const auto box = [](double y1, double y2) { return Detection{Box{610, y1, 675, y2}, 0.9}; };
    for (const bool on : {false, true}) {
        TrackerParams p;
        p.image_h = on ? 960.0 : 0.0;
        Tracker tk(p);
        double t = 0.0;
        for (int i = 0; i < 6; ++i, t += 0.16) {
            tk.update({box(75, 265)}, t);
        }
        const int id = tk.tracks().front().id;
        double bottom = 265.0;       // the node moves the tracks by what the nose's dip moves the picture
        for (const auto& b : {box(16, 206), box(2, 125), box(0, 89)}) {
            tk.shift(0.0, b.box.y2 - bottom);
            bottom = b.box.y2;
            tk.update({b}, t);
            t += 0.16;
        }
        const bool kept = tk.find(id) && tk.find(id)->matched;
        tk.update({}, t);
        tk.update({}, t + 0.16);
        tk.shift(0.0, 202.0 - bottom);
        tk.update({box(30, 202)}, t + 0.32);
        if (on) {
            CHECK(kept && tk.find(id)->matched);
        } else {
            CHECK(!tk.find(id)->matched);
        }
        // Found again while still cut, more of them showing (48 px, then 75): the same person too.
        Tracker part(p);
        for (int i = 0; i < 4; ++i) {
            part.update({box(40, 230)}, 0.16 * i);
        }
        const int pid = part.tracks().front().id;
        double was = 230.0, pt = 0.64;         // going out of the top a little at a time, as it does
        for (const double b : {125.0, 85.0, 47.0, 78.0}) {
            part.shift(0.0, b - was);
            part.update({box(0, b)}, pt);
            was = b;
            pt += 0.16;
        }
        CHECK(!on || part.find(pid)->matched);
        // a much shorter person at the same place is still someone else
        Tracker other(p);
        other.update({box(0, 89)}, 0.0);
        other.update({}, 0.2);
        CHECK(other.tracks().front().whole_h == (on ? 0.0 : 89.0));
    }
}

TEST(tracker_keeps_the_number_when_a_box_jumps_sideways)
{
    // The early loss of 2026-12-11: a person 70 px wide and 200 px high, their box jumping 60 px to one side between two
    // frames (no overlap worth the name), used to get a new number.
    const auto box = [](double cx, double h) { return Detection{Box{cx - 35, 600 - h / 2, cx + 35, 600 + h / 2}, 0.9}; };
    for (const double gate : {0.0, 0.4}) {
        TrackerParams p;
        p.first_miss_gate_h = gate;
        Tracker tk(p);
        for (int i = 0; i < 8; ++i) {
            tk.update({box(500, 200)}, 0.15 * i);
        }
        const int id = tk.tracks().front().id;
        tk.update({box(435, 200)}, 1.2);
        CHECK((tk.tracks().size() == 1 && tk.tracks().front().id == id) == (gate > 0.0));
    }
    // Someone of another height there, or two free boxes: not taken.
    for (const auto& dets : {std::vector<Detection>{box(435, 120)}, std::vector<Detection>{box(435, 200), box(570, 200)}}) {
        TrackerParams p;
        p.first_miss_gate_h = 0.4;
        Tracker tk(p);
        for (int i = 0; i < 8; ++i) {
            tk.update({box(500, 200)}, 0.15 * i);
        }
        const int id = tk.tracks().front().id;
        tk.update(dets, 1.2);
        CHECK(!tk.find(id)->matched);
    }
}

TEST(tracker_keeps_somebody_whose_legs_go_behind_a_wall)
{
    // low20 flight 3 (2026-12-19): 157 px wide, the head's row 545; the wall leaves 137 px of 534 from one picture to the next.
    const auto person = [](double cx, double top, double w, double h) { return Detection{Box{cx - w / 2, top, cx + w / 2, top + h}, 0.9}; };
    const auto walked = [&](bool on) {
        TrackerParams p;
        p.first_miss_gate_h = 0.4;
        p.same_head = on;
        Tracker tk(p);
        for (int i = 0; i < 20; ++i) {
            tk.update({person(463, 545, 157, 534)}, i / 15.0);
        }
        return tk;
    };
    for (const bool on : {false, true}) {
        Tracker tk = walked(on);
        const int id = tk.tracks().front().id;
        tk.update({person(469, 515, 157, 137)}, 20 / 15.0);
        CHECK(tk.find(id)->matched == on);
        if (on) {
            // the box's middle jumped up by 230 px; they did not: the next pictures are found where they are
            for (int i = 21; i < 40; ++i) {
                tk.update({person(470, 520, 160, 150)}, i / 15.0);
                CHECK(tk.tracks().size() == 1 && tk.find(id)->matched);
            }
            CHECK(std::fabs(tk.find(id)->predicted().y1 - 520) < 5);
            tk.update({person(470, 530, 157, 540)}, 40 / 15.0);      // and out from behind it
            CHECK(tk.tracks().size() == 1 && tk.find(id)->matched);
        }
    }
    // not somebody else: a narrower person farther off, one a step to the side, one whose head is lower, or two it could be
    for (const auto& dets : {std::vector<Detection>{person(463, 545, 90, 250)}, std::vector<Detection>{person(540, 545, 157, 137)}, std::vector<Detection>{person(463, 700, 157, 200)},
                             std::vector<Detection>{person(440, 545, 157, 137), person(490, 545, 157, 150)}}) {
        Tracker tk = walked(true);
        const int id = tk.tracks().front().id;
        tk.update(dets, 20 / 15.0);
        CHECK(!tk.find(id)->matched);
    }
    // nor after a second without a box
    Tracker late = walked(true);
    const int id = late.tracks().front().id;
    for (int i = 20; i < 35; ++i) {
        late.update({}, i / 15.0);
    }
    late.update({person(463, 545, 157, 137)}, 35 / 15.0);
    CHECK(!late.find(id)->matched);
}

TEST(shoulders_tell_that_the_wearer_turned_round)
{
    // looks every 0.133 s: left and right shoulder in the picture, how sure, shoulder to shoulder over shoulders to hips
    TurnedRoundParams p;
    p.back_m_s = 2.0;
    p.climb_within_m = 3.0;
    TurnedRound r(p);
    double t = 0;
    const auto look = [&](double l, double rr, double wide) { r.see(t += 0.133, l, rr, 0.9, wide); };
    for (int i = 0; i < 12; ++i) {
        look(440, 540, 0.75);                       // their back: nothing to say
        CHECK(r.limit(t, 2.2, 4.0) == 2.2);
    }
    look(480, 500, 0.15);
    CHECK(r.limit(t, 2.2, 4.0) == 2.2);             // one look side-on may be a slip
    look(495, 488, 0.12);
    CHECK(r.limit(t, 2.2, 4.0) == 0.0);             // a corner, or half a turn: no further forwards
    CHECK(r.limit(t, -1.0, 4.0) == -1.0);           // never slower backwards than wanted
    CHECK(r.limit(t, 2.2, 6.0) == 2.2);             // far away it does not matter
    CHECK(!r.climb(t, 2.5));
    look(530, 450, 0.7);
    CHECK(r.limit(t, 2.2, 4.0) == -2.0);            // their front: back
    CHECK(r.climb(t, 2.5) && !r.climb(t, 3.5));
    for (int i = 0; i < 12; ++i) {
        look(540, 440, 0.75);
    }
    CHECK(r.limit(t, 2.2, 4.0) == 2.2);             // over; somebody who faces the drone all along is no turn
    CHECK(!r.climb(t, 2.5));
    TurnedRound off;                                // off unless asked for
    for (const double l : {440., 440., 440., 440., 490., 530., 540.}) {
        off.see(t += 0.133, l, 980 - l, 0.9, l == 490. ? 0.1 : 0.7);
    }
    CHECK(off.limit(t, 2.2, 3.0) == 2.2 && !off.climb(t, 2.0));
}

TEST(tracker_one_person_found_twice_as_the_wall_comes_in)
{
    const auto box = [](double cx, double top, double w, double h) { return Detection{Box{cx - w / 2, top, cx + w / 2, top + h}, 0.9}; };
    // low27 flight 2: whole and the part over the wall in one picture, then the part alone
    // low25 flight 2: a box that begins at their chest and the part over the wall in one picture, then the part alone
    for (const auto& twice : {std::vector<Detection>{box(477, 468, 147, 515), box(477, 470, 147, 121)}, std::vector<Detection>{box(462, 604, 134, 335), box(467, 453, 140, 114)}}) {
        TrackerParams p;
        p.first_miss_gate_h = 0.4;
        p.same_head = true;
        Tracker tk(p);
        double t = 0;
        for (int i = 0; i < 20; ++i, t += 1 / 15.0) {
            tk.update({box(470, 460, 148, 500)}, t);
        }
        const int id = tk.tracks().front().id;
        tk.update(twice, t);
        CHECK(tk.find(id)->matched);
        for (int i = 0; i < 20; ++i) {
            tk.update({box(468, 470 + i, 150, 120)}, t += 1 / 15.0);
            CHECK(tk.find(id) && tk.find(id)->matched);
        }
    }
    // two people side by side stay two
    TrackerParams p;
    p.same_head = true;
    Tracker two(p);
    for (int i = 0; i < 10; ++i) {
        two.update({box(400, 460, 148, 500), box(560, 465, 150, 495)}, i / 15.0);
    }
    CHECK(two.tracks().size() == 2);
}

TEST(steps_aside_for_a_wearer_who_comes_back)
{
    TurnedRoundParams p;
    p.aside_m_s = 1.5;
    p.aside_s = 1.6;
    for (const double x : {0.2, -0.2}) {
        TurnedRound r(p);
        double t = 0, furthest = 0, moved = 0;
        const auto step = [&](double left, double wide) {
            r.see(t, left, 980 - left, 0.9, wide);
            for (int i = 0; i < 3; ++i, t += 0.05) {
                const double v = r.aside(t, 0.05, i ? x : -x, 3.0);      // they cross the middle of the picture meanwhile: no going to and fro
                furthest = std::fabs(v) > std::fabs(furthest) ? v : furthest;
                moved += v * 0.05;
            }
        };
        for (int i = 0; i < 10; ++i) {
            step(440, 0.7);
        }
        CHECK(furthest == 0.0);                                          // their back: stay
        step(492, 0.1);
        step(492, 0.1);
        CHECK(furthest == 0.0);                                          // a corner is no reason
        for (int i = 0; i < 20; ++i) {
            step(540, 0.7);
        }
        CHECK(near(std::fabs(furthest), 1.5, 1e-9) && std::fabs(moved) > 1.8 && std::fabs(moved) < 2.8);
        CHECK(moved * furthest > 0 && r.aside(t, 0.05, x, 3.0) == 0.0);  // one way, and over
        CHECK(r.limit(t, 2.0, 3.0) == 2.0);
    }
    TurnedRoundParams q;
    q.up_m = 0.8;
    TurnedRound u(q);
    double tu = 0;
    for (const double l : {440., 440., 440., 440., 492., 492.}) {
        u.see(tu += 0.13, l, 980 - l, 0.9, l == 492. ? 0.1 : 0.7);
        CHECK(u.up(tu, 2.5) == 0.0);                                     // not for their back, nor a corner
    }
    u.see(tu += 0.13, 540, 440, 0.9, 0.7);
    CHECK(u.up(tu, 4.0) == 0.0);                                         // not near enough yet
    CHECK(u.up(tu + 0.2, 2.5) == 0.8 && u.up(tu + 1.0, -1.0) == 0.8);    // up, also while they are out of view under it
    CHECK(u.up(tu + 2.0, 2.5) == 0.0);                                   // and by itself down again, once a turn
    TurnedRound far(p);
    double t = 0;
    for (const double l : {440., 440., 440., 440., 492., 540., 540.}) {
        far.see(t += 0.13, l, 980 - l, 0.9, l == 492. ? 0.1 : 0.7);
    }
    CHECK(far.aside(t, 0.05, 0.1, 7.0) == 0.0);                          // far away: no need
}

TEST(somebody_in_view_is_not_turned_away_from)
{
    FindAgain f;
    CHECK(!f.stay_with(0.0, -1, 4.0) && !f.stay_with(0.0, 7, 0.0));      // nobody there; off
    CHECK(f.stay_with(1.0, 7, 4.0) && f.stay_with(4.9, 7, 4.0) && !f.stay_with(5.1, 7, 4.0));
    CHECK(f.stay_with(5.2, 8, 4.0));                                    // another one gets their own time
    CHECK(!f.stay_with(5.3, -1, 4.0) && f.stay_with(5.4, 7, 4.0));      // and so does the first, seen anew
}

TEST(out_of_view_they_walk_on)
{
    WalkOnParams p;
    p.rate_deg_s = 90.0;
    // the drone at (0, 0) looking north; they come at it from 3 m north at 1.3 m/s, a little to its right, and are lost at 1.2 m
    for (const double side : {0.3, -0.3}) {
        WalkOn w(p);
        double t = 0.0, n = 3.0, rate = 0.0;
        for (; n > 1.2; t += 1 / 15.0, n -= 1.3 / 15.0) {
            w.seen(t, n, side);
        }
        double gn = 0, ge = 0;
        CHECK(w.guess(t + 1.7, gn, ge) && near(gn, n - 1.3 * 2.0, 0.15) && near(ge, side, 0.05));
        // turned by what it asks for, it has them in front once they are past, the shorter way and without going to and fro
        double yaw = 0.0, turned = 0.0;
        for (double s = 0.1; s < 3.6; s += 0.05) {
            if (!w.turn(t + s, 0.0, 0.0, yaw, rate)) {
                break;
            }
            CHECK(rate * side >= -1e-9 || std::fabs(rate) < 25.0);
            yaw += rate * 0.05;
            turned += std::fabs(rate) * 0.05;
        }
        const double there = std::atan2(side, n - 1.3 * 3.5) * 180.0 / 3.14159265358979323846;
        CHECK(std::fabs(std::remainder(yaw - there, 360.0)) < 15.0 && turned < 200.0);
        CHECK(!w.turn(t + 5.5, 0.0, 0.0, yaw, rate));       // there, and nobody: now the look right round
    }
    // somebody who stood is looked for where they stood; long ago is no guess; off by default
    WalkOn still(p);
    for (int i = 0; i < 15; ++i) {
        still.seen(i / 15.0, 2.0, 2.0 + 0.01 * (i % 2));
    }
    double rate = 0, n = 0, e = 0;
    CHECK(still.guess(3.0, n, e) && near(n, 2.0, 0.05) && near(e, 2.0, 0.1));
    CHECK(still.turn(1.1, 0.0, 0.0, 0.0, rate) && rate > 80.0);
    CHECK(!still.turn(9.0, 0.0, 0.0, 0.0, rate));
    WalkOn off;
    off.seen(0.0, 1.0, 1.0);
    CHECK(!off.turn(0.1, 0.0, 0.0, 0.0, rate));
}

TEST(half_hidden_an_answer_against_them_counts_less)
{
    // 50 s behind a wall: "can't tell" 0.86, "not target" 0.11, "target" 0.03 (low20 flight 5, 2026-12-19)
    LockParams p;
    p.per_second = true;
    p.cap = 20;
    p.clip_neg = 1.5;
    p.drop_at = -6;
    IdScores yes, half;
    yes.p_target = 1.0, yes.p_not = 0.0, yes.p_cant = 0.0, yes.valid = true;
    half.p_target = 0.03, half.p_not = 0.11, half.p_cant = 0.86, half.valid = true;
    double left[2] = {0, 0};
    for (const int k : {0, 1}) {
        LockManager lm(p);
        double t = 0;
        for (; t < 8; t += 1 / 15.0) {
            lm.add_evidence(1, yes, t);
        }
        for (; t < 58; t += 1 / 15.0) {
            lm.add_evidence(1, half, t, k ? 0.25 : 1.0);
        }
        left[k] = lm.evidence(1);
        lm.add_evidence(1, yes, t, k ? 0.25 : 1.0);      // an answer for them always counts in full
        CHECK(lm.evidence(1) > left[k]);
    }
    CHECK(left[0] < p.drop_at && left[1] > p.drop_at + 3.0);     // let go of before; kept now
}

TEST(tracker_shift_keeps_a_small_person_through_a_camera_tip)
{
    // A distant person (80 px tall) at the Pi's frame rate; the camera tips and the whole picture moves 60 px down.
    Tracker without, with;
    for (int i = 0; i < 10; ++i) {
        without.update({det(600, 700, 80)}, i * 0.13);
        with.update({det(600, 700, 80)}, i * 0.13);
    }
    without.update({det(600, 760, 80)}, 10 * 0.13);
    with.shift(0.0, 60.0);
    with.update({det(600, 760, 80)}, 10 * 0.13);
    CHECK(!without.find(1)->matched);                 // overlap too small: the old track misses its box
    CHECK(with.find(1) && with.find(1)->matched);     // shifted first: same track
    CHECK(with.tracks().size() == 1);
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
    CHECK(p && !p->boxes);
    const auto with = parse_frame_header(pack_frame_header(1280, 960, 7, 1.0, true).data());
    CHECK(with && with->boxes && with->payload == 1280u * 960u * 3u / 2u);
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

namespace {
// A far person standing still while a nearer, taller person walks across in front of them (problem L10, round R009).
// As the nearer person comes over them the detector boxes only the part still showing (the top, shrinking), then
// nothing, then the whole person again at once. Returns {the far person's track number at the end is the one they
// started with, the number of tracks at the end}.
std::pair<bool, std::size_t> crossing_with_a_showing_part(double guard_s)
{
    TrackerParams p;
    p.cover_guard_s = guard_s;
    Tracker tk(p);
    int far_id = -1;
    bool same = false;
    for (int f = 0; f < 120; ++f) {
        const double near_x = 250 + 7.0 * f;
        const double dx = near_x - 610.0;
        std::vector<Detection> d{det(near_x, 290, 330)};
        const double c = std::clamp((108.0 - std::fabs(dx)) / 84.0, 0.0, 1.0);  // share of the far person's width covered
        if (c < 0.15 || (dx > 0 && c < 0.85)) {
            d.push_back(det(610, 200, 210));                    // the whole person
        } else if (c < 0.85) {
            const double h = 210.0 * (1.0 - 0.55 * c);          // the top part still showing
            d.push_back(det(610, 95.0 + 0.5 * h, h));
        }
        tk.update(d, f / 30.0);
        if (f == 5) {
            for (const auto& tr : tk.tracks()) {
                if (tr.last_box.h() < 250) {
                    far_id = tr.id;
                }
            }
        }
    }
    for (const auto& tr : tk.tracks()) {
        if (tr.id == far_id) {
            same = tr.matched && tr.last_box.h() > 190.0;
        }
    }
    return {same, tk.tracks().size()};
}
} // namespace

TEST(tracker_covered_person_keeps_their_number_when_only_a_part_shows)
{
    const auto with = crossing_with_a_showing_part(2.0);
    CHECK(with.first);            // the same track has the whole person again
    CHECK(with.second == 2);      // and the showing part started no track of its own
    // Without the guard the track follows the shrinking part and cannot take the whole box back: a new number.
    const auto without = crossing_with_a_showing_part(0.0);
    CHECK(!without.first || without.second > 2);
}

TEST(tracker_cover_guard_leaves_an_uncovered_person_alone)
{
    // Nobody in front: a box that shrinks by a quarter (the person crouches, or the drone backs off) is followed.
    Tracker tk;
    int f = 0;
    for (; f < 30; ++f) {
        tk.update({det(600, 400, 200)}, f / 30.0);
    }
    for (int k = 1; k <= 20; ++k, ++f) {
        tk.update({det(600, 400, 200.0 - 2.5 * k)}, f / 30.0);
    }
    CHECK(tk.tracks().size() == 1 && tk.tracks()[0].id == 1 && tk.tracks()[0].matched);
    CHECK(tk.tracks()[0].predicted().h() < 170.0);
}

TEST(tracker_cover_guard_lapses_when_two_people_stay_overlapped)
{
    // Two people walking together, the farther one always partly behind the nearer: after cover_guard_s the farther
    // one's box may shrink like anyone's (the guard is for a crossing, about a second).
    Tracker tk;
    int f = 0;
    for (; f < 75; ++f) {  // 2.5 s side by side
        tk.update({det(500, 300, 300), det(540, 250, 200)}, f / 30.0);
    }
    int far_id = -1;
    for (const auto& tr : tk.tracks()) {
        if (tr.last_box.h() < 250) {
            far_id = tr.id;
            CHECK(tr.covered);
        }
    }
    for (int k = 1; k <= 20; ++k, ++f) {
        tk.update({det(500, 300, 300), det(540, 250, 200.0 - 2.5 * k)}, f / 30.0);
    }
    const Track* far = tk.find(far_id);
    CHECK(far && far->matched && far->predicted().h() < 170.0);
    CHECK(tk.tracks().size() == 2);
}

TEST(torso_box_is_the_upper_body_and_the_more_certain_answer_counts)
{
    const Box b{100, 200, 300, 700};               // 500 px tall
    const Box t = torso_box(b);
    CHECK(t.x1 == 100 && t.x2 == 300 && std::fabs(t.y1 - 250) < 1e-9 && std::fabs(t.y2 - 490) < 1e-9);
    IdScores whole{0.02, 0.03, 0.95, true}, torso{0.90, 0.05, 0.05, true}, none{};
    CHECK(more_certain(whole, torso).p_target == 0.90);     // the torso reads the print: it speaks
    CHECK(more_certain(whole, none).p_cant == 0.95);        // no torso answer: the whole person's
    CHECK(more_certain(none, torso).p_target == 0.90);
    // when_unsure: only a clear "target" from the torso, only where the whole person reads "can't tell"
    IdScores torso_not{0.05, 0.85, 0.10, true}, whole_not{0.05, 0.90, 0.05, true};
    CHECK(torso_when_unsure(whole, torso).p_target == 0.90);          // back view: the torso settles it
    CHECK(torso_when_unsure(whole, torso_not).p_cant == 0.95);        // torso says not target: ignored
    CHECK(torso_when_unsure(whole_not, torso).p_not == 0.90);         // a clear whole-person answer stands
}

TEST(bearing_takes_the_lens_tilt_into_account)
{
    CameraModel cam;
    cam.fx = cam.fy = 979.89;
    cam.mount_pitch_deg = -25.0;
    const double ex = 0.5;                                   // a quarter of the picture right of the centre
    const double level = bearing_deg(ex, cam);
    CHECK(std::fabs(bearing_deg(ex, cam, -1.0) - level) < 1e-12);                     // no row: the level form
    const double centre_row = bearing_deg(ex, cam, cam.cy, 0.0);
    CHECK(centre_row > level * 1.05 && centre_row < level * 1.15);                    // 1 / cos 25 = 1.10 in tan
    CHECK(bearing_deg(ex, cam, cam.cy + 300.0, 0.0) > centre_row);                   // lower in the picture: larger
    // the turn correction keeps its fixed point: no turn, the same offset; and it agrees with the level form at 0 tilt
    CHECK(std::fabs(turn_corrected_error_x(ex, 0.0, cam, cam.cy + 200.0, 0.0) - ex) < 1e-9);
    CameraModel flat = cam;
    flat.mount_pitch_deg = 0.0;
    CHECK(std::fabs(turn_corrected_error_x(ex, 5.0, flat, flat.cy, 0.0) - turn_corrected_error_x(ex, 5.0, flat)) < 1e-9);
    // turning toward the person by their whole bearing centres them
    CHECK(std::fabs(turn_corrected_error_x(ex, centre_row, cam, cam.cy, 0.0)) < 1e-9);
}

TEST(lock_drop_floor_lets_a_dropped_track_lock_again_quickly)
{
    for (bool floor : {false, true}) {
        LockParams p;
        p.drop_floor = floor;
        LockManager lk(p);
        IdScores yes{0.95, 0.03, 0.02, true}, no{0.02, 0.96, 0.02, true};
        double t = 0;
        for (int i = 0; i < 10; ++i, t += 1.0 / 30) {
            lk.add_evidence(1, yes, t);
            lk.decide({1}, t);
        }
        CHECK(lk.locked());
        for (int i = 0; i < 40; ++i, t += 1.0 / 30) {        // a long run of "not target": dropped, and it keeps sinking
            lk.add_evidence(1, no, t);
            lk.decide({1}, t);
        }
        CHECK(!lk.locked() && lk.last_dropped() == 1);
        CHECK(floor ? lk.evidence(1) >= p.drop_at - 1e-9 : lk.evidence(1) < p.drop_at - 1.0);
        int frames = 0;
        while (!lk.locked() && frames < 60) {
            lk.add_evidence(1, yes, t);
            lk.decide({1}, t);
            t += 1.0 / 30;
            ++frames;
        }
        CHECK(floor ? frames <= 4 : frames > 4);              // with the floor: back within a few clear frames
        CHECK(lk.last_dropped() == -1);                       // a new lock clears it
    }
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

namespace {
LockParams per_second_rule()
{
    LockParams p;
    p.per_second = true;
    p.rate_hz = 4.0;
    p.cap = 20.0;
    p.clip = 3.0;
    p.clip_neg = 1.5;
    p.drop_at = -6.0;
    return p;
}
} // namespace

TEST(per_second_evidence_is_the_same_in_seconds_at_any_frame_rate)
{
    // Under evidence_mode = per_second the score after one second of the same answers does not depend on the frame
    // rate, and a wrong lock takes about 4.3 s of steady clear "not target" to drop at 30 and at 7.7 frames a second.
    auto run = [](double fps, double* after_one_s) {
        LockManager lm(per_second_rule());
        double t = 0;
        for (int i = 0; t < 1.0 - 1e-9; ++i, t += 1 / fps) {
            lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
            lm.decide({1}, t);
        }
        *after_one_s = lm.evidence(1);
        for (; t < 20.0; t += 1 / fps) {  // to the cap
            lm.add_evidence(1, ids(0.999, 0.0005, 0.0005), t);
            lm.decide({1}, t);
        }
        const double t0 = t;
        for (; t < t0 + 30.0 && lm.locked(); t += 1 / fps) {
            lm.add_evidence(1, ids(0.0005, 0.999, 0.0005), t);
            lm.decide({1}, t);
        }
        return t - t0;
    };
    double e30 = 0, e8 = 0;
    const double d30 = run(30.0, &e30), d8 = run(7.7, &e8);
    CHECK(std::fabs(e30 - e8) < 0.6);          // about 11 after one second at either rate (0.95 x ln 18 x 4 per second)
    CHECK(d30 > 4.0 && d30 < 4.6);             // (20 + 6) / (1.5 x 4) = 4.3 s
    CHECK(d8 > 4.0 && d8 < 4.8);
}

TEST(per_second_lock_holds_through_bursts_of_not_target_on_a_back_view)
{
    // A back view answered "can't tell" with bursts of clear "not target" (one second in every four, as the v3.1
    // classifier does on some rendered backs) keeps the lock under per_second, and drops it under the per-frame rule.
    auto locked_after = [](const LockParams& p) {
        LockManager lm(p);
        double t = 0;
        for (int i = 0; i < 60; ++i, t += 1 / 30.0) {
            lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
            lm.decide({1}, t);
        }
        for (int i = 0; i < 30 * 12; ++i, t += 1 / 30.0) {
            const bool burst = (i / 30) % 4 == 0;
            lm.add_evidence(1, burst ? ids(0.05, 0.9, 0.05) : ids(0.05, 0.05, 0.90), t);
            lm.decide({1}, t);
        }
        return lm.locked();
    };
    CHECK(locked_after(per_second_rule()));
    CHECK(!locked_after(LockParams{}));
}

TEST(per_second_doubt_goes_halfway_to_the_drop)
{
    LockManager lm(per_second_rule());
    double t = 0;
    for (int i = 0; i < 90; ++i, t += 1 / 30.0) {
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
        lm.decide({1}, t);
    }
    CHECK(lm.locked() && lm.evidence(1) > 10.0);
    lm.doubt(1);
    CHECK(near(lm.evidence(1), -3.0));
    lm.decide({1}, t);
    CHECK(lm.locked());
    int frames = 0;
    for (; frames < 60 && lm.locked(); ++frames, t += 1 / 30.0) {
        lm.add_evidence(1, ids(0.05, 0.9, 0.05), t);
        lm.decide({1}, t);
    }
    CHECK(!lm.locked() && frames <= 18);     // about half a second of clear "not target" after a doubt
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

TEST(lock_takeover_waits_for_the_empty_track)
{
    // takeover_min_empty_s = 0.5 (problem L13): track 2, read as the target, does not take the lock while track 1 has
    // been without a box for under 0.5 s; it does after.
    LockParams p;
    p.takeover_min_empty_s = 0.5;
    LockManager lm(p);
    double t = 0;
    for (int i = 0; i < 4; ++i, t += 1 / 30.0) {
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
        lm.decide({1}, t, nullptr);
    }
    CHECK(lm.locked_id() == 1);
    std::vector<int> matched{2};
    for (int i = 0; i < 10; ++i, t += 1 / 30.0) {   // 0.33 s without a box
        lm.add_evidence(2, ids(0.9, 0.05, 0.05), t);
        lm.decide({1, 2}, t, &matched);
    }
    CHECK(lm.locked_id() == 1);
    for (int i = 0; i < 8; ++i, t += 1 / 30.0) {    // past 0.5 s
        lm.add_evidence(2, ids(0.9, 0.05, 0.05), t);
        lm.decide({1, 2}, t, &matched);
    }
    CHECK(lm.locked_id() == 2);
}

TEST(lock_drops_a_doubted_track_with_mixed_answers_under_doubt_clip_pos)
{
    // Per-second rule, drop at -6. After a crossing doubt (evidence to -3), the look-alike answers "not target" on two
    // frames and "target" on one, over and over. With clip 3 the "target" frames undo the others and the lock holds for
    // the whole 6 s; with doubt_clip_pos 0.5 it drops within 3 s. The wearer's steady "target" answers still lift it.
    auto run = [](double pos, bool wearer) {
        LockParams p;
        p.per_second = true;
        p.rate_hz = 4.0;
        p.cap = 20.0;
        p.drop_at = -6.0;
        p.clip_neg = 1.5;
        p.doubt_clip_pos = pos;
        LockManager lm(p);
        double t = 0;
        for (int i = 0; i < 40; ++i, t += 0.25) {
            lm.add_evidence(1, ids(0.95, 0.03, 0.02), t);
            lm.decide({1, 2}, t, nullptr);
        }
        lm.crossing(1, 2);
        const double t0 = t;
        for (int i = 0; i < 24; ++i, t += 0.25) {
            const bool tgt = wearer || i % 3 == 2;
            lm.add_evidence(1, tgt ? ids(0.97, 0.02, 0.01) : ids(0.02, 0.97, 0.01), t);
            lm.decide({1, 2}, t, nullptr);
            if (!lm.locked()) {
                return t - t0;
            }
        }
        return 99.0;
    };
    CHECK(run(0.0, false) == 99.0);      // mixed answers hold the lock 6 s without the cap
    CHECK(run(0.5, false) < 3.0);        // with it, the look-alike is dropped
    CHECK(run(0.5, true) == 99.0);       // and the wearer keeps the lock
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

TEST(per_second_crossing_swap_drops_the_wrong_person_and_locks_the_target_again)
{
    // Gazebo, 2026-12-08 (audit finding 52): the tracker swapped the target's and the crosser's ids where they overlapped;
    // with the locked score at the cap the wrong person was followed for 5-6 s. After LockManager::crossing both scores
    // sit at the doubt level, so the swap is undone in about a second.
    LockManager lm(per_second_rule());
    double t = 0;
    for (int i = 0; i < 150; ++i, t += 1 / 30.0) {
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);   // the target
        lm.add_evidence(2, ids(0.05, 0.9, 0.05), t);   // the crosser
        lm.decide({1, 2}, t);
    }
    CHECK(lm.locked() && lm.locked_id() == 1 && near(lm.evidence(1), 20.0) && near(lm.evidence(2), -20.0));
    lm.take_event();
    lm.crossing(1, 2);
    CHECK(near(lm.evidence(1), -3.0) && near(lm.evidence(2), -3.0));
    CHECK(lm.take_event() == "doubt 1 and lift 2 crossing");  // no comma: the event goes into a CSV column
    // the ids were swapped: track 1 is now the crosser, track 2 the target
    double dropped = -1, relocked = -1;
    for (int i = 0; i < 90 && relocked < 0; ++i, t += 1 / 30.0) {
        lm.add_evidence(1, ids(0.05, 0.9, 0.05), t);
        lm.add_evidence(2, ids(0.9, 0.05, 0.05), t);
        lm.decide({1, 2}, t);
        if (dropped < 0 && lm.locked_id() != 1) {
            dropped = i / 30.0;
        }
        if (lm.locked_id() == 2) {
            relocked = i / 30.0;
        }
    }
    CHECK(dropped >= 0 && dropped <= 0.6);
    CHECK(relocked >= 0 && relocked <= 1.0);
}

TEST(crossing_without_a_swap_keeps_the_lock_and_never_raises_or_lowers_the_wrong_way)
{
    LockManager lm(per_second_rule());
    double t = 0;
    for (int i = 0; i < 60; ++i, t += 1 / 30.0) {
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
        lm.add_evidence(2, ids(0.05, 0.9, 0.05), t);
        lm.decide({1, 2}, t);
    }
    lm.crossing(1, 2);
    for (int i = 0; i < 30; ++i, t += 1 / 30.0) {        // no swap: the target keeps giving target answers
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
        lm.add_evidence(2, ids(0.05, 0.9, 0.05), t);
        lm.decide({1, 2}, t);
    }
    CHECK(lm.locked() && lm.locked_id() == 1 && lm.evidence(1) > 4.0);
    // a locked score already under the doubt level is not raised; another track's score above it is not lowered
    LockManager low(per_second_rule());
    low.add_evidence(1, ids(0.05, 0.9, 0.05), 0.0);
    low.add_evidence(1, ids(0.05, 0.9, 0.05), 1.0);       // -1.5 x 4 one second later: -6
    low.add_evidence(2, ids(0.9, 0.05, 0.05), 0.0);
    low.add_evidence(2, ids(0.9, 0.05, 0.05), 1.0);
    const double e1 = low.evidence(1), e2 = low.evidence(2);
    CHECK(e1 < -3.0 && e2 > -3.0);
    low.crossing(1, 2);
    CHECK(near(low.evidence(1), e1) && near(low.evidence(2), e2));
    CHECK(low.take_event().empty());
}

TEST(crossing_per_frame_goes_to_zero)
{
    LockManager lm;
    double t = 0;
    for (int i = 0; i < 10; ++i, t += 1 / 30.0) {
        lm.add_evidence(1, ids(0.9, 0.05, 0.05), t);
        lm.add_evidence(2, ids(0.05, 0.9, 0.05), t);
        lm.decide({1, 2}, t);
    }
    CHECK(lm.evidence(1) > 4.0 && lm.evidence(2) < -4.0);
    lm.crossing(1, 2);
    CHECK(near(lm.evidence(1), 0.0) && near(lm.evidence(2), 0.0));
}

// --- The AI Camera's output tensors (vision/imx500_decode) ---

// The 708-byte CnnOutputTensorInfo for the given shapes, as libcamera packs it.
static std::vector<std::uint8_t> imx_info(const std::vector<std::vector<int>>& shapes, const char* name = "yolo")
{
    std::vector<std::uint8_t> b(708, 0);
    std::memcpy(b.data(), name, std::strlen(name));
    auto put32 = [&](std::size_t at, std::uint32_t v) {
        for (int k = 0; k < 4; ++k) b[at + k] = std::uint8_t(v >> (8 * k));
    };
    put32(64, std::uint32_t(shapes.size()));
    for (std::size_t t = 0; t < shapes.size(); ++t) {
        const std::size_t q = 68 + 40 * t;
        std::uint32_t n = 1;
        for (int d : shapes[t]) n *= std::uint32_t(d);
        put32(q, n);
        put32(q + 4, std::uint32_t(shapes[t].size()));
        for (std::size_t k = 0; k < shapes[t].size(); ++k) {
            b[q + 8 + 2 * k] = std::uint8_t(shapes[t][k] & 0xff);
            b[q + 9 + 2 * k] = std::uint8_t(shapes[t][k] >> 8);
        }
    }
    return b;
}

TEST(imx_output_info_parses_and_rejects_bad_buffers)
{
    const auto b = imx_info({{300, 4}, {300}, {300}}, "yolo11n_imx");
    CnnOutputInfo oi;
    CHECK(parse_cnn_output_info(b.data(), b.size(), oi));
    CHECK(oi.network == "yolo11n_imx");
    CHECK(oi.shapes.size() == 3 && oi.shapes[0] == std::vector<int>({300, 4}) && oi.shapes[2] == std::vector<int>({300}));
    CnnOutputInfo untouched;
    CHECK(!parse_cnn_output_info(b.data(), b.size() - 1, untouched) && untouched.shapes.empty());
    auto zero = b;
    zero[64] = 0;
    CHECK(!parse_cnn_output_info(zero.data(), zero.size(), untouched));

    std::vector<std::uint8_t> in(76, 0);
    std::memcpy(in.data(), "yolo11n_imx", 11);
    in[64] = 0x80, in[65] = 0x02;  // 640
    in[68] = 0x80, in[69] = 0x02;  // 640
    in[72] = 3;
    std::string name;
    int w = 0, h = 0, ch = 0;
    CHECK(parse_cnn_input_info(in.data(), in.size(), name, w, h, ch));
    CHECK(name == "yolo11n_imx" && w == 640 && h == 640 && ch == 3);
    CHECK(!parse_cnn_input_info(in.data(), 75, name, w, h, ch));
}

TEST(imx_decodes_column_major_boxes_keeps_people_and_drops_padding)
{
    // N = 4 rows: a person, a car (class 2), a low-score person, and a padding row of zeros.
    const int N = 4;
    std::vector<float> data(N * 4 + N + N, 0.0f);
    auto box = [&](int i, float x1, float y1, float x2, float y2) {  // column-major N x 4: (i, j) at i + N * j
        data[i + N * 0] = x1, data[i + N * 1] = y1, data[i + N * 2] = x2, data[i + N * 3] = y2;
    };
    box(0, 64, 128, 192, 512);
    box(1, 300, 300, 400, 380);
    box(2, 10, 10, 20, 40);
    float* scores = data.data() + N * 4;
    float* classes = scores + N;
    scores[0] = 0.8f, scores[1] = 0.9f, scores[2] = 0.05f;
    classes[0] = 0, classes[1] = 2, classes[2] = 0;
    const auto info_b = imx_info({{N, 4}, {N}, {N}});
    CnnOutputInfo oi;
    CHECK(parse_cnn_output_info(info_b.data(), info_b.size(), oi));
    ImxDecodeParams p;  // 640 x 640, xy, pixels, person only, min 0.1
    std::string err;
    auto d = decode_imx_detections(data.data(), data.size(), oi, p, &err);
    CHECK(err.empty());
    CHECK(d.size() == 1);
    if (d.size() == 1) {
        CHECK(near(d[0].x1, 0.1) && near(d[0].y1, 0.2) && near(d[0].x2, 0.3) && near(d[0].y2, 0.8));
        CHECK(near(d[0].score, 0.8, 1e-6) && d[0].cls == 0);
    }
    p.person_class = -1;  // all classes, best first
    d = decode_imx_detections(data.data(), data.size(), oi, p);
    CHECK(d.size() == 2 && d[0].cls == 2 && d[1].cls == 0);
}

TEST(imx_decodes_row_major_and_yx_and_normalized_boxes)
{
    // The same person as a 4 x N tensor (coordinate j of box i at j + 4 * i), y-first and already 0-1.
    const int N = 2;
    std::vector<float> data(4 * N + N + N, 0.0f);
    const float yx[4] = {0.2f, 0.1f, 0.8f, 0.3f};
    for (int j = 0; j < 4; ++j) data[j + 4 * 0] = yx[j];
    data[4 * N + 0] = 0.7f;      // score
    data[4 * N + N + 0] = 0.0f;  // class
    const auto info_b = imx_info({{4, N}, {1, N}, {N, 1}});
    CnnOutputInfo oi;
    CHECK(parse_cnn_output_info(info_b.data(), info_b.size(), oi));
    ImxDecodeParams p;
    p.bbox_xy = false;
    p.bbox_normalized = true;
    const auto d = decode_imx_detections(data.data(), data.size(), oi, p);
    CHECK(d.size() == 1);
    if (d.size() == 1) {
        CHECK(near(d[0].x1, 0.1, 1e-6) && near(d[0].y1, 0.2, 1e-6) && near(d[0].x2, 0.3, 1e-6) && near(d[0].y2, 0.8, 1e-6));
    }
}

TEST(imx_rejects_layouts_that_do_not_fit)
{
    std::vector<float> data(10, 0.0f);
    std::string err;
    CnnOutputInfo two;
    two.shapes = {{2, 4}, {2}};
    CHECK(decode_imx_detections(data.data(), data.size(), two, ImxDecodeParams{}, &err).empty() && !err.empty());
    CnnOutputInfo big;
    big.shapes = {{300, 4}, {300}, {300}};  // needs 1800 values
    err.clear();
    CHECK(decode_imx_detections(data.data(), data.size(), big, ImxDecodeParams{}, &err).empty() && !err.empty());
    CnnOutputInfo odd;
    odd.shapes = {{2, 3}, {2}, {2}};  // boxes not N x 4
    err.clear();
    CHECK(decode_imx_detections(data.data(), data.size(), odd, ImxDecodeParams{}, &err).empty() && !err.empty());
}

TEST(imx_boxes_map_to_the_image_through_the_scaler_crop)
{
    ImxDetection d;
    d.x1 = 0.25, d.y1 = 0.5, d.x2 = 0.5, d.y2 = 1.0;
    // Whole sensor as the inference window and as the ISP crop: a plain scale to 1280 x 960
    Box b = imx_to_image(d, SensorRect{}, SensorRect{}, 1280, 960);
    CHECK(near(b.x1, 320) && near(b.y1, 480) && near(b.x2, 640) && near(b.y2, 960));
    // The ISP shows only the centre half of the sensor: the box moves and grows, and is clipped to the image
    const SensorRect crop{1014, 760, 2028, 1520};
    b = imx_to_image(d, SensorRect{}, crop, 1280, 960);
    CHECK(near(b.x1, (0.25 * 4056 - 1014) * 1280 / 2028) && near(b.y1, (0.5 * 3040 - 760) * 960 / 1520));
    CHECK(near(b.y2, 960));
    // A centred square inference window: x is measured across the square, not the whole sensor
    const SensorRect square{508, 0, 3040, 3040};
    b = imx_to_image(d, square, SensorRect{}, 1280, 960);
    CHECK(near(b.x1, (508 + 0.25 * 3040) * 1280 / 4056) && near(b.x2, (508 + 0.5 * 3040) * 1280 / 4056));
    CHECK(near(b.y1, 0.5 * 3040 * 960 / 3040));
}

// ---------- the chip's boxes put down again (camera_box_shift, problem D20) ----------

TEST(box_shift_is_off_without_a_table)
{
    BoxShift s;
    CHECK(s.setup("").empty() && !s.on());
    const Box b = s.put(Box{400, 100, 500, 400}, 1280);
    CHECK(near(b.x1, 400) && near(b.y1, 100) && near(b.x2, 500) && near(b.y2, 400));
}

TEST(box_shift_moves_a_box_down_by_its_height)
{
    BoxShift s;
    CHECK(s.setup("100:18,200:38,300:68").empty() && s.on());
    CHECK(near(s.down(50), 18) && near(s.down(150), 28) && near(s.down(200), 38) && near(s.down(250), 53) && near(s.down(900), 68));
    Box b = s.put(Box{400, 500, 480, 700}, 1280);
    CHECK(near(b.x1, 400) && near(b.x2, 480) && near(b.y1, 538) && near(b.y2, 738));
    // half as many pixels of the same picture: half the shift
    b = s.put(Box{200, 250, 240, 350}, 640);
    CHECK(near(b.y1, 269) && near(b.y2, 369));
}

TEST(box_shift_keeps_to_the_picture)
{
    BoxShift s;
    CHECK(s.setup("300:70").empty());
    // feet below the picture: the chip's box ends 70 px short of the edge, the moved one at it, so they count as cut off
    Box b = s.put(Box{400, 700, 560, 1210}, 1280);
    CHECK(near(b.y1, 770) && near(b.y2, 1280));
    b = s.put(Box{400, 700, 560, 1250}, 1280);
    CHECK(near(b.y2, 1280));
    b = s.put(Box{400, 700, 560, 1199}, 1280);
    CHECK(near(b.y2, 1280));                       // within 12 px of the edge: at it
    b = s.put(Box{400, 700, 560, 1190}, 1280);
    CHECK(near(b.y2, 1260));
    // begun at the top edge: where the head really is is not known, so the top stays at the edge
    b = s.put(Box{400, 0, 560, 500}, 1280);
    CHECK(near(b.y1, 0) && near(b.y2, 570));
}

TEST(box_shift_refuses_a_bad_table_and_stays_off)
{
    for (const char* bad : {"100", "100:", ":20", "100:a", "200:30,100:40", "100:30,100:40", "100:-5", "100:500", "100:20;200:30", "0:20", "100:20x"}) {
        BoxShift s;
        CHECK(!s.setup(bad).empty() && !s.on());
    }
}

// ---------- simulated camera noise (sim_noise_sd) ----------

TEST(sim_noise_off_leaves_frame_unchanged)
{
    std::vector<std::uint8_t> px(3000, 128);
    SimNoise off(0.0, 1);
    CHECK(!off.active());
    off.apply(px.data(), px.size());
    bool same = true;
    for (auto v : px) {
        same = same && v == 128;
    }
    CHECK(same);
}

TEST(sim_noise_has_the_asked_spread_and_saturates)
{
    const std::size_t n = 1280 * 960 * 3;
    std::vector<std::uint8_t> px(n, 128);
    SimNoise noise(6.0, 7, std::size_t(1) << 16);   // a short table, so a frame wraps round it many times
    CHECK(noise.active());
    noise.apply(px.data(), n);
    double sum = 0, sq = 0;
    for (auto v : px) {
        sum += v - 128.0;
        sq += (v - 128.0) * (v - 128.0);
    }
    const double mean = sum / n, sd = std::sqrt(sq / n - mean * mean);
    CHECK(std::fabs(mean) < 0.2);
    CHECK(sd > 5.7 && sd < 6.3);
    // Saturation, not wrap-around: on a white frame about half the samples get positive noise and must stay 255
    std::vector<std::uint8_t> white(10000, 255), black(10000, 0);
    SimNoise big(100.0, 3);
    big.apply(white.data(), white.size());
    big.apply(black.data(), black.size());
    const auto at_white = std::count(white.begin(), white.end(), std::uint8_t(255));
    const auto at_black = std::count(black.begin(), black.end(), std::uint8_t(0));
    CHECK(at_white > 4500 && at_black > 4500);
    std::vector<std::uint8_t> a(1000, 100), b(1000, 100);
    SimNoise s1(4.0, 11), s2(4.0, 11);
    s1.apply(a.data(), a.size());
    s2.apply(b.data(), b.size());
    CHECK(a == b);   // the same seed gives the same noise
}

TEST(follow_stops_matching_a_speed_once_the_distance_shrinks)
{
    FollowParams p;
    p.standoff_m = 2.5;
    p.deadband_m = 0.05;
    p.closing_to_m_s = 0.8;
    Follow f(p);
    Pose me{};
    for (double t = 0; t <= 1.5; t += 0.07) {
        f.measure(t, 2.5 + 1.2 * t, 0.0, me);   // the drone stands still, the person walks off at 1.2 m/s from 2.5 m
    }
    me.north_m = 1.75;                           // the drone has come along: about 2.5 m again
    const double walking = f.command(1.5, me, 0.0, 0.0).forward_m_s, stopped = f.command(1.5, me, 0.0, 1.0).forward_m_s;
    CHECK(walking > 1.0 && stopped < 0.2);
    me.north_m = 0.0;                            // far behind, catching up: shrinking is wanted
    CHECK(near(f.command(1.5, me, 0.0, 1.0).forward_m_s, f.command(1.5, me, 0.0, 0.0).forward_m_s, 1e-9));
}

TEST(braking_is_quicker_than_speeding_up)
{
    ControllerParams p;
    p.forward_enabled = true;
    p.max_forward_m_s = p.max_backward_m_s = 2.0;
    p.max_forward_accel_m_s2 = 2.0;
    p.max_brake_accel_m_s2 = 4.0;
    p.filter_tau_s = 0.2;
    p.brake_filter_tau_s = 0.0;
    Controller c(p);
    const double fast = 1.2, back = -1.5;
    Command k;
    for (int i = 0; i < 100; ++i) {
        k = c.update(0, 0, 0.05, &fast);
    }
    CHECK(near(k.forward_m_s, 1.2, 1e-3));
    for (int i = 0; i < 6; ++i) {
        k = c.update(0, 0, 0.05, &back);   // 0.3 s
    }
    CHECK(near(k.forward_m_s, 0.0, 1e-2));  // 4 m/s each second, no smoothing on top
    for (int i = 0; i < 6; ++i) {
        k = c.update(0, 0, 0.05, &fast);
    }
    CHECK(k.forward_m_s < 0.6);             // speeding up stays at 2 and smoothed
}

TEST(lost_turn_looks_behind_after_a_pass_underneath)
{
    LostTurnParams p;
    p.rate_deg_s = 60.0;
    LostTurn l(p);
    l.seen(-0.02);                       // dead centre as they went under
    CHECK(l.rate(0.05) == 0.0);          // an ordinary loss there: no side to turn to
    double turned = 0.0;
    for (int i = 0; i < 400; ++i) {
        turned += l.rate(0.05, true) * 0.05;
    }
    CHECK(turned < -325.0 && turned > -340.0);
    CHECK(near(l.towards(0.5), 15.0, 1e-9) && l.towards(-9.0) == -60.0);   // someone who may be them: keep them in view
    l.reset();
    CHECK(l.rate(0.05, true) == 0.0);    // the lock was given up: never
    CHECK(l.towards(0.5) == 0.0);
}

TEST(lost_turn_tells_which_way_it_turned)
{
    LostTurnParams p;
    p.rate_deg_s = 45.0;
    LostTurn l(p);
    CHECK(l.side() == 0.0);              // never seen
    l.seen(-0.3);                        // left the picture on the left
    CHECK(l.side() == 0.0);              // not turned yet
    for (int i = 0; i < 80; ++i) {
        l.rate(0.05);
    }
    CHECK(l.done() && l.side() == -1.0); // the quick turn is over: the slow look goes on to the left
    FirstLookParams fp;
    fp.rate_deg_s = 20.0;
    FirstLook f(fp);
    f.engaged(l.side());
    CHECK(f.rate(0.05) == -20.0);
    f.engaged(l.side(), 40.0);           // the look after a loss in the follow, faster
    CHECK(f.rate(0.05) == -40.0 && near(f.towards(0.9), 27.0, 1e-9) && f.towards(-5.0) == -40.0);
    f.engaged();
    CHECK(f.rate(0.05) == 20.0);         // the next look after the take-off: its own speed again
    l.seen(0.4);
    l.rate(0.05);
    CHECK(l.side() == 1.0);
    l.reset();
    CHECK(l.side() == 0.0);
}

TEST(escape_does_not_take_a_change_of_method_for_a_run)
{
    EscapeClimbParams p;
    p.near_m = 0.7;
    p.lead_s = 0.6;
    auto fly = [&p](bool told, bool running) {
        EscapeClimb e(p);
        bool up = false;
        for (int i = 0; i < 40; ++i) {
            const double t = 0.07 * i;
            const bool feet = i < 20;                                      // then the feet are out of the picture
            const double r = (running ? 4.5 - 2.4 * t : 2.6 - 0.2 * t) - (feet ? 0.0 : 0.5);      // as recorded: 2.4 drifting in slowly
            e.measure(t, r, told ? (feet ? "ground" : "head") : "");
            if (r > 0.3 && e.update(t, true)) {
                up = true;
            }
        }
        return up;
    };
    CHECK(fly(false, false));      // as it was: up from somebody standing still
    CHECK(!fly(true, false));
    CHECK(fly(true, true));        // somebody really coming is still seen, the change of method in the middle of it
}

TEST(escape_is_not_late_when_the_feet_leave_the_picture)
{
    // Recorded, round cross_first2: the wearer walks up at 1.7 m/s and the distance goes from the feet to the head at 1.66 m.
    // With the speed forgotten at the change the climb came at 0.9 m, and left 0.39 m over their head.
    EscapeClimbParams p;
    p.near_m = 0.7;
    p.lead_s = 0.6;
    EscapeClimb e(p);
    const double r[] = {3.14, 2.94, 2.78, 2.59, 2.39, 2.20, 2.04, 1.66, 1.36, 1.09, 0.91, 0.71};
    double up_at = -1.0;
    for (int i = 0; i < 12 && up_at < 0.0; ++i) {
        const double t = 0.13 * i;
        e.measure(t, r[i], i < 7 ? "ground" : "head");
        if (e.update(t + 0.2, true)) {
            up_at = r[i];
        }
    }
    CHECK(up_at >= 1.3);
}

TEST(the_drone_does_not_come_down_on_a_crouching_wearer)
{
    // low1, 2026-12-18: at 2 m up, 2.5 m behind; they crouch by 0.5 m within a second, and the picture then says 2.8 m.
    // The drone flies by the estimate: how low does it get?
    const auto lowest = [](bool on, double barometer_m_s, double crouch_from, double crouch_to, double walks_until,
                           double deep = 0.5, double wanders_m_s = 0.0, double sink_max = 1.0) {
        UprightParams up;
        up.on = on;
        up.sink_max_m = sink_max;
        UprightWatch watch(up);
        VisualHeightParams hp;
        hp.tau_s = 1.0;
        VisualHeight vh(hp);
        double h = 2.0, low = 9.0, drift = 0.0, north = 0.0;
        for (double t = 0.0; t < 60.0; t += 1.0 / 15.0) {
            drift += (barometer_m_s + (t > crouch_from + 1.0 && t < crouch_from + 9.0 ? wanders_m_s : 0.0)) / 15.0;
            north += t < walks_until ? 1.0 / 15.0 : 0.0;
            const double down = deep * std::clamp(std::min(t - crouch_from, crouch_to - t), 0.0, 1.0);
            const double pic = h * 1.72 / (1.72 - down), reads = h + drift;
            watch.update(t, reads, pic, vh.bias_m(), north, 0.0, north, 0.0);
            if (watch.just_lost()) {
                vh.not_below(watch.bias_floor());
            }
            if (watch.lower_m() > 0.0) {
                vh.not_below(vh.bias_m() + watch.lower_m());
            }
            vh.update(t, reads, pic, false, watch.upright());
            h += std::clamp(0.8 * (2.0 - (reads - vh.bias_m())), -0.5, 0.5) / 15.0;
            low = std::min(low, h);
        }
        return std::pair<double, double>(low, h);
    };
    CHECK(lowest(false, 0.0, 20.0, 45.0, 10.0).first < 1.6);               // as it was
    CHECK(lowest(true, 0.0, 20.0, 45.0, 10.0).first > 1.85);
    CHECK(lowest(true, 0.0, 20.0, 45.0, 10.0, 0.8).first > 1.85);
    CHECK(near(lowest(true, 0.0, 20.0, 45.0, 10.0).second, 2.0, 0.06));    // and it is at its height when they stand again
    // the barometer wanders meanwhile, either way: a wearer nobody saw shrink is followed as before
    CHECK(near(lowest(true, -0.03, 99.0, 99.5, 10.0).second, 2.0, 0.1));
    CHECK(near(lowest(true, 0.03, 99.0, 99.5, 10.0).second, 2.0, 0.1));
    // sinking barometer and a crouch: too high for that time, never low
    CHECK(lowest(true, -0.03, 20.0, 45.0, 10.0).first > 1.85);
    // the autopilot's height wanders up by 0.6 m while they crouch (low7 flight 2: down to 1.35 m)
    CHECK(lowest(true, 0.0, 20.0, 45.0, 10.0, 0.7, 0.075, 0.0).first < 1.5);
    CHECK(lowest(true, 0.0, 20.0, 45.0, 10.0, 0.7, 0.075).first > 1.75);
    CHECK(near(lowest(true, 0.0, 20.0, 45.0, 10.0, 0.7, 0.075).second, 2.0, 0.1));
    // off, nothing changes
    UprightWatch off;
    off.update(0.0, 2.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0);
    off.update(9.0, 2.0, 4.0, 0.0, 0.0, 0.0, 0.0, 0.0);
    CHECK(off.upright() && !off.just_lost());
}

TEST(after_a_loss_the_height_comes_back_when_they_walk)
{
    // walk9, 2026-12-16: the barometer sank by over a metre while the drone looked round. Found again walking, they are upright.
    UprightParams up;
    up.on = true;
    UprightWatch w(up);
    double t = 0.0;
    for (; t < 3.0; t += 1.0 / 15.0) w.update(t, 2.0, 2.0, 0.0, t, 0.0, t, 0.0);
    CHECK(w.upright());
    t += 10.0;
    w.update(t, 1.0, 2.0, 0.0, 10.0, 0.0, 10.0, 0.0);
    CHECK(!w.upright());                                                    // not known
    const double again = t;
    for (; t < again + 2.0; t += 1.0 / 15.0) w.update(t, 1.0, 2.0, 0.0, 10.0, 0.0, 10.0, 0.0);
    CHECK(!w.upright());                                                    // stands there, short or the drone high: not known
    const double walks = t;
    for (; t < walks + 3.0; t += 1.0 / 15.0) w.update(t, 1.0, 2.0, 0.0, 10.0 + (t - walks), 0.0, 10.0 + (t - walks), 0.0);
    CHECK(w.upright());
}

TEST(seen_anew_and_standing_is_upright_though_the_height_wandered)
{
    // low7 flight 4, 2026-12-18: out of view for over a second, then standing; the picture says 2.3 m, the autopilot 1.9, and nobody walks.
    UprightParams up;
    up.on = true;
    const auto after = [&](double pic, double width_share) {
        UprightWatch w(up);
        double t = 0.0;
        for (; t < 4.0; t += 1.0 / 15.0) w.update(t, 2.0, 2.0, 0.0, t, 0.0, t, 0.0, 1.0);
        t += 2.0;
        const double again = t;
        for (; t < again + 3.0; t += 1.0 / 15.0) w.update(t, 1.9, pic, 0.0, 5.0, 0.0, 5.0, 0.0, width_share);
        return w.upright();
    };
    CHECK(after(2.3, 1.1));
    CHECK(!after(2.3, 0.75));               // too wide for their height
    CHECK(!after(1.9, 0.7));                // low5 flight 1: the height had slipped as much as they crouched, and only the width tells
    CHECK(!after(1.9 * 1.72 / 1.22, 0.95));  // half a metre short, side-on: the width fits, and still a crouch
}

TEST(feet_leaving_the_picture_do_not_keep_a_standing_wearer_unknown)
{
    // line4 flight 8, 2026-12-18: close by their feet leave the picture for over a second and come back for under one, again and again, while
    // the autopilot's height is 0.45 m short. Each return must give the height from the picture its turn.
    UprightParams up;
    up.on = true;
    const auto known = [&](double pic, double width_share) {
        UprightWatch w(up);
        double t = 0.0;
        for (; t < 4.0; t += 1.0 / 15.0) w.update(t, 2.0, 2.0, 0.0, t, 0.0, t, 0.0, 1.0);
        int yes = 0, all = 0;
        for (int k = 0; k < 6; ++k) {
            t += 1.3;
            const double back = t;
            for (; t < back + 0.8; t += 1.0 / 15.0) {
                w.update(t, 1.6, pic, 0.0, 5.0, 0.0, 5.0, 0.0, width_share);
                yes += w.upright();
                ++all;
            }
        }
        return static_cast<double>(yes) / all;
    };
    CHECK(known(2.05, 1.1) > 0.5);
    CHECK(known(1.6 * 1.72 / 1.22, 0.7) == 0.0);  // crouched half a metre, the same way out and back
    CHECK(known(1.6 * 1.72 / 1.22, 1.0) == 0.0);  // and side-on
}

TEST(coming_down_from_a_climb_is_not_sinking)
{
    // walk34 flight 9, 2026-12-18: up out of their way, out of sight for over a second, seen anew from above and as wide as a crouch; the
    // drone comes down by itself at half a metre a second, and the picture and the autopilot agree all the way.
    const auto raised = [](double still_m_s) {
        UprightParams up;
        up.on = true;
        up.sink_still_m_s = still_m_s;
        UprightWatch w(up);
        double t = 0.0, sum = 0.0;
        for (; t < 4.0; t += 1.0 / 15.0) w.update(t, 2.0, 2.0, 0.0, t, 0.0, t, 0.0, 1.0);
        t += 2.0;
        const double again = t;
        for (; t < again + 4.0; t += 1.0 / 15.0) {
            const double h = 4.0 - 0.5 * (t - again);
            w.update(t, h, h, 0.0, 5.0, 0.0, 5.0, 0.0, 0.62);
            sum += w.lower_m();
        }
        return sum;
    };
    CHECK(raised(99.0) > 0.15);  // what it did
    CHECK(raised(UprightParams{}.sink_still_m_s) < 0.01);
}

TEST(hidden_legs_are_not_distance)
{
    // low1 flight 7, 2026-12-18: they step behind a wall; the picture then says 3.9 m up and, by its edge for their feet, 4.0 m away for 2.2.
    UprightParams up;
    up.on = true;
    UprightWatch w(up);
    double t = 0.0;
    const double dt = 1.0 / 15.0;
    for (; t < 4.0; t += dt) w.update(t, 2.0, 2.0, 0.0, t, 0.0, t, 0.0, 1.0);
    CHECK(w.upright());
    const double wall = t;
    for (; t < wall + 1.0; t += dt) w.update(t, 2.0, 3.9, 0.0, wall + 1.8, 0.0, wall, 0.0, 0.55);
    CHECK(!w.upright());
    // the false distance wanders as the drone moves; by the width they stand: not taken for walking
    for (; t < wall + 12.0; t += dt) w.update(t, 2.0, 3.9, 0.0, wall + 1.8 + 1.5 * (t - wall), 0.0, wall, 0.0, 0.55);
    CHECK(!w.upright());
    // walking on behind it: their width still does not fit their height
    for (; t < wall + 16.0; t += dt) w.update(t, 2.0, 3.9, 0.0, 99.0, 0.0, t, 0.0, 0.55);
    CHECK(!w.upright());
    // out from behind it, walking
    for (; t < wall + 20.0; t += dt) w.update(t, 2.0, 2.0, 0.0, t, 0.0, t, 0.0, 1.0);
    CHECK(w.upright());
    // hidden little by little, over six seconds: no sudden loss, but far too wide for their height in the end
    UprightWatch slow(up);
    for (t = 0.0; t < 12.0; t += dt) {
        const double k = std::clamp((t - 4.0) / 6.0, 0.0, 1.0);
        slow.update(t, 2.0, 2.0 * (1.0 + k), 0.0, 0.0, 0.0, 0.0, 0.0, 1.0 / (1.0 + k));
    }
    CHECK(!slow.upright());
    // turning from side-on to the front while walking: a third wider for good, and still upright
    UprightWatch turns(up);
    for (t = 0.0; t < 12.0; t += dt) turns.update(t, 2.0, 2.0, 0.0, t, 0.0, t, 0.0, t < 5.0 ? 1.0 : 0.68);
    CHECK(turns.upright());
}

TEST(no_alarm_when_only_the_autopilots_height_slips)
{
    // line6 flight 1, 2026-12-18: walking on, upright; the autopilot's height fell 0.4 m in two seconds and the watch called them short.
    UprightParams up;
    up.on = true;
    const auto alarm = [&](double slips, double shape_to, double pic_to) {
        UprightWatch w(up);
        bool lost = false;
        for (double t = 0.0; t < 8.0; t += 1.0 / 15.0) {
            const double k = std::clamp((t - 4.0) / 1.0, 0.0, 1.0);
            w.update(t, 2.0 - slips * k, 2.0 + (pic_to - 2.0) * k, 0.0, 5.0, 0.0, 5.0, 0.0, 1.0, 3.0 + (shape_to - 3.0) * k);
            lost = lost || w.just_lost();
        }
        return lost;
    };
    CHECK(!alarm(0.45, 3.0, 2.0));              // the barometer: their shape is as it was
    CHECK(!alarm(0.0, 2.0, 2.0));               // turns from side-on to the front: wider, and as tall as before
    CHECK(alarm(0.0, 3.0 * 1.22 / 1.72, 2.0 * 1.72 / 1.22));  // crouches by half a metre: both
    CHECK(alarm(0.0, 1.4, 3.6));                // legs behind a wall: both
}

TEST(the_distance_of_somebody_not_upright)
{
    CHECK(near(distance_not_upright(4.0, 3.9, 2.2, true), 2.2, 1e-9));    // legs behind a wall (low1 flight 7): the width's
    CHECK(distance_not_upright(2.5, 2.9, 3.4, true) < 0.0);               // the feet say nearer: they stand
    CHECK(near(distance_not_upright(3.5, 6.9, 7.6, false), 6.9, 1e-9));   // low3 flight 4, truly 7.9 m off: was no distance at all
    CHECK(near(distance_not_upright(2.6, -1.0, 4.1, false), 4.1, 1e-9));
    CHECK(distance_not_upright(2.6, 3.0, -1.0, false) < 0.0);             // no width learned: as before
}

TEST(a_wall_edge_is_not_believed_for_a_second)
{
    // low10 flight 7, 2026-12-18: 2.46 m off; the wall's edge said 4.86 and 4.44 m, their width 2.43 and 2.10.
    const double share = UprightParams{}.at_once;
    CHECK(far_nearer_by_width(4.86, 2.43, share));
    CHECK(far_nearer_by_width(4.44, 2.10, share));
    CHECK(!far_nearer_by_width(2.5, 1.6, share));   // turned, arms out
    CHECK(!far_nearer_by_width(2.5, 3.4, share));
    CHECK(!far_nearer_by_width(4.9, -1.0, share));  // no width learned
    CHECK(!far_nearer_by_width(-1.0, 2.0, share));
}

TEST(higher_for_a_while_after_a_sudden_loss)
{
    WaryHeight w;
    CHECK(w.more_m(5.0, true) == 0.0);
    CHECK(w.more_m(5.0, false) == 0.0);   // not known to be upright after a gap is no sudden loss
    w.lost(10.0);
    CHECK(w.more_m(10.1, false) == 0.25);
    CHECK(w.more_m(12.0, true) == 0.25);  // taken for upright again two seconds into the crouch (low10 flight 4)
    CHECK(w.more_m(25.0, false) == 0.25);
    CHECK(w.more_m(26.0, true) == 0.0);
    CHECK(w.more_m(27.0, false) == 0.0);
}

// A wearer of 1.72 m whose middle is dist ahead of a lens h up, down metres lower than standing: the shoulders and the feet's row.
struct Shoulders {
    double u1, v1, u2, v2, feet;
};
static Shoulders draw_shoulders(double dist, double h, double down, double pitch_deg, const CameraModel& cam, double wall_m = 0.0, double wall_at = 0.0)
{
    const double k = (pitch_deg + cam.mount_pitch_deg) * 3.14159265358979323846 / 180.0;
    const auto row = [&](double ahead, double below) {
        return cam.cy + cam.fy * (ahead * std::sin(k) + below * std::cos(k)) / (ahead * std::cos(k) - below * std::sin(k));
    };
    const double below = h - (0.81 * 1.72 - down);
    const double half = 0.5 * 0.20 * 1.72 * cam.fx / (dist * std::cos(k) - below * std::sin(k));
    return {cam.cx - half, row(dist, below), cam.cx + half, row(dist, below), wall_m > 0.0 ? row(wall_at, h - wall_m) : row(dist - 0.3, h)};
}

TEST(shoulders_give_the_distance)
{
    CameraModel cam;
    cam.width = 960; cam.height = 1280; cam.fx = cam.fy = 979.8; cam.cx = 480; cam.cy = 640; cam.mount_pitch_deg = -11.62;
    const ShoulderParams p;
    for (const double pitch : {-8.0, 0.0, 10.0}) {
        for (const double down : {0.0, 0.5}) {
            for (const double wall : {0.0, 1.2}) {  // its edge 2.0 m off: low10 flight 7 read 4.9 m for 2.5
                const Shoulders s = draw_shoulders(2.5, 2.0, down, pitch, cam, wall, 2.0);
                const ShoulderFix f = shoulder_fix(s.u1, s.v1, s.u2, s.v2, pitch, cam, 1.72, p);
                CHECK(f.ok && near(f.dist_m, 2.5, 0.01));
                const ShoulderHeights h = shoulder_heights(f, s.feet, pitch, cam, 1.72, p);
                CHECK(near(h.standing_m, 2.0 + down, 0.01));
                CHECK(wall > 0.0 ? h.by_feet_m < 1.3 : near(h.by_feet_m, 2.0, 0.01));
            }
        }
    }
    CHECK(!shoulder_fix(470, 500, 490, 500, 0.0, cam, 1.72, p).ok);  // too small in the picture
    CHECK(shoulder_heights(ShoulderFix{}, 900.0, 0.0, cam, 1.72, p).standing_m < 0.0);
}

TEST(a_walls_edge_is_not_their_feet_when_the_shoulders_drop_out)
{
    const ShoulderParams p;
    CHECK(near(without_shoulders(0.5, true, 2.3, 2.6, 5.2, p), 2.3, 1e-9));    // low17 flight 6: where they were
    CHECK(near(without_shoulders(2.0, true, 2.3, 2.6, 5.2, p), 2.6, 1e-9));    // then by their width
    CHECK(near(without_shoulders(2.0, true, 2.3, -1.0, 5.2, p), 2.3, 1e-9));   // no width: a little longer where they were ...
    CHECK(near(without_shoulders(4.0, true, 2.3, -1.0, 5.2, p), 5.2, 1e-9));   // ... not for good
    CHECK(near(without_shoulders(0.5, false, 2.3, 2.6, 5.2, p), 5.2, 1e-9));   // feet in view: as ever
    CHECK(near(without_shoulders(9.0, true, 2.3, 2.6, 5.2, p), 5.2, 1e-9));
    CHECK(near(without_shoulders(0.5, true, 2.3, 2.0, 2.7, p), 2.7, 1e-9));    // no jump: they walk on
}

TEST(turning_round_does_not_make_the_wearer_far)
{
    // walk38 flight 6: 2.2 m, then for half a second 3.3 as they turn side-on, then they come at the drone
    ShoulderDistance d;
    double t = 0.0;
    for (; t < 2.0; t += 0.14) CHECK(near(d.take(t, 2.2, -1.0, 0.0), 2.2, 1e-9) && d.as_measured());
    CHECK(near(d.take(t, 3.3, -1.0, 0.0), 2.2, 1e-9) && !d.as_measured());
    CHECK(near(d.take(t + 0.14, 3.3, -1.0, 0.1), 2.1, 1e-9));            // the drone came on by 0.1 m meanwhile
    CHECK(near(d.take(t + 0.28, 1.9, -1.0, 0.0), 1.9, 1e-9));            // nearer: at once
    CHECK(near(d.take(t + 0.42, 3.3, 2.0, 0.0), 2.0, 1e-9) && !d.as_measured());   // the feet below the picture: no further than its edge
    ShoulderDistance w;                                                  // walking away at 1.5 m/s, the drone standing: believed all the way
    for (double s = 0.0; s < 3.0; s += 0.14) CHECK(near(w.take(s, 2.5 + 1.5 * s, -1.0, 0.0), 2.5 + 1.5 * s, 1e-9));
    ShoulderDistance far;                                                // it was wrong before: believed again after a while
    far.take(0.0, 1.5, -1.0, 0.0);
    double s = 0.14;
    while (far.take(s, 4.0, -1.0, 0.0) < 2.0 && s < 3.0) s += 0.14;
    CHECK(s > 0.7 && s < 1.3);
}

TEST(out_of_view_the_height_slips_and_is_found_again)
{
    // low7 flight 6: 13 s out of view the autopilot's height slipped 0.9 m, and every picture after it was taken for nonsense
    CameraModel cam;
    cam.width = 960; cam.height = 1280; cam.fx = cam.fy = 979.8; cam.cx = 480; cam.cy = 640; cam.mount_pitch_deg = -11.62;
    for (const double gap : {3.0, 9.0, 13.0}) {
        for (const double slip : {-0.9, 0.9}) {
            for (const bool feet : {true, false}) {
                ShoulderHeight w;
                double diff = 0.4, got = 0.0;
                for (double t = 0.0; t < 10.0 + gap; t += 1.0 / 7.0) {
                    if (t > 8.0 && t < 8.0 + gap) {
                        continue;
                    }
                    const double autopilot = 2.4 + (t > 8.0 ? slip * gap / 13.0 : 0.0);
                    const Shoulders s = draw_shoulders(2.5, 2.0, 0.0, 0.0, cam);
                    got = w.update(t, shoulder_heights(shoulder_fix(s.u1, s.v1, s.u2, s.v2, 0.0, cam, 1.72, ShoulderParams{}), feet ? s.feet : -1.0, 0.0, cam, 1.72, ShoulderParams{}), autopilot, autopilot - diff);
                    diff = autopilot - got;
                }
                if (feet || slip > 0.0 || gap < 5.0) {
                    CHECK(near(got, 2.0, 0.15));
                } else {
                    CHECK(got > 1.4 && got < 2.05);  // no feet, and it looks as if they crouched meanwhile: not to be told apart; lower is the safe belief
                }
            }
        }
    }
}

TEST(the_drone_keeps_its_height_whatever_the_wearer_does)
{
    CameraModel cam;
    cam.width = 960; cam.height = 1280; cam.fx = cam.fy = 979.8; cam.cx = 480; cam.cy = 640; cam.mount_pitch_deg = -11.62;
    const ShoulderParams p;
    // 20 s at 2 m, 2.5 m behind; the autopilot's height wanders up by 0.1 m a second throughout, as it did when the limits let the wrong one in
    const auto fly = [&](auto down, auto wall, auto feet_seen, double wander, double& low, double& high) {
        ShoulderHeight w(p);
        double diff = 0.0;  // the autopilot's height less the one in use
        low = high = 0.0;
        for (double t = 0.0; t < 20.0; t += 1.0 / 15.0) {
            const double autopilot = 2.0 + 0.4 + wander * t;
            if (t == 0.0) diff = 0.4;
            const Shoulders s = draw_shoulders(2.5, 2.0, down(t), 0.0, cam, wall(t), 2.0);
            const ShoulderHeights h = shoulder_heights(shoulder_fix(s.u1, s.v1, s.u2, s.v2, 0.0, cam, 1.72, p), feet_seen(t) ? s.feet : -1.0, 0.0, cam, 1.72, p);
            const double got = w.update(t, h, autopilot, autopilot - diff);
            if (got > 0.0) diff += (1.0 / 15.0) / (1.0 + 1.0 / 15.0) * (autopilot - got - diff);
            low = std::min(low, 2.0 - (autopilot - diff));   // how far the drone would sink
            high = std::max(high, 2.0 - (autopilot - diff));
        }
    };
    const auto no = [](double) { return 0.0; };
    const auto yes = [](double) { return true; };
    const auto crouch = [](double t) { return 0.6 * std::clamp(std::min(t - 6.0, 14.0 - t), 0.0, 1.0); };
    const auto behind = [](double t) { return t > 4.0 && t < 16.0 ? 1.2 : 0.0; };
    const auto cut = [](double t) { return t < 5.0 || t > 16.0; };
    for (const double wander : {0.1, 0.0, -0.1}) {
        double low, high;
        fly(no, no, yes, wander, low, high);
        CHECK(low > -0.15 && high < 0.15);
        fly(crouch, no, yes, wander, low, high);       // in full view
        CHECK(low > -0.25 && high < 0.25);
        fly(no, behind, yes, wander, low, high);       // legs behind a wall
        CHECK(low > -0.25 && high < 0.25);
        fly(crouch, behind, yes, wander, low, high);   // crouching behind it
        CHECK(low > -0.3 && high < 0.3);
        fly(crouch, no, cut, wander, low, high);       // crouching with the feet out of the picture
        CHECK(low > -0.3 && high < 0.3);
    }
}

TEST(a_camera_turned_off_the_nose)
{
    // F14: the lens 10 degrees left of the nose, the drone heading 30, the wearer straight ahead of the lens, 5 m off.
    Pose p;
    p.yaw_deg = 30.0;
    p.pitch_deg = 4.0;
    p.roll_deg = -2.0;
    const Pose c = as_camera_sees(p, -10.0);
    CHECK(near(c.yaw_deg, 20.0, 1e-9));
    // nose up 4 and rolled left 2: seen along an axis to the left the lens is raised a little less
    CHECK(near(c.pitch_deg, 4.0 * std::cos(10.0 * 3.14159265 / 180.0) - 2.0 * std::sin(10.0 * 3.14159265 / 180.0), 1e-6));
    // there and back is the same pose; 0 changes nothing
    const Pose b = as_camera_sees(c, 10.0);
    CHECK(near(b.yaw_deg, 30.0, 1e-9) && near(b.pitch_deg, 4.0, 1e-9) && near(b.roll_deg, -2.0, 1e-9));
    CHECK(as_camera_sees(p, 0.0).pitch_deg == 4.0);
    // 2 m/s at the wearer: over the ground it goes along heading 20, straight at them, not along the nose
    double f = 0.0, r = 0.0;
    along_axis(2.0, -10.0, f, r);
    CHECK(f > 1.9 && r < -0.3);
    const double course = p.yaw_deg + std::atan2(r, f) * 180.0 / 3.14159265358979323846;
    CHECK(near(course, 20.0, 1e-9) && near(std::hypot(f, r), 2.0, 1e-9));
    along_axis(2.0, 0.0, f, r);
    CHECK(f == 2.0 && r == 0.0);
}

TEST(far_off_the_box_height_gives_the_range)
{
    // line3, 2026-12-17: 12 m off, the feet's row swung metres with the pitch and the chase rocked with it. A 1.80 m person
    // seen from 2 m up by a level lens, the pitch read 1 degree wrong: the feet's row is far out, the box height hardly.
    const double pi = 3.14159265358979323846;
    CameraModel cam;
    cam.fx = cam.fy = 979.89;
    cam.mount_pitch_deg = 0.0;
    const double h = 2.0, person = 1.8;
    auto rows = [&](double d, double pitch_deg, double& y1, double& y2) {
        auto row = [&](double below) { return cam.cy + cam.fy * std::tan((std::atan(below / d) * 180.0 / pi + pitch_deg) * pi / 180.0); };
        y2 = row(h);
        y1 = row(h - person);
    };
    RangeParams rp;
    rp.person_height_m = person;
    double y1, y2;
    rows(12.0, 1.0, y1, y2);                                         // the picture as it is with the nose 1 degree down ...
    RangeEstimate off = estimate_range(600, y1, 640, y2, h, 0.0, cam, rp);   // ... read as level
    CHECK(off.source == "ground");
    CHECK(std::fabs(off.range_m - 12.0) > 1.0);                      // the feet's row: over a metre out (10.8 m)
    CHECK(std::fabs(off.height_m - 12.0) < 0.3);                     // the box height: close
    rp.far_height_from_m = 6.0;
    rp.far_height_to_m = 9.0;
    RangeEstimate on = estimate_range(600, y1, 640, y2, h, 0.0, cam, rp);
    CHECK(on.source == "ground");
    CHECK(near(on.range_m, on.height_m, 1e-9));                       // wholly the box height beyond 9 m
    rows(3.0, 0.0, y1, y2);                                          // near, all well: the feet's row as before
    RangeEstimate nearby = estimate_range(600, y1, 640, y2, h, 0.0, cam, rp);
    CHECK(near(nearby.range_m, 3.0, 1e-6));
    rows(7.5, 0.0, y1, y2);                                          // half way: the two agree, so the range is right
    CHECK(near(estimate_range(600, y1, 640, y2, h, 0.0, cam, rp).range_m, 7.5, 1e-6));
}

TEST(escape_widened_only_for_the_carried_distance)
{
    // A wearer comes on with the feet out of the picture; the carried distance falls slowly (walk17 flight 6: 1.94 m read, 1.28 true).
    auto up_at = [](double carried_near, const char* how) {
        EscapeClimbParams p;
        p.near_m = 0.7;
        p.lead_s = 0.4;
        p.carried_near_m = carried_near;
        EscapeClimb e(p);
        for (int i = 0; i < 40; ++i) {
            const double t = 0.07 * i, r = 2.6 - 0.05 * i;   // 0.7 m/s as read
            e.measure(t, r, how);
            if (e.update(t + 0.1, true)) {
                return r;
            }
        }
        return -1.0;
    };
    CHECK(up_at(1.4, "carried") > up_at(0.0, "carried") + 0.5);         // up 0.7 m sooner
    CHECK(near(up_at(1.4, "ground"), up_at(0.0, "ground"), 1e-9));      // with the feet in view: as before
    CHECK(near(up_at(1.4, "carried#2"), up_at(1.4, "carried"), 1e-9));  // a height jump mark does not hide it
}

TEST(escape_is_not_late_after_skipped_pictures_and_two_changes_of_measure)
{
    // Recorded, round cross_first4, place_gps_200_250_1 at 63 s: two pictures skipped, then the distance went from the feet to
    // the height and to the head within two pictures. Too few distances were left to take a speed from: the climb came with
    // the wearer at 1.08 m (measured) and left 0.33 m over their head.
    EscapeClimbParams p;
    p.near_m = 0.7;
    p.lead_s = 0.6;
    EscapeClimb e(p);
    const double t[] = {88.24, 88.37, 88.50, 88.64, 88.77, 88.90, 89.24, 89.37, 89.50, 89.64, 89.77};
    const double r[] = {3.14, 3.21, 3.00, 2.79, 2.64, 2.48, 1.76, 1.61, 1.40, 1.08, 0.86};
    const char* how[] = {"ground", "ground", "ground", "ground", "ground", "ground", "height", "head", "head", "head", "head"};
    double up_at = -1.0;
    for (int i = 0; i < 11 && up_at < 0.0; ++i) {
        e.measure(t[i], r[i] + 0.08, how[i]);
        if (e.update(t[i] + 0.2, true)) {  // as late as the pictures come, like the tests beside it
            up_at = r[i];
        }
    }
    CHECK(up_at >= 1.5);
}

TEST(lock_passes_only_to_a_track_in_view)
{
    for (const bool seen_only : {false, true}) {
        LockParams p;
        p.takeover_seen_only = seen_only;
        LockManager l(p);
        IdScores s;
        s.p_target = 0.98; s.p_not = 0.01; s.p_cant = 0.01; s.valid = true;
        for (int i = 0; i < 30; ++i) {
            l.add_evidence(1, s, i * 0.1);
            if (i == 10) {
                l.decide({1}, i * 0.1);
            }
            l.add_evidence(2, s, i * 0.1);
        }
        CHECK(l.locked_id() == 1);
        const std::vector<int> none;
        l.decide({1, 2}, 3.0, &none);
        CHECK(l.locked_id() == (seen_only ? 1 : 2));   // neither has a box
        const std::vector<int> two{2};
        l.decide({1, 2}, 3.1, &two);
        CHECK(l.locked_id() == 2);
    }
}

TEST(lost_again_the_drone_keeps_looking_and_comes_down_a_little)
{
    // the time limit: seen before and lost
    for (const double again : {0.0, 30.0}) {
        SafetyParams p;
        p.standby = true;
        p.lost_stop_s = 6.0;
        p.find_again_s = again;
        StateMachine m(p);
        m.update(0.0, false, false, true);
        m.update(0.1, true, true, true);
        m.update(1.0, false, true, true);
        CHECK(m.update(6.9, false, true, true) == State::Holding);
        CHECK(m.update(7.1, false, true, true) == (again > 0 ? State::Holding : State::Idle));
        if (again > 0) {
            CHECK(m.update(30.9, false, true, true) == State::Holding);
            CHECK(m.update(20.0, false, false, true) == State::Idle);  // the pilot takes over at any time
        }
    }
    {
        SafetyParams p;
        p.standby = true;
        p.lost_stop_s = 6.0;
        p.find_again_s = 30.0;
        StateMachine m(p);
        m.update(0.0, true, false, true);
        m.update(0.1, true, true, true);
        m.update(1.0, false, true, true);
        CHECK(m.update(31.1, false, true, true) == State::Idle);  // not for ever
    }
    LostTurnParams lp;
    lp.rate_deg_s = 45.0;
    LostTurn l(lp);
    CHECK(l.done());
    l.seen(0.5);
    CHECK(!l.done() && !l.done(true));
    for (int i = 0; i < 40; ++i) {
        l.rate(0.1);
    }
    CHECK(l.done() && !l.done(true));
    // up after a climb, then down to 0.6 m over the held height once nobody has been seen for 3 s
    EscapeClimbParams p;
    p.near_m = 0.7;
    p.lead_s = 0.6;
    p.unseen_s = 3.0;
    EscapeClimb e(p);
    double t = 0.0;
    for (; t < 1.2; t += 0.07) {
        e.measure(t, 3.0 - 1.8 * t, "ground");
        e.update(t + 0.1, true);
    }
    CHECK(e.active());
    e.update(t + 1.0, false);
    CHECK(e.down_speed(2.0, 2.0) < -1.0);                              // still going up
    e.update(t + 3.5, false);
    CHECK(e.active() && e.down_speed(3.5, 2.0) > 0.4);                 // coming down, at half a metre a second
    CHECK(near(e.down_speed(2.6, 2.0), 0.0, 1e-9));                    // to 0.6 over
}

TEST(escape_knows_the_drones_own_speed)
{
    auto climbs = [](double brake, double own0, double wearer, double from) {
        EscapeClimbParams p;
        p.near_m = 0.7;
        p.lead_s = 0.6;
        p.own_brake_m_s2 = brake;
        EscapeClimb e(p);
        double gap = from, own = own0, at = -1.0;
        for (double t = 0; t < 2.5 && gap > 0.2; t += 0.07) {
            e.measure(t, gap, "ground", own);
            if (e.update(t + 0.15, true, own)) {
                at = gap;
                break;
            }
            gap -= (own + wearer) * 0.07;
            own = t > 0.5 ? std::max(0.0, own - 3.0 * 0.07) : own;   // it brakes
        }
        return at;
    };
    CHECK(climbs(0.0, 1.5, 0.0, 2.75) > 0.0);                         // as it was: up from somebody who stands still
    CHECK(climbs(3.0, 1.5, 0.0, 2.75) < 0.0);                         // it only brakes
    CHECK(climbs(3.0, 0.0, 1.3, 3.5) > 1.5);                         // they come, the drone stands: up in good time
    CHECK(climbs(3.0, 1.0, 1.3, 4.0) > 1.5);                         // both: up in good time too
    CHECK(near(climbs(3.0, 0.0, 1.3, 3.5), climbs(0.0, 0.0, 1.3, 3.5), 1e-9));
}

TEST(the_width_is_not_believed_while_they_turn_round)
{
    auto nearest = [](double mistrust) {
        CarriedRangeParams p;
        p.mistrust = mistrust;
        CarriedRange c(p);
        double r = 9.0;
        // standing 2.3 m away and turning: the width says 1.3 m, first beside the feet, then alone
        for (int i = 0; i < 10; ++i) {
            c.update(0.07 * i, 2.3, i < 5 ? 2.3 : 1.3, -1.0, 0.0, 0.0, 0.0);
        }
        for (int i = 10; i < 20; ++i) {
            r = std::min(r, c.update(0.07 * i, -1.0, 1.3, 2.6, 0.0, 0.0, 0.0));
        }
        return r;
    };
    CHECK(nearest(1.0) > nearest(0.0) + 0.15);
    CarriedRangeParams p;
    p.mistrust = 1.0;
    CarriedRange c(p);
    c.update(0.0, 2.6, 2.5, -1.0, 0.0, 0.0, 0.0);
    CHECK(!c.turning(0.1, 0.35, 0.7));
    c.update(0.07, 2.6, 1.6, -1.0, 0.0, 0.0, 0.0);
    CHECK(c.turning(0.1, 0.35, 0.7) && c.turning(0.7, 0.35, 0.7) && !c.turning(0.9, 0.35, 0.7));
    c.update(1.5, 2.6, 4.5, -1.0, 0.0, 0.0, 0.0);                        // narrower, side-on: not that
    CHECK(!c.turning(1.6, 0.35, 0.7));
}

TEST(somebody_who_stops_near_is_not_read_as_walking_on)
{
    auto last = [](double head_err, double slowing) {
        CarriedRangeParams p;
        p.mistrust = 1.0;
        p.head_err_m = head_err;
        p.slowing_s = slowing;
        CarriedRange c(p);
        double r = 0.0, north = 0.0, d = 2.6, t = 0.0;
        for (int i = 0; i < 20; ++i, t += 0.07, north += 0.07) {         // both at 1 m/s, the feet in view; at the end they look wide
            c.update(t, d, i < 16 ? d : 0.6 * d, -1.0, 0.0, north, 0.0);
        }
        for (int i = 0; i < 18; ++i, t += 0.07, north += 0.07) {         // they stand, the drone flies on: 1.34 m at the end
            d -= 0.07;
            r = c.update(t, -1.0, 1.4 * d, 2.6, 0.0, north, 0.0, d, 0.5);
        }
        return r - d;
    };
    CHECK(last(0.0, 0.0) > 0.65);                                        // 0.76 m too far, with a width that misleads as well
    CHECK(last(0.15, 0.5) < 0.45);                                       // 0.36
}

TEST(somebody_who_comes_on_is_carried_on)
{
    auto err = [](bool keep) {
        CarriedRangeParams p;
        p.mistrust = 1.0;
        p.head_err_m = 0.15;
        p.slowing_s = 0.5;
        p.keep_coming = keep;
        CarriedRange c(p);
        double r = 0.0, d = 4.0, t = 0.0;
        for (int i = 0; i < 20; ++i, t += 0.07, d -= 0.084) {             // the drone stands, they come at 1.2 m/s, the feet in view
            c.update(t, d, d, -1.0, 0.0, 0.0, 0.0);
        }
        for (int i = 0; i < 12; ++i, t += 0.07, d -= 0.084) {             // the feet out of the picture; the width a little long
            r = c.update(t, -1.0, 1.15 * d, d + 0.6, 0.0, 0.0, 0.0);
        }
        return r - d;
    };
    CHECK(err(false) > 0.3);                                             // taken as stopping: read long
    CHECK(err(true) < err(false) - 0.12);                                // 0.40 m long, 0.23 with it (the width pulls long too)
}

TEST(no_approach_while_low)
{
    CHECK(near(not_while_low(0.8, 0.0, false, 0.5), 0.8, 1e-9));         // off
    CHECK(near(not_while_low(0.8, 1.6, false, 2.0), 0.0, 1e-9));         // the height is not confirmed by the picture yet
    CHECK(near(not_while_low(0.8, 1.6, true, 1.2), 0.0, 1e-9));
    CHECK(near(not_while_low(0.8, 1.6, true, 1.7), 0.8, 1e-9));
    CHECK(near(not_while_low(-0.8, 1.6, false, 0.5), -0.8, 1e-9));       // away from them: always
}

TEST(visual_height_goes_up_again_only_when_the_width_agrees)
{
    auto after = [](bool sure, double seconds) {
        VisualHeight h;
        double t = 0.0;
        for (int i = 0; i < 20; ++i, t += 0.07) {
            h.update(t, 2.0, 2.0);
        }
        for (double e = t + seconds; t < e; t += 0.07) {
            h.update(t, 1.8, 3.0, sure);                                 // the barometer sank by 1.2 m: the drone is at 3 m
        }
        return h.bias_m();
    };
    CHECK(near(after(false, 20.0), 0.0, 0.01));                          // half hidden or crouching, for all it knows: never
    CHECK(near(after(true, 1.5), 0.0, 0.01));                            // not at once either
    CHECK(near(after(true, 4.0), -1.2, 0.05));
}

TEST(a_retreat_ends_as_fast_as_it_began)
{
    auto steps = [](double unback) {
        ControllerParams p;
        p.forward_enabled = true;
        p.max_forward_m_s = 2.5;
        p.max_backward_m_s = 2.0;
        p.max_forward_accel_m_s2 = 2.0;
        p.max_brake_accel_m_s2 = 4.0;
        p.max_unback_accel_m_s2 = unback;
        p.filter_tau_s = 0.0;
        Controller c(p);
        double want = -2.0, v = 0.0;
        for (int i = 0; i < 40; ++i) {
            c.update(0.0, 0.0, 0.05, &want);
        }
        want = 1.0;
        int n = 0;
        while (v = c.update(0.0, 0.0, 0.05, &want).forward_m_s, v < -1e-6 && n < 100) {
            ++n;
        }
        return n;
    };
    CHECK(steps(0.0) >= 18 && steps(0.0) <= 20);                         // 1 s at 2 m/s2
    CHECK(steps(4.0) >= 8 && steps(4.0) <= 10);                          // half that
}

TEST(approach_slows_in_time_and_backs_away)
{
    ApproachParams off;
    CHECK(near(back_away(off, 0.5, 1.2, 2.0, 2.5, 1.0), 0.5, 1e-9) && near(lag_lead(off, 0.0, 1.2, 2.0), 0.0, 1e-9));
    ApproachParams p;
    p.lead = 1.5;
    p.back_away = 1.0;
    CHECK(near(lag_lead(p, 0.0, 1.0, 2.0), -1.5, 1e-9));                 // they stopped, the drone still flies: a firm brake
    CHECK(near(lag_lead(p, 0.0, 2.0, 2.0), -2.0, 1e-9));                 // never past the backward limit
    p.lead_from_m_s = 0.4;
    CHECK(near(lag_lead(p, 0.5, 0.8, 2.0), 0.5, 1e-9));                  // a little too fast, as with every step: left alone
    CHECK(near(lag_lead(p, 0.0, 1.0, 2.0), -0.9, 1e-9));
    p.lead_out = 1.0;
    CHECK(near(lag_lead(p, 0.0, -2.0, 2.0), 0.0, 1e-9));                 // ending a retreat: never forwards for it
    CHECK(near(lag_lead(p, -0.8, -2.0, 2.0), 0.0, 1e-9));                // -0.8 + (1.2 - 0.4), and no further than standing
    p.lead_out = 0.0;
    p.lead_from_m_s = 0.0;
    CHECK(near(lag_lead(p, 1.0, 0.4, 2.0), 1.0, 1e-9));                  // gathering speed: as asked
    CHECK(near(lag_lead(p, -1.0, -1.0, 2.0), -1.0, 1e-9));               // already there
    CHECK(near(back_away(p, 0.2, 0.2, 2.2, 2.5, 1.0), 0.2, 1e-9));       // noise
    CHECK(near(back_away(p, 0.2, 1.2, 4.0, 2.5, 1.0), 0.2, 1e-9));       // far off
    CHECK(near(back_away(p, 0.2, 1.2, 2.0, 2.5, 1.0), -1.7, 1e-9));      // they come: with them, and the distance back
    CHECK(near(back_away(p, -1.9, 1.2, 2.5, 2.5, 1.0), -1.9, 1e-9));     // the follow asks for more: that
    // whose speed is it: the drone flies at 1 m/s towards somebody who stands, then stands while they come at 1 m/s
    EscapeClimbParams ep;
    EscapeClimb mine(ep), his(ep);
    for (int i = 0; i < 8; ++i) {
        mine.measure(0.07 * i, 3.0 - 0.07 * i, "ground", 1.0);
        his.measure(0.07 * i, 3.0 - 0.07 * i, "ground", 0.0);
    }
    CHECK(near(mine.theirs(), 0.0, 0.01) && near(his.theirs(), 1.0, 0.01));
}

TEST(distance_carried_on_when_the_feet_leave_the_picture)
{
    CarriedRangeParams p;
    auto walk = [&](double v, double width_factor, double stop_after) {
        // seen with their feet from 4 m, coming at v m/s; under 2.4 m the feet are gone and only the width is left
        CarriedRange c(p);
        double d = 4.0, r = -1.0, worst = 0.0;
        for (double t = 0.0; t < 6.0; t += 0.07) {
            if (d > 2.4) {
                r = c.update(t, d, -1.0, -1.0, 30.0, 1.0, 2.0);
            } else {
                r = c.update(t, -1.0, d * width_factor, 2.5, 30.0, 1.0, 2.0);
                worst = std::max(worst, std::fabs(r - d));
            }
            if (d > stop_after) {
                d -= v * 0.07;
            }
        }
        return worst;
    };
    CHECK(walk(1.0, 1.0, 2.1) < 0.35);    // they stop at 2.1 m: no run on towards the drone
    CHECK(walk(1.0, 1.0, 0.8) < 0.35);    // they come on: followed all the way
    CHECK(walk(1.0, 1.15, 0.8) < 0.45);   // the width reads 15% long: never far off
    CarriedRange c(p);
    CHECK(c.update(0.0, -1.0, -1.0, 2.5, 0.0, 0.0, 0.0) < 0.0);          // nothing known
    CHECK(near(c.update(0.1, 2.5, -1.0, -1.0, 0.0, 0.0, 0.0), 2.5, 1e-9));
    double r = 0.0;
    for (double t = 0.2; t < 2.0; t += 0.07) {                           // the drone flies 0.5 m nearer, nothing else is seen
        r = c.update(t, -1.0, -1.0, -1.0, 0.0, 0.5 * (t - 0.2) / 1.8, 0.0);
    }
    CHECK(near(r, 2.0, 0.06));
    for (double t = 2.0; t < 3.0; t += 0.07) {                           // side-on they look half as wide, 5 m: the edge holds it
        r = c.update(t, -1.0, 5.0, 2.0, 0.0, 0.5, 0.0);
    }
    CHECK(r < 2.35);
    CHECK(near(c.update(9.0, -1.0, 1.4, 2.0, 0.0, 0.0, 0.0), 1.4, 1e-9));  // long unseen: begins again
}

TEST(find_again_by_place)
{
    FindAgainParams p;
    FindAgain off(p);
    off.seen(0.0, 0.0, 0.0);
    CHECK(!off.can_be(1.0, 0.0, 0.0, 2.0) && !off.worth_a_look(1.0, 3));
    p.window_s = 20.0;
    FindAgain f(p);
    CHECK(!f.can_be(1.0, 0.0, 0.0, 2.0));                // nobody has been followed yet
    f.seen(10.0, 5.0, 0.0);
    // recorded, walk2 walk_08: lost at 1.7 m, 5 s later standing 2.9 m away, some 3 m from where they were
    CHECK(f.can_be(15.0, 8.0, 0.0, 2.9));
    CHECK(!f.can_be(11.0, 12.0, 0.0, 4.0));              // nobody runs 7 m in a second
    CHECK(f.can_be(16.0, 12.0, 0.0, 4.0));               // but in 6 they may have walked it
    CHECK(!f.can_be(31.0, 5.0, 0.0, 2.0));               // too long ago
    CHECK(f.worth_a_look(40.0, 7) && f.worth_a_look(45.9, 7) && !f.worth_a_look(46.1, 7));
    CHECK(!f.worth_a_look(47.0, 7) && f.worth_a_look(47.0, 8));
    f.seen(50.0, 0.0, 0.0);
    CHECK(f.worth_a_look(51.0, 7));                      // followed in between: everybody may be looked at again
}

TEST(lock_adopted_by_place_takes_the_trust_along)
{
    // half of them goes out of sight behind a wall, the tracker starts a new track, and the shirt check leans slightly to "not target"
    const auto held_for = [](double trust, bool dropped_first, const IdScores& then) {
        LockParams p;
        p.per_second = true;
        p.rate_hz = 4;
        p.cap = 20;
        p.half_life_s = 20;
        p.clip_neg = 1.5;
        p.drop_at = -6;
        p.adopt_trust_max = trust;
        LockManager l(p);
        const IdScores yes{0.95, 0.01, 0.04, true}, no{0.01, 0.95, 0.04, true};
        double t = 0.0;
        for (; t < 6.0; t += 0.1) {
            l.add_evidence(1, yes, t);
            l.decide({1}, t);
        }
        CHECK(l.locked_id() == 1);
        for (; dropped_first && l.locked_id() == 1; t += 0.1) {
            l.add_evidence(1, no, t);
            l.decide({1}, t);
        }
        l.tracks_removed({1}, t);
        l.adopt(2);
        const double t0 = t;
        for (; l.locked_id() == 2 && t - t0 < 30.0; t += 0.1) {
            l.add_evidence(2, then, t);
            l.decide({2}, t);
        }
        return t - t0;
    };
    const IdScores half_hidden{0.08, 0.40, 0.52, true}, stranger{0.01, 0.95, 0.04, true};
    CHECK(held_for(0.0, false, half_hidden) < 3.0);       // as flown in low12
    CHECK(held_for(12.0, false, half_hidden) > 6.0);
    CHECK(held_for(12.0, false, stranger) < 4.0);
    CHECK(held_for(12.0, true, stranger) < 1.5);          // dropped for "not target" before: no trust to take along
}

TEST(the_wearers_old_track_is_their_ghost)
{
    LockParams p;
    p.per_second = true;
    LockManager l(p);
    const IdScores yes{0.95, 0.01, 0.04, true};
    double t = 0.0;
    for (; t < 6.0; t += 0.1) {
        l.add_evidence(1, yes, t);
        l.decide({1, 7}, t);
    }
    CHECK(l.locked_id() == 1 && !l.was_wearer(1) && !l.was_wearer(7));
    l.adopt(2);
    CHECK(l.was_wearer(1) && !l.was_wearer(2) && !l.was_wearer(7));   // 7 is somebody else: their crossing still counts
    l.pass_to(1);                                                     // and back again
    CHECK(!l.was_wearer(1) && l.was_wearer(2));
    l.tracks_removed({2}, t);
    CHECK(!l.was_wearer(2));
}

TEST(lock_adopted_by_place_lets_go_of_another_top)
{
    LockParams p;
    p.per_second = true;
    p.rate_hz = 4;
    p.cap = 20;
    p.clip_neg = 1.5;
    p.drop_at = -6;
    LockManager l(p);
    IdScores cant, no, yes;
    cant.p_cant = 0.98; cant.p_target = 0.01; cant.p_not = 0.01; cant.valid = true;
    no.p_not = 0.98; no.p_target = 0.01; no.p_cant = 0.01; no.valid = true;
    yes.p_target = 0.98; yes.p_not = 0.01; yes.p_cant = 0.01; yes.valid = true;
    double t = 0.0;
    for (int i = 0; i < 20; ++i, t += 0.07) {
        l.add_evidence(4, cant, t);
        l.decide({4}, t);
    }
    CHECK(!l.locked());
    l.adopt(4);
    CHECK(l.locked_id() == 4);
    for (int i = 0; i < 100; ++i, t += 0.07) {           // seven seconds of their back: kept
        l.add_evidence(4, cant, t);
        l.decide({4}, t);
    }
    CHECK(l.locked_id() == 4);
    const double t0 = t;
    while (l.locked() && t < t0 + 5.0) {
        l.add_evidence(4, no, t += 0.07);
        l.decide({4}, t);
    }
    CHECK(!l.locked() && t - t0 < 1.3);                  // another top: let go in about a second
}

TEST(escape_wants_the_wearer_to_get_wider)
{
    EscapeClimbParams p;
    p.near_m = 0.7;
    p.lead_s = 0.6;
    // widths by time; the distance closes the same way each time
    auto climbs = [&p](double share, auto width) {
        EscapeClimbParams q = p;
        q.wide_share = share;
        EscapeClimb e(q);
        for (double t = 0; t < 1.05; t += 0.07) {
            e.width(t, width(t));
            e.measure(t, 3.0 - 1.6 * t, "height");
            if (e.update(t + 0.1, true)) {
                return 3.0 - 1.6 * t;
            }
        }
        return -1.0;
    };
    auto comes = [](double t) { return 420.0 / (3.0 - 1.6 * t); };
    const double plain = climbs(0.0, comes);
    CHECK(plain > 1.4);
    CHECK(near(climbs(0.25, comes), plain, 1e-9));                                                   // a real one: not a moment later
    CHECK(climbs(0.25, [](double) { return 210.0; }) < 0.0);                                         // stands still, the drone tips
    CHECK(climbs(0.0, [](double) { return 210.0; }) > 0.0);                                          // (as it was)
    CHECK(climbs(0.25, [](double) { return -1.0; }) > 0.0);                                          // width not known: climb
    CHECK(climbs(0.25, [&](double t) { return t > 0.7 ? 0.8 * comes(t) : comes(t); }) > 1.4);        // arms drop for a moment
}

TEST(picture_height_counts_its_jumps)
{
    VisualHeight vh;
    double t = 0.0;
    for (int i = 0; i < 14; ++i, t += 0.1) vh.update(t, 1.6, 2.2);
    CHECK(vh.jumps() == 0);
    vh.update(t += 0.1, 1.6, 2.2);
    CHECK(vh.settled() && vh.jumps() == 1);
    for (int i = 0; i < 50; ++i, t += 0.1) vh.update(t, 1.6 + 0.002 * i, 2.2);
    CHECK(vh.jumps() == 1);
    for (int i = 0; i < 20; ++i, t += 0.1) vh.update(t, 2.3, 1.3);
    CHECK(vh.jumps() == 2);
}

TEST(picture_height_comes_back_after_the_autopilots_height_swings)
{
    // Recorded, package1 pkg_hand_07: the autopilot's height drifted 1.9 m low, then came back 1.5 m in 12 s. The picture was
    // right all along, but once the two were more than max_step_m apart every picture was left out for good: 1.0 m instead of 2.
    VisualHeight vh;
    double t = 0.0;
    for (; t < 3.0; t += 0.1) vh.update(t, 0.5, 2.2);
    CHECK(near(vh.bias_m(), -1.7, 0.02));
    // a few odd boxes are still left out, both ways
    for (int i = 0; i < 5; ++i, t += 0.1) vh.update(t, 0.5, 1.2);
    CHECK(near(vh.bias_m(), -1.7, 0.02));
    for (int i = 0; i < 5; ++i, t += 0.1) vh.update(t, 0.5, 2.2);
    // the picture says lower than believed, and keeps saying so: taken over (the drone goes up, away from the wearer)
    for (int i = 0; i < 20; ++i, t += 0.1) vh.update(t, 1.0, 1.1 + 0.05 * (i % 2));
    CHECK(near(vh.bias_m(), -0.125, 0.1));
    // the picture says much higher than believed (a wearer who crouches looks like that): never taken over, it would go down on them
    const double b = vh.bias_m();
    for (int i = 0; i < 60; ++i, t += 0.1) vh.update(t, 2.1, 3.6);
    CHECK(near(vh.bias_m(), b, 1e-9));
    // low readings that do not agree with each other are not a height
    for (int i = 0; i < 60; ++i, t += 0.1) vh.update(t, 2.1, i % 2 ? 1.3 : 0.5);
    CHECK(near(vh.bias_m(), b, 1e-9));
}

TEST(escape_climbs_only_from_someone_coming_at_the_drone)
{
    EscapeClimbParams p;
    p.near_m = 0.5;
    // step: a distance every 0.07 s; returns the distance at which it went up, or -1
    auto fly = [&p](auto range, double secs, double lost_at = 1e9) {
        EscapeClimb e(p);
        for (double t = 0; t < secs; t += 0.07) {
            if (t < lost_at) {
                e.measure(t, range(t));
            }
            if (e.update(t + 0.2, t < lost_at)) {
                return range(t);
            }
        }
        return -1.0;
    };
    CHECK(fly([](double t) { return 2.9 - 2.4 * t; }, 1.2) > 1.4);                           // walks back at the drone
    CHECK(fly([](double t) { return 1.1 + 1.8 * std::exp(-0.9 * t); }, 5.0) < 0.0);          // stops dead; the drone brakes to 1.1 m
    CHECK(fly([](double t) { return 2.5 + 0.2 * std::sin(2.0 * t); }, 20.0) < 0.0);          // an ordinary follow
    CHECK(fly([](double t) { return std::max(1.2, 2.0 - 0.6 * t); }, 3.0, 1.2) > 0.0);       // lost close by while coming nearer
    CHECK(fly([](double) { return 1.4; }, 3.0, 1.0) < 0.0);                                  // lost close by, standing still
    EscapeClimb e(p);
    for (double t = 0; t < 0.9; t += 0.07) {
        e.measure(t, 2.9 - 2.4 * t);
        e.update(t + 0.2, true);
    }
    CHECK(e.active() && e.update(5.0, false));                                                // unseen: stays up
    CHECK(near(e.down_speed(2.0, 2.0), -1.5, 1e-9) && near(e.down_speed(3.5, 2.0), 0.0, 1e-9));
    for (double t = 6.0; t < 8.0; t += 0.07) {
        e.measure(t, 2.6);
        e.update(t + 0.1, true);
    }
    CHECK(!e.active());                                                                       // seen well clear: back down
    p.near_m = 0.0;
    CHECK(fly([](double t) { return 2.9 - 2.4 * t; }, 1.2) < 0.0);                           // off
}

TEST(rejoin_takes_the_person_back_only_when_everyone_is_accounted_for)
{
    RejoinParams p;
    p.window_s = 3.0;
    // The wearer (2) far off and still; somebody (6) crosses in front; the wearer comes back as 7.
    struct Case {
        double crosser = -8.0, fresh = -0.06, fresh_x = 650, fresh_h = 240, back_at = 0.6;
        bool crosser_stays = true;
    };
    auto run = [&p](const Case& c) {
        Rejoin r(p);
        for (double t = 0; t < 8.0; t += 0.07) {
            std::vector<RejoinTrack> v;
            const bool gone = t > 2.0;
            const Box w = Box::from_centre(640, 400, 90, 250), x = Box::from_centre(1200 - 260 * t, 420, 130, 350);
            v.push_back({2, w, w, !gone, 20.0});
            v.push_back({6, x, x, c.crosser_stays || !gone, c.crosser});
            if (t > 2.0 + c.back_at) {
                const Box b = Box::from_centre(c.fresh_x, 395, 85, c.fresh_h);
                v.push_back({7, b, b, true, c.fresh});
            }
            if (const int n = r.update(t, 2, v); n >= 0) {
                return n;
            }
        }
        return -1;
    };
    CHECK(run({}) == 7);
    Case c;
    c.crosser_stays = false;               // the one who crossed has vanished too: the new one could be them
    CHECK(run(c) == -1);
    c = {};
    c.crosser = -1.0;                      // not yet ruled out
    CHECK(run(c) == -1);
    c = {};
    c.fresh = -2.0;                        // the checks speak against the new one
    CHECK(run(c) == -1);
    c = {};
    c.fresh_x = 900;                       // somewhere else
    CHECK(run(c) == -1);
    c = {};
    c.fresh_h = 350;                       // another size
    CHECK(run(c) == -1);
    c = {};
    c.back_at = 3.5;                       // too late
    CHECK(run(c) == -1);
    p.window_s = 0.0;
    CHECK(run({}) == -1);                  // off
}

TEST(camera_roll_turns_boxes_both_ways)
{
    // A person standing 2.5 m ahead, a little right of the middle, in the upright 960 by 1280 picture.
    const Box up{520, 400, 700, 1100};
    CameraRoll r;
    r.deg = 90;
    CHECK(r.up_w() == 960 && r.up_h() == 1280);
    const Box raw = r.to_raw(up);
    // Rolled to the left: the world's up is at the right edge, so the head is at the larger x; the drone's right is down.
    CHECK(near(raw.x1, 180, 1e-9) && near(raw.x2, 880, 1e-9) && near(raw.y1, 520, 1e-9) && near(raw.y2, 700, 1e-9));
    for (const int deg : {0, 90, 180, 270}) {
        r.deg = deg;
        const Box in{100, 200, 160, 420}, b = r.to_upright(r.to_raw(in));
        CHECK(near(b.x1, in.x1, 1e-9) && near(b.y1, in.y1, 1e-9) && near(b.x2, in.x2, 1e-9) && near(b.y2, in.y2, 1e-9));
        const Box w = r.to_raw(in);
        CHECK(w.x2 > w.x1 && w.y2 > w.y1 && w.x1 >= 0 && w.y1 >= 0 && w.x2 <= r.raw_w && w.y2 <= r.raw_h);
        CHECK((deg % 180 == 0) == near(w.w(), in.w(), 1e-9));
    }
}

TEST(lost_turn_goes_to_the_side_they_left_by_and_stops)
{
    LostTurnParams p;
    p.rate_deg_s = 45.0;
    p.max_turn_deg = 90.0;
    LostTurn l(p);
    CHECK(l.rate(0.1) == 0.0);                       // nobody seen yet
    l.seen(-0.37);
    double turned = 0.0;
    for (int i = 0; i < 100; ++i) {
        turned += l.rate(0.05) * 0.05;
    }
    CHECK(near(turned, -90.0, 3.0));                 // left, and no further than the limit
    l.seen(0.5);
    CHECK(near(l.rate(0.05), 45.0, 1e-9));           // seen again and lost to the right: a new turn
    l.seen(0.05);
    CHECK(l.rate(0.05) == 0.0);                      // lost in the middle (hidden behind something): hover
    LostTurn off;
    off.seen(0.9);
    CHECK(off.rate(0.05) == 0.0);                    // off by default
}

TEST(follow_catches_up_with_more_room_than_it_keeps_pace)
{
    const auto run = [](double catch_floor, double away, double walking) {
        FollowParams p;
        p.standoff_m = 2.5;
        p.gain = 1.2;
        p.brake_floor_m = 1.3;
        p.max_forward_m_s = 2.5;
        p.max_backward_m_s = 2.0;
        p.catch_floor_m = catch_floor;
        Follow f(p);
        for (int i = 0; i <= 12; ++i) {
            f.measure(0.1 * i, away + walking * (0.1 * i - 1.2), 0.0, Pose{});
        }
        return f.command(1.2, Pose{}, 0.0).forward_m_s;
    };
    CHECK(run(1.9, 3.6, 1.3) < run(0.0, 3.6, 1.3) - 0.3);              // hurrying after them: slower than before ...
    CHECK(run(1.9, 3.6, 1.3) > 1.45);                                  // ... and still faster than they walk
    CHECK(near(run(1.9, 2.9, 1.4), std::min(run(0.0, 2.9, 1.4), 1.6), 0.05));   // keeping pace: their speed and a little
    CHECK(near(run(1.9, 8.0, 1.3), run(0.0, 8.0, 1.3), 1e-6));         // far off there is room enough
    CHECK(near(run(1.9, 2.0, 0.0), run(0.0, 2.0, 0.0), 1e-6));         // backing away is not touched
}

TEST(follow_brakes_earlier_for_a_person_walking_up)
{
    for (const bool closing : {false, true}) {
        FollowParams p;
        p.standoff_m = 2.5;
        p.gain = 0.8;
        p.brake_floor_m = 1.3;
        p.brake_closing = closing;
        p.max_forward_m_s = 2.5;
        p.max_backward_m_s = 1.0;
        const auto run = [&](double w) {   // the person 3.6 m away now, walking at w (towards the drone: negative)
            Follow f(p);
            for (int i = 0; i <= 12; ++i) {
                f.measure(0.1 * i, 3.6 + w * (0.1 * i - 1.2), 0.0, Pose{});
            }
            return f.command(1.2, Pose{}, 0.0).forward_m_s;
        };
        const double up = run(-1.3), still = run(0.0), away = run(1.3);
        CHECK(away > still && still > up);
        static double up_without = 0.0, still_without = 0.0, away_without = 0.0;
        if (!closing) {
            up_without = up, still_without = still, away_without = away;
        } else {
            CHECK(up <= up_without && near(still, still_without, 1e-6) && near(away, away_without, 1e-6));
        }
    }
    // 2.3 m away and walking up at 1.3 m/s: back away, at once.
    FollowParams p;
    p.standoff_m = 2.5;
    p.brake_floor_m = 1.3;
    p.max_backward_m_s = 1.0;
    p.gain = 0.8;
    double v[2];
    for (const bool closing : {false, true}) {
        p.brake_closing = closing;
        Follow f(p);
        for (int i = 0; i <= 12; ++i) {
            f.measure(0.1 * i, 2.3 - 1.3 * (0.1 * i - 1.2), 0.0, Pose{});
        }
        v[closing] = f.command(1.2, Pose{}, 0.0).forward_m_s;
    }
    CHECK(v[1] < 0.0 && v[1] <= v[0]);
}

TEST(follow_brakes_for_a_person_who_may_be_nearer)
{
    FollowParams p;
    p.standoff_m = 3.0;
    p.gain = 0.8;
    p.brake_floor_m = 1.3;
    p.brake_accel_m_s2 = 2.0;
    p.brake_react_s = 0.5;
    p.max_forward_m_s = 2.5;
    p.max_backward_m_s = 1.0;
    Follow f(p);
    Pose at;   // at the origin, facing north; the plain reading says 4 m, steady
    for (int i = 0; i < 12; ++i) {
        f.measure(0.1 * i, 4.0, 0.0, at);
    }
    const double plain = f.command(1.15, at, 0.0).forward_m_s;
    CHECK(plain > 0.3);
    f.maybe_nearer(1.1, 1.5, 0.0, at);              // but they may be 1.5 m away: do not go there
    CHECK(f.command(1.15, at, 0.0).forward_m_s <= 0.0);
    f.measure(1.5, 4.0, 0.0, at);
    f.measure(1.6, 4.0, 0.0, at);
    CHECK(f.command(1.65, at, 0.0).forward_m_s > 0.3);   // half a second later it is over
    f.maybe_nearer(1.7, 3.8, 0.0, at);              // far enough: nothing changes
    CHECK(f.command(1.75, at, 0.0).forward_m_s > 0.3);
}

TEST(a_cut_off_person_cannot_jump_away)
{
    CutRangeLimit lim(1.0);
    CHECK(near(lim.limit(10.0, 2.8, false, 0.0, 0.0, 0.0), 2.8, 1e-9));   // feet seen: as it is
    CHECK(near(lim.limit(10.2, 1.5, true, 0.0, 0.0, 0.0), 1.5, 1e-9));    // nearer is always believed
    CHECK(near(lim.limit(10.4, 3.3, true, 0.0, 0.0, 0.0), 1.7, 1e-9));    // turned side-on: 0.2 s at 1 m/s farther
    CHECK(near(lim.limit(10.6, 3.3, true, 0.0, -1.0, 0.0), 2.9, 1e-9));   // the drone's own 1 m back adds to it
    CHECK(near(lim.limit(10.8, 3.3, false, 0.0, -1.0, 0.0), 3.3, 1e-9));  // feet seen again: as it is
    CHECK(near(lim.limit(14.0, 5.0, true, 0.0, 0.0, 0.0), 5.0, 1e-9));    // too old to hold it to
    CHECK(lim.limit(14.1, -1.0, true, 0.0, 0.0, 0.0) < 0.0);              // no range stays no range
    CutRangeLimit off;
    off.limit(1.0, 1.4, true, 90.0, 0.0, 0.0);
    CHECK(near(off.limit(1.2, 3.3, true, 90.0, 0.0, 0.0), 3.3, 1e-9));    // off by default
}

TEST(cut_off_feet_take_the_width_into_account)
{
    // The camera as mounted (level, 960 x 1280 turned upright), 2.1 m up by the node's height, the wearer 1.5 m away: the
    // feet are below the picture. The head's row, 0.1 m of height error in it, reads far too long; the width does not.
    CameraModel cam;
    cam.width = 960;
    cam.height = 1280;
    cam.fx = cam.fy = 979.8;
    cam.cx = 480;
    cam.cy = 640;
    cam.mount_pitch_deg = 0.0;
    RangeParams p;
    p.person_height_m = 1.8;
    p.person_width_m = 0.6;
    p.head_above_min_m = 0.3;
    const double f = 979.8, d = 1.5, lens = 2.0, node_height = 2.15;
    const double half = 0.5 * f * 0.6 / d, head = 640.0 + f * (lens - 1.8) / d;
    const RangeEstimate before = estimate_range(480 - half, head, 480 + half, 1280, node_height, 0.0, cam, p);
    CHECK(before.source == "head" && before.range_m > 2.0);
    p.cut_nearest = true;
    const RangeEstimate after = estimate_range(480 - half, head, 480 + half, 1280, node_height, 0.0, cam, p);
    CHECK(after.source == "width" && near(after.range_m, d, 0.05));
    // The hands' share comes in gradually: none of it just after the feet go, all of it once the edge is above the hands.
    p.cut_width_frac = 0.9;
    const auto at = [&](double range) {
        const double hw2 = 0.5 * f * 0.6 / range, y = 640.0 + f * (lens - 1.8) / range;
        return estimate_range(480 - hw2, y, 480 + hw2, 1280, lens, 0.0, cam, p).range_m;
    };
    CHECK(near(at(2.9), 2.9, 0.03));
    CHECK(near(at(1.5), 1.35, 0.03));
    for (double r = 1.3; r < 2.9; r += 0.05) {
        CHECK(at(r + 0.05) > at(r) && at(r + 0.05) - at(r) < 0.1);   // no step on the way
    }
    p.cut_width_frac = 1.0;
    // Cut at the picture's side as well: half the person shows, so the width reads long; never nearer than the truth.
    const RangeEstimate side = estimate_range(0, head, half, 1280, node_height, 0.0, cam, p);
    CHECK(side.range_m >= d - 0.05);
    // The feet in the picture: the setting changes nothing.
    const double far = 4.0, hw = 0.5 * f * 0.6 / far;
    const double y1 = 640.0 + f * (lens - 1.8) / far, y2 = 640.0 + f * lens / far;
    const RangeEstimate a = estimate_range(480 - hw, y1, 480 + hw, y2, lens, 0.0, cam, p);
    p.cut_nearest = false;
    const RangeEstimate b = estimate_range(480 - hw, y1, 480 + hw, y2, lens, 0.0, cam, p);
    CHECK(a.source == b.source && near(a.range_m, b.range_m, 1e-9));
}

TEST(ground_flow_solver_survives_bad_input)
{
    // PX4's relative altitude is NaN until it has a home position; the height then crashed the node at take-off in 5 of
    // 16 flights (round gfn13, 2026-12-11). Any bad input gives "no estimate", never a crash or a NaN.
    const double nan = std::numeric_limits<double>::quiet_NaN();
    GfCamera cam;
    std::vector<std::array<double, 2>> uv0, uv1, far;
    for (int i = 0; i < 60; ++i) {
        uv0.push_back({200.0 + (i * 37) % 800, 560.0 + (i * 53) % 380});
        uv1.push_back({uv0.back()[0] + 3.0, uv0.back()[1] + 5.0});
        far.push_back({(i * 7919) % 1280 + 0.0, (i * 104729) % 960 + 0.0});
    }
    const GfAttitude a{30.0, -4.0, 2.0}, bad{nan, 0.0, 0.0};
    for (const double h : {nan, 0.0, -1.0, std::numeric_limits<double>::infinity()}) {
        CHECK(!gf_solve_move(uv0, uv1, a, a, h, cam).ok);
    }
    CHECK(!gf_solve_move(uv0, uv1, bad, a, 2.3, cam).ok);
    CHECK(!gf_solve_move(uv0, uv1, a, bad, 2.3, cam).ok);
    for (const double h : {0.05, 0.33, 2.3, 30.0}) {   // points tracked to nonsense: a finite answer or none
        const GfSolve s = gf_solve_move(uv0, far, a, a, h, cam);
        CHECK(!s.ok || (std::isfinite(s.move_ned[0]) && std::isfinite(s.move_ned[1]) && std::isfinite(s.move_ned[2])));
    }
}

TEST(ground_flow_solves_the_camera_move_exactly)
{
    // Ground points on z = 0 (NED down = +height below the camera), the camera at 2.3 m, tilted with roll and pitch,
    // moving 0.12 m north, -0.05 m east and 0.01 m down while turning 3 degrees: the solver returns that move.
    GfCamera cam;
    GfAttitude a0{30.0, -4.0, 2.0}, a1{33.0, -6.0, 1.0};
    const double h = 2.3;
    const Vec3 move{0.12, -0.05, 0.01};
    const Mat3 r0 = gf_camera_to_world(a0, cam), r1 = gf_camera_to_world(a1, cam);
    std::vector<std::array<double, 2>> uv0, uv1;
    for (int i = 0; i < 400; ++i) {
        const double u = 40.0 + (i * 37) % 1200, v = 520.0 + (i * 53) % 430;
        const Vec3 rc{(u - cam.cx) / cam.f_px, (v - cam.cy) / cam.f_px, 1.0};
        Vec3 rw{};
        for (int k = 0; k < 3; ++k) {
            rw[k] = r0[k][0] * rc[0] + r0[k][1] * rc[1] + r0[k][2] * rc[2];
        }
        if (rw[2] < 0.05) {
            continue;
        }
        const double s = h / rw[2];
        const Vec3 p{s * rw[0] - move[0], s * rw[1] - move[1], s * rw[2] - move[2]};  // relative to the second camera
        const Vec3 pc{r1[0][0] * p[0] + r1[1][0] * p[1] + r1[2][0] * p[2], r1[0][1] * p[0] + r1[1][1] * p[1] + r1[2][1] * p[2],
                      r1[0][2] * p[0] + r1[1][2] * p[1] + r1[2][2] * p[2]};
        if (pc[2] < 0.3) {
            continue;
        }
        uv0.push_back({u, v});
        uv1.push_back({cam.f_px * pc[0] / pc[2] + cam.cx, cam.f_px * pc[1] / pc[2] + cam.cy});
    }
    const GfSolve s = gf_solve_move(uv0, uv1, a0, a1, h, cam);
    CHECK(s.ok);
    CHECK(near(s.move_ned[0], move[0], 1e-4) && near(s.move_ned[1], move[1], 1e-4) && near(s.move_ned[2], move[2], 1e-4));
    // A tenth of the points tracked to the wrong place: thrown out, the move still within 5 mm.
    for (std::size_t i = 0; i < uv1.size(); i += 10) {
        uv1[i][0] += 40.0;
    }
    const GfSolve s2 = gf_solve_move(uv0, uv1, a0, a1, h, cam);
    CHECK(s2.ok && near(s2.move_ned[0], move[0], 5e-3) && near(s2.move_ned[1], move[1], 5e-3));
    // Body frame: flying north at 1 m/s while facing east reads as moving left (-y) in FRD.
    const Vec3 vb = gf_ned_to_body(Vec3{1.0, 0.0, 0.0}, GfAttitude{90.0, 0.0, 0.0});
    CHECK(near(vb[0], 0.0, 1e-9) && near(vb[1], -1.0, 1e-9));
}

TEST(first_look_turns_until_somebody_is_seen)
{
    FirstLookParams p;
    p.rate_deg_s = 20.0;
    p.max_turn_deg = 400.0;
    FirstLook f(p);
    CHECK(f.rate(0.05) == 0.0);           // not engaged yet: nothing to look for
    f.engaged();
    double turned = 0.0;
    for (int i = 0; i < 1000; ++i) {
        turned += f.rate(0.05) * 0.05;
    }
    CHECK(near(turned, 400.0, 1.5));      // once round and a bit, then it stays where it is
    f.engaged();
    CHECK(f.rate(0.05) == 20.0);
    CHECK(near(f.towards(0.5), 15.0, 1e-9) && f.towards(-9.0) == -20.0);
    f.seen();
    CHECK(!f.looking() && f.rate(0.05) == 0.0 && f.towards(0.5) == 0.0);   // a later loss is LostTurn's
    FirstLook off;
    off.engaged();
    CHECK(off.rate(0.05) == 0.0);
}

TEST(first_look_begins_where_they_were_last_seen)
{
    FirstLookParams p;
    p.rate_deg_s = 20.0;
    FirstLook f(p);
    f.engaged(-35.0);
    CHECK(f.rate(0.05) < 0.0 && f.turned_deg() > 0.0);                   // to the left, and it counts how far all the same
    f.engaged(35.0);
    CHECK(f.rate(0.05) > 0.0);
    f.engaged();
    CHECK(f.rate(0.05) > 0.0);                                           // not known: right, as before
}

TEST(first_look_has_its_own_time_limit_and_a_loss_keeps_the_old_one)
{
    SafetyParams p = standby_params();
    p.lost_stop_s = 6.0;
    p.first_look_s = 45.0;
    StateMachine sm(p);
    sm.update(0.0, false, false, true);
    CHECK(sm.update(1.0, false, true, true) == State::Holding);
    CHECK(sm.update(40.0, false, true, true) == State::Holding);      // still looking
    CHECK(sm.update(41.0, true, true, true) == State::Tracking);
    CHECK(sm.update(42.0, false, true, true) == State::Lost);
    CHECK(sm.update(47.0, false, true, true) == State::Holding);
    CHECK(sm.update(48.1, false, true, true) == State::Idle);         // seen once: 6 s, as before
    sm.update(49.0, false, false, true);
    CHECK(sm.update(50.0, false, true, true) == State::Holding);      // engaged again: the long limit again
    CHECK(sm.update(94.0, false, true, true) == State::Holding);
    CHECK(sm.update(95.1, false, true, true) == State::Idle);
    CHECK(sm.dropped_for_target_loss());                              // PX4 is asked for Hold
    CHECK(sm.update(96.0, true, false, true) == State::Idle);
    StateMachine q(p);
    q.update(0.0, false, false, true);
    q.update(1.0, false, true, true);
    CHECK(q.update(2.0, false, false, true) == State::Idle);          // the pilot ends the looking at once
}

TEST(first_approach_is_slow_until_it_has_arrived_once)
{
    FirstApproach a(0.8);
    CHECK(a.limit(2.5, 7.0, 2.5, 0.0) == 2.5);                // not engaged: the follow's own speed
    a.engaged();
    CHECK(near(a.limit(2.5, 7.0, 2.5, 0.0), 0.8, 1e-9));
    CHECK(near(a.limit(2.5, 7.0, 2.5, 1.4), 2.2, 1e-9));      // they walk away: their speed on top
    CHECK(near(a.limit(2.5, 7.0, 2.5, -1.4), 0.8, 1e-9));     // they walk up: no slower than the approach itself
    CHECK(a.limit(0.3, 7.0, 2.5, 0.0) == 0.3 && a.limit(-1.0, 7.0, 2.5, 0.0) == -1.0);   // never faster, backing untouched
    CHECK(near(a.limit(2.5, -1.0, 2.5, 0.0), 0.8, 1e-9));     // no range: still slow
    CHECK(!a.arrived() && a.limit(2.0, 2.9, 2.5, 0.0) == 2.0 && a.arrived());
    CHECK(a.limit(2.5, 6.0, 2.5, 0.0) == 2.5);                // later the follow may catch up as it did
    FirstApproach off;
    off.engaged();
    CHECK(off.limit(2.5, 7.0, 2.5, 0.0) == 2.5);
}

TEST(goal_height_waits_for_the_picture)
{
    GoalHeight g(true, 2.0);
    CHECK(!g.take(true));                 // not engaged
    g.engaged();
    CHECK(!g.take(false));
    CHECK(g.take(true) && !g.take(true)); // once
    g.engaged();
    CHECK(g.take(true));
    GoalHeight off(false, 2.0);
    off.engaged();
    CHECK(!off.take(true));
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
