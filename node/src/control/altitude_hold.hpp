// Holds height while the node flies velocity setpoints (phase 4 found the height creeping down a few centimetres
// per session with a zero vertical speed setpoint). Output follows MAVSDK's body frame: down speed, positive = descend.
#pragma once

#include "control/target_geometry.hpp"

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

// Height from the picture (problem F4). The barometer and GPS height can wander by about the margin a close follow
// keeps over the person's head. With the person's height known, the rows of the head and the feet give the camera's
// height over the feet, whatever the autopilot believes. This keeps a slow estimate of the difference between the
// autopilot's height and the picture's; the height hold and the feet-row range then use the autopilot's height less
// that difference. Between good frames (the person cut off or out of view) the last difference stands.
struct VisualHeightParams {
    double person_height_m = 1.8;  // as the detector boxes the person
    double tau_s = 3.0;            // how fast the difference follows the picture
    double max_step_m = 0.6;       // once settled, a picture height this far from the estimate is left out
    int settle_samples = 15;       // frames averaged before the difference is used
    double max_bias_m = 2.0;
};

class VisualHeight {
public:
    explicit VisualHeight(const VisualHeightParams& p = VisualHeightParams{}) : p_(p) {}
    // Camera height over the feet from the rows of the head and the feet of a whole, upright person; negative when
    // the rows cannot give one (the person spans too little of the picture, or the feet are at the horizon).
    static double camera_height_m(double head_v_px, double feet_v_px, double person_h_m, double pitch_deg,
                                  const CameraModel& cam);
    // One good frame: the autopilot's camera height when it was taken, and the picture's.
    void update(double t, double autopilot_cam_height_m, double picture_cam_height_m);
    // The autopilot's height minus the picture's; 0 until settled.
    double bias_m() const { return n_ >= p_.settle_samples ? bias_ : 0.0; }
    int samples() const { return n_; }
    void reset()
    {
        n_ = 0;
        bias_ = 0.0;
        last_t_ = -1.0;
    }

private:
    VisualHeightParams p_;
    int n_ = 0;
    double bias_ = 0.0;
    double last_t_ = -1.0;
};
