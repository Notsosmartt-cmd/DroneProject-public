// Route mode (SIM_PLAN phase 10A step 5; phase 11 step 1 brought forward): fly a planned line of points at a fixed
// height, facing along the route, as position setpoints.
//
// A setpoint (the "carrot") moves along the route at the route speed, capped at the same forward cap as tracking
// (max_forward_m_s). It waits while the drone is more than lead_max_m behind it, so PX4 is never handed a point far
// away (PX4 would fly to it at its own, faster speed). At a corner it stops until the commanded heading, turned at no
// more than max_yaw_rate_deg_s, is within turn_slow_deg of the next leg, so the drone turns on the spot at each
// corner instead of cutting it. The route is done when the carrot is at the end and the drone within arrive_m of it.
//
// Points are read in the Gazebo world frame of the route file (x east, y north, metres from the launch point) and
// kept as PX4 local NED (north = y, east = x). In the simulation PX4's local origin is the take-off point.
#pragma once

#include <cstddef>
#include <string>
#include <vector>

struct RoutePoint {
    double north_m = 0.0;
    double east_m = 0.0;
};

struct RouteParams {
    double speed_m_s = 1.0;
    double max_speed_m_s = 1.5;       // tracking's max_forward_m_s
    double max_yaw_rate_deg_s = 30.0; // tracking's max_yaw_rate_deg_s
    double lead_max_m = 1.5;          // the carrot waits while it is this far or more ahead of the drone
    double arrive_m = 0.5;
    double turn_slow_deg = 15.0;      // the carrot waits while the heading is further than this from the leg's
    double resume_window_m = 10.0;    // on engaging, look this far ahead of the progress made for the nearest point
};

struct RouteSetpoint {
    double north_m = 0.0, east_m = 0.0;
    double yaw_deg = 0.0;             // heading to command: 0 = north, 90 = east
    double vn_m_s = 0.0, ve_m_s = 0.0;  // velocity feed-forward
    double speed_m_s = 0.0;           // carrot speed this step
    double progress_m = 0.0;          // carrot's distance along the route
    double cross_track_m = 0.0;       // drone's distance from the route
    bool done = false;
};

class Route {
public:
    // route.json from tools/plan_route.py or tools/kml_site.py: "points": [[x, y], ...], "height_m": h, optional
    // "closed": true (one lap, back to the first point). Returns "" or what is wrong.
    static std::string load(const std::string& path, Route& out);
    static std::string parse(const std::string& json_text, Route& out);

    void set_points(const std::vector<RoutePoint>& pts, bool closed);
    void set_params(const RouteParams& p) { p_ = p; }
    const RouteParams& params() const { return p_; }

    std::size_t size() const { return pts_.size(); }
    const std::vector<RoutePoint>& points() const { return pts_; }
    double length() const { return cum_.empty() ? 0.0 : cum_.back(); }
    double height_m() const { return height_m_; }
    void set_height_m(double h) { height_m_ = h; }

    RoutePoint at(double s) const;           // point at distance s along the route (clamped)
    double leg_heading_deg(double s) const;  // heading of the leg that starts at or before s (the next leg at a corner)
    // Distance along the route of the point nearest (north, east), searching s in [s_from, s_to]; dist gets the gap.
    double project(double north_m, double east_m, double s_from, double s_to, double& dist) const;

    // Start or resume: the carrot goes to the nearest point of the route at most resume_window_m ahead of the
    // progress made so far (never back), and the commanded heading starts from the drone's own.
    void engage(double north_m, double east_m, double yaw_deg);
    RouteSetpoint update(double dt, double north_m, double east_m);
    double progress() const { return s_; }
    bool engaged() const { return engaged_; }

private:
    std::vector<RoutePoint> pts_;
    std::vector<double> cum_;
    double height_m_ = 0.0;
    RouteParams p_;
    double s_ = 0.0;
    double yaw_cmd_ = 0.0;
    bool engaged_ = false;
};
