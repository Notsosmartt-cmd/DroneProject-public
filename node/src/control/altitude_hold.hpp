// Holds height while the node flies velocity setpoints (phase 4 found the height creeping down a few centimetres
// per session with a zero vertical speed setpoint). Output follows MAVSDK's body frame: down speed, positive = descend.
#pragma once

#include <algorithm>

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
    // Left out, but always the same: when the autopilot's own height swings by more than max_step_m, every picture after it
    // would be left out for good (package1, 2026-12-16: the rest of the flight at 1.0 m instead of 2). Pictures that agree
    // with each other within again_spread_m for again_s, again_samples of them, are the height after all. Only when they say
    // the drone is LOWER than believed, so that it goes up: a wearer who crouches or is half hidden looks like a drone that
    // is too high, and going down on them is the one thing this must not do.
    // HIGHER than believed is taken only when the wearer's width says the same (sure, below): walk9, 2026-12-16, the barometer sank by over
    // a metre while the drone looked round for them, every picture was left out, no distance could be used, and it hung there for 80 s.
    double again_s = 1.0;
    double again_up_s = 2.0;
    int again_samples = 8;
    double again_spread_m = 0.3;
};

class VisualHeight {
public:
    explicit VisualHeight(const VisualHeightParams& p = VisualHeightParams{}) : p_(p) {}
    // Camera height over the feet from the rows of the head and the feet of a whole, upright person; negative when
    // the rows cannot give one (the person spans too little of the picture, or the feet are at the horizon).
    static double camera_height_m(double head_v_px, double feet_v_px, double person_h_m, double pitch_deg,
                                  const CameraModel& cam);
    // One good frame: the autopilot's camera height when it was taken, and the picture's.
    // sure: the width of the person in the picture fits this height too, so they are neither crouching nor half hidden.
    // upright: they are known to stand upright (control/upright.hpp); if not, a picture that says "higher" is left out, however little.
    void update(double t, double autopilot_cam_height_m, double picture_cam_height_m, bool sure = false, bool upright = true);
    // Back to a difference of before they crouched: only ever up, so the drone believes itself lower again.
    void not_below(double bias) { bias_ = settled() ? std::max(bias_, std::min(bias, p_.max_bias_m)) : bias_; }
    // The autopilot's height minus the picture's; 0 until settled.
    double bias_m() const { return n_ >= p_.settle_samples ? bias_ : 0.0; }
    bool settled() const { return n_ >= p_.settle_samples; }
    int samples() const { return n_; }
    void set_tau(double s) { p_.tau_s = s; }
    // How often the height in use has jumped: when the first difference comes into use, and each time it is taken anew.
    // Distances worked out from the height jump with it: no speed may be taken across such a jump (hand5, 2026-12-16).
    int jumps() const { return jumps_; }
    void reset()
    {
        n_ = 0;
        bias_ = 0.0;
        last_t_ = -1.0;
        low_n_ = 0;
    }

private:
    VisualHeightParams p_;
    int jumps_ = 0;
    int low_n_ = 0;  // pictures in a row left out that say "lower" (or "higher", and are sure), their mean, and when the first came
    double low_mean_ = 0.0;
    double low_t0_ = 0.0;
    double low_t_ = 0.0;
    int n_ = 0;
    double bias_ = 0.0;
    double last_t_ = -1.0;
};
