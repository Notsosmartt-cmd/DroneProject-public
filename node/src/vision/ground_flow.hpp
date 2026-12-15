#pragma once
// Ground-flow velocity, the tracking (problem F9; findings 119-124). Corners on the ground part of each frame, outside
// the people's boxes, are tracked frame to frame (pyramidal Lucas-Kanade, kept only if tracking them back lands within
// back_check_px); for each new frame the camera's move since the frame span_s earlier is solved
// (control/ground_flow_geom) and divided by the time between them. The span is a trade (findings 119, 124): a long one
// dilutes attitude and timing errors, a short one keeps the velocity fresh, which PX4 needs.

#include <deque>
#include <vector>

#include <opencv2/core.hpp>

#include "control/ground_flow_geom.hpp"
#include "vision/types.hpp"

struct GroundFlowParams {
    double span_s = 0.1;
    int max_points = 300;
    double min_distance_px = 12.0;
    double back_check_px = 0.5;
    double horizon_margin_px = 60.0;  // rows kept clear below the level horizon
    double box_margin_px = 20.0;      // around each person's box
    int min_points = 30;
};

struct GroundFlowOut {
    bool ok = false;
    double t = 0.0;                   // node clock of the newest frame
    double vn = 0.0, ve = 0.0, vd = 0.0;  // camera velocity, NED, m/s
    double span_s = 0.0;
    int points = 0;
    double rms_px = 0.0;
    double height_m = 0.0;            // the height used for the newest frame
};

class GroundFlow {
public:
    GroundFlow(GroundFlowParams p, GfCamera cam) : p_(p), cam_(cam) {}
    // gray: this frame (8-bit); t: node clock of capture; att: attitude then; height_m: camera above the ground then;
    // people: boxes to keep corners off.
    GroundFlowOut update(const cv::Mat& gray, double t, const GfAttitude& att, double height_m, const std::vector<Box>& people);

private:
    struct Frame {
        long no;
        double t;
        GfAttitude att;
        double height;
    };
    struct Point {
        std::deque<std::pair<long, cv::Point2f>> seen;  // (frame number, pixel), newest last
    };
    GroundFlowParams p_;
    GfCamera cam_;
    cv::Mat prev_;
    long frame_no_ = 0;
    std::deque<Frame> frames_;
    std::vector<Point> pts_;
};
