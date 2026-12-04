#include "control/altitude_hold.hpp"

#include "control/controller.hpp"

double AltitudeHold::down_speed(double relative_alt_m) const
{
    const double too_high = Controller::apply_deadband(relative_alt_m - p_.target_m, p_.deadband_m);
    return Controller::clamp(p_.gain * too_high, -p_.max_speed, p_.max_speed);
}
