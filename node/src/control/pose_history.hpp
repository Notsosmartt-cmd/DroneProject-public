// Safe to share between the control loop (which adds) and the vision thread (which reads).
//
// The drone's recent poses from PX4's telemetry, so a sighting can be paired with where the drone was and which way
// it faced when its frame was taken. A camera frame reaches the controller 120-340 ms after capture (phase 8); the
// drone keeps turning and moving meanwhile, and a controller that ignores this overshoots.
#pragma once

#include <cmath>
#include <deque>
#include <mutex>

struct Pose {
    double t = 0.0;          // node clock, s
    double north_m = 0.0;    // PX4 local position (NED), m
    double east_m = 0.0;
    double down_m = 0.0;
    double yaw_deg = 0.0;    // heading, clockwise from north seen from above; unwrapped (may pass +-180)
    double pitch_deg = 0.0;  // nose up positive
    double roll_deg = 0.0;   // right wing down positive (ground-flow velocity)
};

// A camera turned axis_deg off the nose (clockwise +, problem F14): the pose as its own axis has it, the heading it looks along and the
// pitch and roll about that heading. With 0 the pose as it is. Everything measured from the picture then needs no other change, as long
// as "forward" is flown along the same axis (along_axis).
inline Pose as_camera_sees(Pose p, double axis_deg)
{
    if (axis_deg == 0.0) {
        return p;
    }
    const double a = axis_deg * 3.14159265358979323846 / 180.0;
    const double pitch = p.pitch_deg, roll = p.roll_deg;
    p.yaw_deg += axis_deg;
    p.pitch_deg = pitch * std::cos(a) - roll * std::sin(a);
    p.roll_deg = roll * std::cos(a) + pitch * std::sin(a);
    return p;
}

// A speed along the camera's axis as the autopilot wants it: forward along the nose and to the right of it.
inline void along_axis(double speed, double axis_deg, double& forward, double& right)
{
    const double a = axis_deg * 3.14159265358979323846 / 180.0;
    forward = speed * std::cos(a);
    right = speed * std::sin(a);
}

class PoseHistory {
public:
    explicit PoseHistory(double keep_s = 3.0) : keep_s_(keep_s) {}

    // Add the latest pose. Yaw is unwrapped against the previous sample, so differences never jump by 360.
    void add(Pose p);
    // Pose at time t, interpolated between samples. Times up to 0.25 s past either end take the end sample;
    // returns false if the history is empty or t is further outside it.
    bool at(double t, Pose& out) const;
    bool latest(Pose& out) const;
    bool empty() const
    {
        std::lock_guard<std::mutex> lk(m_);
        return q_.empty();
    }
    void clear()
    {
        std::lock_guard<std::mutex> lk(m_);
        q_.clear();
    }

private:
    mutable std::mutex m_;
    std::deque<Pose> q_;
    double keep_s_;
};
