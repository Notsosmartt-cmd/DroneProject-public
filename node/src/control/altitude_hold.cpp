#include "control/altitude_hold.hpp"

#include <algorithm>
#include <cmath>

#include "control/controller.hpp"

double AltitudeHold::down_speed(double relative_alt_m) const
{
    const double too_high = Controller::apply_deadband(relative_alt_m - p_.target_m, p_.deadband_m);
    return Controller::clamp(p_.gain * too_high, -p_.max_speed, p_.max_speed);
}

double VisualHeight::camera_height_m(double head_v_px, double feet_v_px, double person_h_m, double pitch_deg,
                                     const CameraModel& cam)
{
    const double k = 3.14159265358979323846 / 180.0;
    const double tilt = pitch_deg + cam.mount_pitch_deg;  // nose up positive
    const double feet = std::atan((feet_v_px - cam.cy) / cam.fy) / k - tilt;  // degrees below the horizon
    const double head = std::atan((head_v_px - cam.cy) / cam.fy) / k - tilt;
    if (feet - head < 6.0 || feet <= 3.0 || feet >= 85.0 || head <= -85.0) {
        return -1.0;
    }
    const double tf = std::tan(feet * k), th = std::tan(head * k);
    return tf - th > 0.05 ? person_h_m * tf / (tf - th) : -1.0;
}

void VisualHeight::update(double t, double autopilot_cam_height_m, double picture_cam_height_m, bool sure, bool upright)
{
    if (picture_cam_height_m <= 0.0) {
        return;
    }
    const double d = autopilot_cam_height_m - picture_cam_height_m;
    if (n_ < p_.settle_samples) {
        bias_ = (bias_ * n_ + d) / (n_ + 1);  // the mean of the first frames
        if (++n_ == p_.settle_samples) {
            ++jumps_;
        }
        last_t_ = t;
        return;
    }
    if (!upright && d < bias_) {  // a wearer who may be crouching or half hidden looks like a drone that is too high (low1, 2026-12-18)
        low_n_ = 0;
        last_t_ = t;
        return;
    }
    if (std::fabs(d - bias_) > p_.max_step_m) {
        // a box that slid or lost a part: not the height; unless they all keep saying the same, and it is "lower"
        const bool higher = d < bias_;
        if (higher && !sure) {
            if (low_n_ > 0 && low_mean_ > bias_) {
                low_n_ = 0;  // it was saying "lower"; a sure "higher" waits: side-on, every few steps, they are too narrow to be sure
            }
            return;
        }
        if (low_n_ > 0 && (std::fabs(d - low_mean_) > p_.again_spread_m || t - low_t_ > 1.0)) {
            low_n_ = 0;
        }
        if (low_n_ == 0) {
            low_t0_ = t;
            low_mean_ = 0.0;
        }
        low_mean_ = (low_mean_ * low_n_ + d) / (low_n_ + 1);
        ++low_n_;
        low_t_ = t;
        if (low_n_ >= p_.again_samples && t - low_t0_ >= (higher ? p_.again_up_s : p_.again_s)) {
            bias_ = std::clamp(low_mean_, -p_.max_bias_m, p_.max_bias_m);
            last_t_ = t;
            low_n_ = 0;
            ++jumps_;
        }
        return;
    }
    low_n_ = 0;
    const double dt = last_t_ >= 0.0 ? std::clamp(t - last_t_, 0.0, 0.5) : 0.0;
    last_t_ = t;
    bias_ += dt / (p_.tau_s + dt) * (d - bias_);
    bias_ = std::clamp(bias_, -p_.max_bias_m, p_.max_bias_m);
    ++n_;
}
