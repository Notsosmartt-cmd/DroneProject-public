// Slow follow (STAGED_PLAN Stage 5): forward speed that keeps the target at the standoff distance.
//
// Each frame's range and bearing, with the drone's pose when the frame was taken, give the target's position on the
// ground (PX4's local frame). A straight-line fit over the last window_s gives its velocity. The command is the
// target's speed along the drone's view (so a walking target is matched rather than chased) plus a proportional term
// on the distance error predicted for now, which also takes out the frame's delay.
#pragma once

#include <deque>

#include "control/pose_history.hpp"

struct FollowParams {
    double standoff_m = 9.0;         // distance to keep, m (Stage 5: 8-10 m)
    double gain = 0.4;               // m/s per metre of distance error
    double deadband_m = 0.5;
    double max_forward_m_s = 1.5;
    double max_backward_m_s = 0.5;
    double feedforward = 1.0;        // share of the target's speed along the view added to the command
    // Nearer than the standoff the target's own speed is not added: a person who has just stopped still has a walking
    // speed in the fit for about window_s, and it flew the drone over them at a 2 m standoff (audit finding 81).
    // The share fades from full at the standoff to none ff_fade_m nearer; 0 keeps the old behaviour (always full).
    double ff_fade_m = 0.0;
    // The fade begins this far inside the standoff, not at it (round R005: beginning at the standoff, with a small dead
    // band, the drone slowed whenever it reached the set distance and then had to catch up, over and over).
    double ff_fade_start_m = 0.0;
    // Braking room (round R005). A person can stop dead; the drone then needs its reaction time and its braking
    // distance. Forward speed is kept to what still stops brake_floor_m short of them:
    //   v <= sqrt(2 a (range - floor)) - a x react.   0 = off.
    // Inside the floor this is negative, so the drone backs away.
    double brake_floor_m = 0.0;
    double brake_accel_m_s2 = 2.0;
    double brake_react_s = 0.5;
    // Catching up needs more room than keeping pace (problem F22, 2026-12-19): the drone came on at 2 m/s from behind when they turned round,
    // and the two met 1.3 s later. Speed beyond their own (and catch_extra_m_s) is kept to what still stops catch_floor_m short of them; their
    // own speed stays under brake_floor_m alone. With 1.6 m for both, the turning walks went from 60 to 72% good and the straight line from 95
    // to 74%: at a brisk walk it could not keep up. 0 = off.
    double catch_floor_m = 0.0;
    double catch_extra_m_s = 0.2;
    // The rule above is for a person who stops dead. One who walks towards the drone closes the gap as well: with this on
    // their own speed is taken off the limit. Flown 2026-12-12: no gain shown (finding 151); off.
    bool brake_closing = false;
    // The measured distance is shrinking: the person has stopped or is coming back, whatever the fit (0.5-1.5 s long) still
    // says of their speed. That speed is added in full up to closing_from m/s of shrinking and not at all from closing_to;
    // only nearer than the standoff + 0.7 m, so catching up from far off is not slowed. 0 = off (problem F17).
    double closing_from_m_s = 0.2;
    double closing_to_m_s = 0.0;
    // No backing away from a person who is already walking away (round R023): at each corner of the follow course the
    // person slows, the drone closes to about 1.1 m, and the floor and the distance error then backed it away at up to
    // 1.25 m/s just as the person set off again, so the gap overshot to 4.1-4.7 m. When the person's speed away from
    // the drone is at least depart_hold_m_s and the gap is at least depart_hold_min_m, the drone holds instead of
    // backing. 0 = off.
    double depart_hold_m_s = 0.0;
    double depart_hold_min_m = 1.0;
    // Fade the person's speed only while it is falling (round R024): the fade is there for a person who stops, but at a
    // corner it also kept the drone still while the person set off again, and the gap overshot to 4.1-4.7 m (R023).
    // When the person's speed away from the drone has risen by more than ff_rise_m_s over the last ff_rise_window_s,
    // their speed is added in full. 0 = off.
    double ff_rise_m_s = 0.0;
    double ff_rise_window_s = 0.4;
    // A slow correction on the distance error, without the dead band, so the drone does not sit a constant few tenths
    // of a metre off the set distance (round R004: 0.4 m beyond it). m/s per metre-second; 0 = off. The correction
    // is kept within +-integral_max_m_s and dies away quickly once the error changes sign.
    double integral_gain = 0.0;
    double integral_max_m_s = 0.3;
    // A second, short fit over the last fast_window_s. When its speed differs from the long fit's by more than
    // fast_switch_m_s the person has just stopped, started or turned, and the short fit is used: the long one would
    // carry the old speed for most of its window. 0 = off (the long fit only).
    double fast_window_s = 0.0;
    double fast_switch_m_s = 0.35;
    double window_s = 1.5;           // target positions fitted for its velocity
    double min_span_s = 0.5;         // shorter fits give no velocity
    double max_target_speed = 2.5;   // m/s; faster fits are scaled down to this
    double max_age_s = 0.6;          // no range for this long: no forward command
    double centre_full = 0.2;        // forward (not backward) speed at full strength while |error_x| <= this ...
    double centre_zero = 0.6;        // ... and none from here: moving along the nose is not toward an off-centre target
    // A new position further from the fitted track than gate_m + gate_speed x time since the last accepted one is
    // not the same walking person (a box that slid onto someone behind or in front): it is left out. After
    // gate_reset_s of nothing but such positions the fit starts again from them.
    double gate_m = 1.5;
    double gate_speed = 3.0;
    double gate_reset_s = 1.5;
};

struct FollowOut {
    bool active = false;             // a recent range exists
    double forward_m_s = 0.0;
    double range_now_m = -1.0;       // predicted distance along the view now
    double target_along_m_s = 0.0;   // target's estimated speed along the view (+ = walking away)
};

class Follow {
public:
    explicit Follow(const FollowParams& p) : p_(p) {}

    // A frame's range (m, along the view), the target's bearing from the nose at capture (deg, clockwise +) and the
    // drone's pose at capture. Returns false when the position was left out as too far from the target's track.
    bool measure(double t_capture, double range_m, double bearing_deg, const Pose& at_capture);
    // The person may be nearer than measure() was told (feet cut off and the readings disagree, finding 144): for the next
    // half second the forward speed is also kept to what stops brake_floor_m short of this place. It brakes and nothing
    // else: used as the follow's own distance the same reading made the drone fall back and then rush (finding 147).
    void maybe_nearer(double t_capture, double range_m, double bearing_deg, const Pose& at_capture);
    // Forward speed now, from the drone's current pose and the horizontal error the yaw loop is using.
    // closing_m_s: how fast the camera's distance to the person is shrinking now (EscapeClimb::closing).
    FollowOut command(double t, const Pose& now, double error_x, double closing_m_s = 0.0) const;
    void reset()
    {
        near_t_ = -1.0;
        pts_.clear();
        first_reject_t_ = -1.0;
        integral_ = 0.0;
        last_cmd_t_ = -1.0;
        along_hist_.clear();
    }
    double integral() const { return integral_; }

    // Target position and velocity at time t from the fit (exposed for the unit tests). False with no points.
    bool target_at(double t, double& north, double& east, double& v_north, double& v_east) const;

private:
    struct Point {
        double t, north, east;
    };
    // Straight-line fit of the points from index first on: position at the newest point and velocity. False when
    // there are too few points or too short a span for a velocity.
    bool fit(std::size_t first, double& north, double& east, double& v_north, double& v_east) const;

    FollowParams p_;
    std::deque<Point> pts_;
    double near_t_ = -1.0, near_north_ = 0.0, near_east_ = 0.0;  // maybe_nearer()
    double first_reject_t_ = -1.0;
    mutable double integral_ = 0.0;   // the slow correction, m/s (command() is called once a control step)
    mutable double last_cmd_t_ = -1.0;
    mutable std::deque<std::pair<double, double>> along_hist_;   // (time, the person's speed away), for ff_rise_m_s
};
