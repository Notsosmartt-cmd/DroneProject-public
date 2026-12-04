// Holds height while the node flies velocity setpoints (phase 4 found the height creeping down a few centimetres
// per session with a zero vertical speed setpoint). Output follows MAVSDK's body frame: down speed, positive = descend.
#pragma once

struct AltitudeParams {
    double target_m = 2.5;
    double gain = 0.8;        // m/s of vertical speed per metre of height error
    double max_speed = 0.5;   // m/s, both directions
    double deadband_m = 0.05;
};

class AltitudeHold {
public:
    explicit AltitudeHold(const AltitudeParams& p) : p_(p) {}
    // relative_alt_m: height above home, positive up. Returns the down speed to command.
    double down_speed(double relative_alt_m) const;
    // Standby: hold the height the pilot left the aircraft at when tracking engages.
    void set_target(double target_m) { p_.target_m = target_m; }
    double target() const { return p_.target_m; }

private:
    AltitudeParams p_;
};
