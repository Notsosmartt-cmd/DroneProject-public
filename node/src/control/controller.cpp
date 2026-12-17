#include "control/controller.hpp"

#include <algorithm>
#include <cmath>

double Controller::apply_deadband(double e, double band)
{
    // Continuous deadband: zero inside the band, and the output starts from zero at its edge (no jump).
    if (std::fabs(e) <= band) {
        return 0.0;
    }
    return e > 0 ? e - band : e + band;
}

double Controller::clamp(double v, double lo, double hi)
{
    return v < lo ? lo : (v > hi ? hi : v);
}

Command Controller::update(double error_x, double error_h, double dt_s, const double* forward_m_s)
{
    Command raw;
    raw.yaw_rate_deg_s = clamp(p_.yaw_gain_deg_s * apply_deadband(error_x, p_.deadband_x),
                               -p_.max_yaw_rate_deg_s, p_.max_yaw_rate_deg_s);
    if (p_.forward_enabled) {
        const double f = forward_m_s ? *forward_m_s : p_.forward_gain_m_s * apply_deadband(error_h, p_.deadband_h);
        raw.forward_m_s = clamp(f, -p_.max_backward_m_s, p_.max_forward_m_s);
        if (p_.max_forward_accel_m_s2 > 0.0 && dt_s > 0.0) {
            const double step = p_.max_forward_accel_m_s2 * dt_s;
            const double down = p_.max_brake_accel_m_s2 > 0.0 ? p_.max_brake_accel_m_s2 * dt_s : step;
            // harder only away from the person: slowing a forward speed or gathering a backward one
            if (p_.max_unback_accel_m_s2 > 0.0 && ramped_forward_ < 0.0 && raw.forward_m_s > ramped_forward_) {
                // a retreat ends as fast as a forward speed does: held to the gentle limit it ran on for 2 m (walk12, 2026-12-16)
                ramped_forward_ = raw.forward_m_s < 0.0 ? std::min(raw.forward_m_s, ramped_forward_ + p_.max_unback_accel_m_s2 * dt_s)
                                                       : std::min(0.0, ramped_forward_ + p_.max_unback_accel_m_s2 * dt_s);
            } else {
                ramped_forward_ += clamp(raw.forward_m_s - ramped_forward_, -down, step);
            }
            raw.forward_m_s = ramped_forward_;
        }
    }

    if (p_.filter_tau_s <= 0.0 || dt_s <= 0.0) {
        filtered_ = raw;
    } else {
        const double a = dt_s / (p_.filter_tau_s + dt_s);
        filtered_.yaw_rate_deg_s += a * (raw.yaw_rate_deg_s - filtered_.yaw_rate_deg_s);
        const bool braking = raw.forward_m_s < filtered_.forward_m_s && p_.brake_filter_tau_s >= 0.0;
        filtered_.forward_m_s += (braking ? dt_s / (p_.brake_filter_tau_s + dt_s) : a) * (raw.forward_m_s - filtered_.forward_m_s);
    }
    return filtered_;
}
