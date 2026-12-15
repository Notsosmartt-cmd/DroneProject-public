#include "control/pose_history.hpp"

#include <cmath>

void PoseHistory::add(Pose p)
{
    std::lock_guard<std::mutex> lk(m_);
    if (!q_.empty()) {
        const double prev = q_.back().yaw_deg;
        p.yaw_deg = prev + std::remainder(p.yaw_deg - prev, 360.0);
        if (p.t < q_.back().t) {
            q_.clear();  // clock went backwards: start again
        }
    }
    q_.push_back(p);
    while (q_.size() > 2 && q_.back().t - q_.front().t > keep_s_) {
        q_.pop_front();
    }
}

bool PoseHistory::at(double t, Pose& out) const
{
    constexpr double edge_s = 0.25;
    std::lock_guard<std::mutex> lk(m_);
    if (q_.empty() || t < q_.front().t - edge_s || t > q_.back().t + edge_s) {
        return false;
    }
    if (t <= q_.front().t) {
        out = q_.front();
        return true;
    }
    if (t >= q_.back().t) {
        out = q_.back();
        return true;
    }
    for (size_t i = 1; i < q_.size(); ++i) {
        const Pose& b = q_[i];
        if (b.t >= t) {
            const Pose& a = q_[i - 1];
            const double span = b.t - a.t;
            const double k = span > 0 ? (t - a.t) / span : 1.0;
            out.t = t;
            out.north_m = a.north_m + k * (b.north_m - a.north_m);
            out.east_m = a.east_m + k * (b.east_m - a.east_m);
            out.down_m = a.down_m + k * (b.down_m - a.down_m);
            out.yaw_deg = a.yaw_deg + k * (b.yaw_deg - a.yaw_deg);
            out.pitch_deg = a.pitch_deg + k * (b.pitch_deg - a.pitch_deg);
            out.roll_deg = a.roll_deg + k * (b.roll_deg - a.roll_deg);
            return true;
        }
    }
    out = q_.back();
    return true;
}

bool PoseHistory::latest(Pose& out) const
{
    std::lock_guard<std::mutex> lk(m_);
    if (q_.empty()) {
        return false;
    }
    out = q_.back();
    return true;
}
