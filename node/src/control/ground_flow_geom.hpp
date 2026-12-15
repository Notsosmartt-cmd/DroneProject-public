#pragma once
// Ground-flow velocity, the geometry (problem F9; wiki plan page ground-flow-velocity-proposal; findings 119-124).
// No OpenCV: pixels in, velocity out, so the unit tests run on their own. The tracking is vision/ground_flow.cpp.
//
// Frames: world NED (PX4's local frame), body FRD, camera optical (x right, y down, z forward), the camera pitched
// down by cam_pitch_deg from the body's forward axis. A ground point seen at pixel u in the first frame is placed on
// the flat ground height_m below the camera; the camera's move to the second frame is solved from where the points were
// tracked to, with the second frame's attitude known (the gyro's place). Points that do not fit are thrown out.

#include <array>
#include <vector>

struct GfCamera {
    double f_px = 979.9;      // focal length, px (the flight profile's 66.3 degrees across 1280 px)
    double cx = 640.0, cy = 480.0;
    double pitch_deg = 25.0;  // down from the body's forward axis
};

struct GfAttitude {
    double yaw_deg = 0.0;     // clockwise from north
    double pitch_deg = 0.0;   // nose up
    double roll_deg = 0.0;    // right wing down
};

using Mat3 = std::array<std::array<double, 3>, 3>;
using Vec3 = std::array<double, 3>;

// Camera-to-world rotation (columns: the camera's x, y, z axes in NED).
Mat3 gf_camera_to_world(const GfAttitude& a, const GfCamera& cam);

struct GfSolve {
    bool ok = false;
    Vec3 move_ned{};          // the camera's move from the first frame to the second, m (NED)
    int points_used = 0;
    double rms_px = 0.0;      // the fit's reprojection error over the points kept
};

// uv0, uv1: the same ground points' pixels in the two frames. height_m: the camera's height above the ground at the first
// frame. Needs at least min_points that back-project onto the ground.
GfSolve gf_solve_move(const std::vector<std::array<double, 2>>& uv0, const std::vector<std::array<double, 2>>& uv1,
                      const GfAttitude& a0, const GfAttitude& a1, double height_m, const GfCamera& cam,
                      int min_points = 20);

// The camera's velocity (NED, m/s) as the body's forward-right-down velocity for that attitude (for PX4's ODOMETRY).
Vec3 gf_ned_to_body(const Vec3& v_ned, const GfAttitude& a);
