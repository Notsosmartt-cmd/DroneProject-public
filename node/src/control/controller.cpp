#include "control/controller.hpp"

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

Command Controller::update(double error_x, double error_h, double dt_s)
{
    Command raw;
    raw.yaw_rate_deg_s = clamp(p_.yaw_gain_deg_s * apply_deadband(error_x, p_.deadband_x),
                               -p_.max_yaw_rate_deg_s, p_.max_yaw_rate_deg_s);
    if (p_.forward_enabled) {
        raw.forward_m_s = clamp(p_.forward_gain_m_s * apply_deadband(error_h, p_.deadband_h),
                                -p_.max_backward_m_s, p_.max_forward_m_s);
    }

    if (p_.filter_tau_s <= 0.0 || dt_s <= 0.0) {
        filtered_ = raw;
    } else {
        const double a = dt_s / (p_.filter_tau_s + dt_s);
        filtered_.yaw_rate_deg_s += a * (raw.yaw_rate_deg_s - filtered_.yaw_rate_deg_s);
        filtered_.forward_m_s += a * (raw.forward_m_s - filtered_.forward_m_s);
    }
    return filtered_;
}
