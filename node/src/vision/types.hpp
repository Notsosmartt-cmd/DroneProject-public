// Plain types shared by the vision pipeline (SIM_PLAN phase 6). No OpenCV or NCNN here, so the tracker, the
// identity rules and the lock logic build into node_core and are unit-tested on their own.
#pragma once

#include <string>
#include <vector>

struct Box {
    double x1 = 0, y1 = 0, x2 = 0, y2 = 0;  // pixels, top-left and bottom-right
    double w() const { return x2 - x1; }
    double h() const { return y2 - y1; }
    double cx() const { return 0.5 * (x1 + x2); }
    double cy() const { return 0.5 * (y1 + y2); }
    double area() const { return w() > 0 && h() > 0 ? w() * h() : 0.0; }
    static Box from_centre(double cx, double cy, double w, double h)
    {
        return Box{cx - 0.5 * w, cy - 0.5 * h, cx + 0.5 * w, cy + 0.5 * h};
    }
};

double iou(const Box& a, const Box& b);

struct Detection {
    Box box;
    double score = 0.0;  // person confidence, 0-1
};

// One figure's true box from the simulation (tools/truth_bridge.py, all-figures stream).
struct TruthFigure {
    double t = 0.0;           // simulation time, s
    std::string name;
    bool visible = false;     // torso in the image and not behind a box in the world
    Box box;
    double facing_deg = 0.0;  // 0 = facing the camera, 180 = back to it
    double dist_m = 0.0;
    bool is_target = false;
    double covered = 0.0;     // share of the box behind a nearer figure
};

// The identity check's answer for one person in one frame: target / not target / can't tell (sums to 1).
// valid = false means no answer this frame (the evidence score is left alone).
struct IdScores {
    double p_target = 0.0, p_not = 0.0, p_cant = 1.0;
    bool valid = false;
};
