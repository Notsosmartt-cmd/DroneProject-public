#include "control/target_geometry.hpp"

#include <algorithm>
#include <cmath>

namespace {
constexpr double kPi = 3.14159265358979323846;
double rad(double d) { return d * kPi / 180.0; }
double deg(double r) { return r * 180.0 / kPi; }
} // namespace

double tilt_forward(const CameraModel& cam, double v_px, double pitch_deg)
{
    if (v_px < 0.0) {
        return 1.0;
    }
    const double down = rad(-(cam.mount_pitch_deg + pitch_deg));   // the lens's tilt below the horizon
    const double y = (v_px - cam.cy) / cam.fy;
    return std::max(0.05, std::cos(down) - y * std::sin(down));
}

double bearing_deg(double error_x, const CameraModel& cam, double v_px, double pitch_deg)
{
    const double half_w = cam.width / 2.0;
    return deg(std::atan2(error_x * half_w / cam.fx, tilt_forward(cam, v_px, pitch_deg)));
}

double turn_corrected_error_x(double error_x, double turned_deg, const CameraModel& cam, double v_px, double pitch_deg)
{
    const double a = std::clamp(bearing_deg(error_x, cam, v_px, pitch_deg) - turned_deg, -89.0, 89.0);
    return std::tan(rad(a)) * tilt_forward(cam, v_px, pitch_deg) * cam.fx / (cam.width / 2.0);
}

double ground_range_m(double feet_v_px, double cam_height_m, double pitch_deg, const CameraModel& cam,
                      double min_depression_deg)
{
    if (cam_height_m <= 0.0) {
        return -1.0;
    }
    // Angle of the feet below the camera axis, then below the horizon (a nose-up drone lifts the axis).
    const double below_axis = deg(std::atan((feet_v_px - cam.cy) / cam.fy));
    const double depression = below_axis - pitch_deg - cam.mount_pitch_deg;
    if (depression < min_depression_deg) {
        return -1.0;
    }
    return cam_height_m / std::tan(rad(depression));
}

double height_range_m(double box_h_px, double person_h_m, const CameraModel& cam)
{
    return box_h_px > 1.0 ? cam.fy * person_h_m / box_h_px : -1.0;
}

double height_range_m(double head_v_px, double feet_v_px, double person_h_m, double pitch_deg, const CameraModel& cam)
{
    if (feet_v_px - head_v_px <= 1.0) {
        return -1.0;
    }
    // Head and feet as angles below the horizon; an upright person of height H at distance d spans
    // H = d (tan(feet) - tan(head)). With a level lens this is fy H / box height; with a tilted one the box height
    // alone reads long, more so the steeper the view (2 m behind at 2 m up, 25 degrees of tilt: 2.6 m for 2.0 m).
    const double tilt = pitch_deg + cam.mount_pitch_deg;
    const double feet = deg(std::atan((feet_v_px - cam.cy) / cam.fy)) - tilt;
    const double head = deg(std::atan((head_v_px - cam.cy) / cam.fy)) - tilt;
    if (feet >= 89.0 || head <= -89.0) {
        return -1.0;
    }
    const double span = std::tan(rad(feet)) - std::tan(rad(head));
    return span > 1e-6 ? person_h_m / span : -1.0;
}

namespace {
// Depth along the lens axis of a point range_m ahead on the ground and drop_m below the lens, for a lens whose axis
// points down_deg below the horizon.
double axis_depth(double range_m, double drop_m, double down_deg)
{
    return range_m * std::cos(rad(down_deg)) + drop_m * std::sin(rad(down_deg));
}
} // namespace

double width_range_m(double box_w_px, double person_w_m, double cam_height_m, double pitch_deg, const CameraModel& cam,
                     double body_mid_m)
{
    if (box_w_px <= 1.0 || person_w_m <= 0.0) {
        return -1.0;
    }
    const double down = -(pitch_deg + cam.mount_pitch_deg);
    const double c = std::cos(rad(down));
    if (c < 0.2) {
        return -1.0;
    }
    const double depth = cam.fx * person_w_m / box_w_px;
    const double range = (depth - (cam_height_m - body_mid_m) * std::sin(rad(down))) / c;
    return range > 0.0 ? range : -1.0;
}

double width_from_range_m(double box_w_px, double range_m, double cam_height_m, double pitch_deg, const CameraModel& cam,
                          double body_mid_m)
{
    const double down = -(pitch_deg + cam.mount_pitch_deg);
    return box_w_px * axis_depth(range_m, cam_height_m - body_mid_m, down) / cam.fx;
}

RangeEstimate estimate_range(double x1, double y1, double x2, double y2, double cam_height_m, double pitch_deg,
                             const CameraModel& cam, const RangeParams& p)
{
    RangeEstimate r;
    const bool feet_cut = y2 >= cam.height - p.edge_px;
    const bool head_cut = y1 <= p.edge_px;
    const bool side_cut = x1 <= p.edge_px || x2 >= cam.width - p.edge_px;
    if (!feet_cut) {
        r.ground_m = ground_range_m(y2, cam_height_m, pitch_deg, cam);
    }
    if (!feet_cut && !head_cut) {
        r.height_m = height_range_m(y1, y2, p.person_height_m, pitch_deg, cam);
    }
    if (feet_cut) {
        // Feet below the picture: the person is nearer than the ground seen at the bottom row. The cut box's height
        // reads long (part of the person is missing), so take whichever is nearer: this side only ever backs off.
        const double bottom = ground_range_m(cam.height, cam_height_m, pitch_deg, cam);
        r.height_m = head_cut ? -1.0 : height_range_m(y1, y2, p.person_height_m, pitch_deg, cam);
        if (bottom > 0 && r.height_m > 0) {
            r.range_m = std::min(bottom, r.height_m);
        } else {
            r.range_m = bottom > 0 ? bottom : r.height_m;
        }
        r.source = r.range_m > 0 ? "height" : "none";
        // Both of those stop falling once the frame cuts the feet (a lens tilted 25 degrees at 2.2 m sees no ground
        // nearer than 1.8 m), so a person 0.4 m away still read 1.7 m (audit finding 81). With the head in view and the
        // lens well above it, the head's row gives the distance: the head is a point (camera height - person height)
        // below the lens.
        const double above_head = cam_height_m - p.person_height_m;
        if (!head_cut && above_head >= p.head_above_min_m) {
            const double head = ground_range_m(y1, above_head, pitch_deg, cam);
            if (head > 0 && (r.range_m < 0 || head < r.range_m)) {
                r.range_m = head;
                r.source = "head";
            }
        }
        // No usable head row either (cut off, or the lens is about level with the head): the width still shows. With
        // cut_nearest the width is asked every time the feet are cut: the head's row over-read a near person by 0.8 m
        // and the cut box's height by up to 2 m with the lens level (finding 143, problem F13). A box cut at the side
        // too is narrower than the person, so it can only read long: still worth the nearer of.
        const bool head_used = !head_cut && above_head >= p.head_above_min_m;
        if ((p.cut_nearest || (!head_used && !side_cut)) && p.person_width_m > 0.0) {
            double wide = width_range_m(x2 - x1, p.person_width_m, cam_height_m, pitch_deg, cam, p.body_mid_frac * p.person_height_m);
            if (p.cut_nearest && p.cut_width_frac < 1.0 && wide > 0 && bottom > 0) {
                // how high on the person the picture's bottom edge is, at that range
                const double edge = cam_height_m * (1.0 - wide / bottom) / p.person_height_m;
                const double hidden = std::clamp((edge - 0.2) / 0.25, 0.0, 1.0);
                wide = width_range_m(x2 - x1, p.person_width_m * (1.0 - (1.0 - p.cut_width_frac) * hidden), cam_height_m, pitch_deg, cam,
                                     p.body_mid_frac * p.person_height_m);
            }
            if (wide > 0 && (r.range_m < 0 || wide < r.range_m)) {
                r.range_m = wide;
                r.source = "width";
            }
        }
        return r;
    }
    if (r.ground_m > 0 && r.height_m > 0) {
        const double d = std::fabs(r.ground_m - r.height_m) / r.ground_m;
        if (d <= p.max_disagree && !side_cut) {
            r.range_m = r.ground_m + p.feet_offset_m;
            if (p.far_height_to_m > p.far_height_from_m && p.far_height_from_m > 0.0) {
                const double w = std::clamp((r.ground_m - p.far_height_from_m) / (p.far_height_to_m - p.far_height_from_m), 0.0, 1.0);
                r.range_m = (1.0 - w) * r.range_m + w * r.height_m;
            }
            r.source = "ground";
        } else {
            r.source = "disagree";
        }
        return r;
    }
    if (r.ground_m > 0 && head_cut) {
        r.range_m = r.ground_m + p.feet_offset_m;
        r.source = "ground_only";
        return r;
    }
    r.source = "none";
    return r;
}

double CutRangeLimit::limit(double t, double range_m, bool feet_cut, double bearing_deg, double north_m, double east_m)
{
    if (!(range_m > 0.0)) {
        return range_m;
    }
    double r = range_m;
    if (feet_cut && rate_ > 0.0 && have_ && t >= t_ && t - t_ <= max_age_s_) {
        r = std::min(r, std::hypot(north_ - north_m, east_ - east_m) + rate_ * (t - t_));
    }
    have_ = true;
    t_ = t;
    north_ = north_m + r * std::cos(rad(bearing_deg));
    east_ = east_m + r * std::sin(rad(bearing_deg));
    return r;
}
