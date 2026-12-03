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
    bool forward_enabled = false;     // yaw-track only until the slow-follow stage
};

struct Command {
    double yaw_rate_deg_s = 0.0;
    double forward_m_s = 0.0;
};

class Controller {
public:
    explicit Controller(const ControllerParams& p) : p_(p) {}

    // One control step. dt_s is the time since the previous step.
    Command update(double error_x, double error_h, double dt_s);
    // Forget the filter state (after a gap, start from zero rather than from an old command).
    void reset() { filtered_ = Command{}; }
    const Command& last() const { return filtered_; }

    // Exposed for the unit tests.
    static double apply_deadband(double e, double band);
    static double clamp(double v, double lo, double hi);

private:
    ControllerParams p_;
    Command filtered_{};
};
