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
    // Forward speed now, from the drone's current pose and the horizontal error the yaw loop is using.
    FollowOut command(double t, const Pose& now, double error_x) const;
    void reset()
    {
        pts_.clear();
        first_reject_t_ = -1.0;
        integral_ = 0.0;
        last_cmd_t_ = -1.0;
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
    double first_reject_t_ = -1.0;
    mutable double integral_ = 0.0;   // the slow correction, m/s (command() is called once a control step)
    mutable double last_cmd_t_ = -1.0;
};
