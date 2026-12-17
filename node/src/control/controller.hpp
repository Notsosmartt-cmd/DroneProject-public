// Turns the target's place in the image into a yaw rate and a forward speed.
//
// Inputs, both dimensionless:
//   error_x: horizontal offset of the box centre from the image centre, divided by half the image width
//            (-1 at the left edge, +1 at the right edge). Positive means the target is to the right.
//   error_h: (desired box height - box height) / desired box height. Positive means the target is too far.
// Outputs follow MAVSDK's VelocityBodyYawspeed: yaw rate positive = clockwise seen from above (turn right),
// forward speed positive = forward.
#pragma once

struct ControllerParams {
    double yaw_gain_deg_s = 40.0;     // deg/s per unit of error_x
    double forward_gain_m_s = 1.0;    // m/s per unit of error_h
    double deadband_x = 0.05;
    double deadband_h = 0.10;
    double max_yaw_rate_deg_s = 30.0; // cap, both directions
    double max_forward_m_s = 1.5;
    double max_backward_m_s = 0.5;
    double filter_tau_s = 0.3;        // first-order low-pass on the outputs; 0 = off
    double brake_filter_tau_s = -1.0;    // the forward speed's smoothing when slowing down or backing away; below 0: as above
    bool forward_enabled = false;     // yaw-track only until the slow-follow stage
    // Largest change of the forward command per second, both ways; 0 = no limit. A quad leans to accelerate, and a
    // forward camera tips with it: a 1.5 m/s step tipped the picture about 150 px between two of the Pi's frames
    // and the tracker lost the target (slow follow, 2026-12-08).
    double max_forward_accel_m_s2 = 0.0;
    double max_unback_accel_m_s2 = 0.0; // ending a backward speed: the same limit up to a standstill; 0: as gathering forward speed (F20)
    double max_brake_accel_m_s2 = 0.0;  // the same limit when slowing down or backing away; 0: as above
};

struct Command {
    double yaw_rate_deg_s = 0.0;
    double forward_m_s = 0.0;
};

class Controller {
public:
    explicit Controller(const ControllerParams& p) : p_(p) {}

    // One control step. dt_s is the time since the previous step. With forward_m_s given (slow follow's range
    // controller, control/follow.hpp), it replaces the box-height law; either way the caps and filter apply.
    Command update(double error_x, double error_h, double dt_s, const double* forward_m_s = nullptr);
    // Forget the filter state (after a gap, start from zero rather than from an old command).
    void reset()
    {
        filtered_ = Command{};
        ramped_forward_ = 0.0;
    }
    const Command& last() const { return filtered_; }

    // Exposed for the unit tests.
    static double apply_deadband(double e, double band);
    static double clamp(double v, double lo, double hi);

private:
    ControllerParams p_;
    Command filtered_{};
    double ramped_forward_ = 0.0;
};
