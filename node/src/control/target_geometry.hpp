// Where the target is, from its box and the drone's pose: the turn correction for the yaw loop and the two range
// estimates for slow follow (STAGED_PLAN Stage 5: "forward speed from box-height error, cross-checked by the
// ground-plane range").
#pragma once

#include <string>

// Pinhole camera fixed to the body, looking along the nose. The defaults are PX4's own mono_cam (1280 x 960,
// fx = fy = 539.94 px, about 100 degrees across, level, 0.242 m above the body centre). The config files carry the
// shared flight profile's camera instead (sim/flight_profile.json: the AI Camera's lens, tilted down).
struct CameraModel {
    double width = 1280.0, height = 960.0;
    double fx = 539.94, fy = 539.94;
    double cx = 640.0, cy = 480.0;
    double mount_pitch_deg = 0.0;  // camera tilt on the frame, nose up positive (a down-tilted camera is negative)
    double above_body_m = 0.242;   // camera height above the point whose altitude PX4 reports
};

// error_x (box centre offset in half-widths, + = right) as it would be now, after the drone has turned turned_deg
// (clockwise +) since the frame was taken. For a still target this is exact; for a moving one it removes the drone's
// own turn, which is what makes a delayed yaw loop overshoot.
double turn_corrected_error_x(double error_x, double turned_deg, const CameraModel& cam);

// Bearing of an image column from the nose, degrees, clockwise +.
double bearing_deg(double error_x, const CameraModel& cam);

// Horizontal distance along the view to the feet, from the box's bottom row, the camera's height above the ground
// and the drone's pitch. Negative when unusable (feet at or above the horizon, or less than min_depression_deg below).
double ground_range_m(double feet_v_px, double cam_height_m, double pitch_deg, const CameraModel& cam,
                      double min_depression_deg = 3.0);

// Distance from the box height, for a person of the given height standing upright, seen by a level lens.
double height_range_m(double box_h_px, double person_h_m, const CameraModel& cam);
// Distance from the box width, for a person of the given width whose middle is body_mid_m above the ground: the
// width gives the depth along the lens axis, and the tilt and the camera's height turn that into distance over the
// ground. Negative when unusable.
double width_range_m(double box_w_px, double person_w_m, double cam_height_m, double pitch_deg, const CameraModel& cam,
                     double body_mid_m);
// The width a person at ground distance range_m would have from their box width (the inverse of width_range_m).
double width_from_range_m(double box_w_px, double range_m, double cam_height_m, double pitch_deg, const CameraModel& cam,
                          double body_mid_m);
// The same for any tilt (the mount's and the drone's pitch): from the rows of the head and the feet. Equal to the
// level form when the lens is level; estimate_range uses this one.
double height_range_m(double head_v_px, double feet_v_px, double person_h_m, double pitch_deg, const CameraModel& cam);

struct RangeEstimate {
    double range_m = -1.0;  // -1: no usable range this frame
    double ground_m = -1.0; // the two estimates, for the log
    double height_m = -1.0;
    std::string source;     // "ground" (both agree), "height" (feet below the picture: the nearer of the box height
                            // and the bottom row's ground range), "head" (feet below the picture and the head's
                            // row reads nearer than both), "ground_only"
                            // (head cut off), "disagree" (no range: something covers part of the person), "none"
};

struct RangeParams {
    double person_height_m = 1.8;   // standing height of the target, top of head to feet, as the detector boxes them
    double max_disagree = 0.35;     // largest |ground - height| / ground still taken as agreeing
    double edge_px = 3.0;           // a box edge this close to the image edge counts as cut off
    double head_above_min_m = 0.3;  // feet cut off: the head's row gives the range only with the lens this far above the head
    // The box's bottom row is the nearest foot, which a walking person has up to half a stride nearer than their
    // body (measured in round R004: the box bottom 35 px below the body's own ground point at 2.5-3 m). Added to the
    // feet-row range so the range is to the body. 0 = the feet-row range as it is.
    double feet_offset_m = 0.0;
    // The person's width as the detector boxes it, learned while the feet-row range is good (main.cpp); 0 = not known.
    // With the feet cut off and the head cut off or too near the lens's height, the box width gives the range.
    double person_width_m = 0.0;
    double body_mid_frac = 0.55;    // height of the body's middle as a share of person_height_m (for the width range)
};

// Range from a box (x1, y1, x2, y2 in pixels). Prefers the ground-plane range, which needs no person height; the
// height range checks it, since a box cut short by something in front of the feet throws the ground range long.
RangeEstimate estimate_range(double x1, double y1, double x2, double y2, double cam_height_m, double pitch_deg,
                             const CameraModel& cam, const RangeParams& p);
