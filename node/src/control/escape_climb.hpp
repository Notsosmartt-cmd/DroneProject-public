// Up and out of the way of a wearer who comes at the drone (problem F17, 2026-12-12). Following at 2.5 m, a wearer who turns
// round and walks back closes the gap at over 2 m/s: the drone cannot back away in time and they pass right under it, the
// propellers a hand's breadth over their head. Braking is done elsewhere (follow.hpp); this is the last resort.
//
// It watches the distances as the camera measures them. When they are shrinking so fast that the wearer would be inside
// near_m in lead_s, or when the wearer goes out of view from close by while coming nearer, it asks for climb_m more height.
// It lets go once they are seen beyond clear_m for clear_s; unseen, the drone stays up (they may be right below).
#pragma once

#include <algorithm>
#include <cmath>
#include <deque>

struct EscapeClimbParams {
    double near_m = 0.0;      // 0 = off
    double lead_s = 0.4;
    double climb_m = 1.5;
    double speed_m_s = 1.5;
    double clear_m = 2.0;
    double clear_s = 1.0;
    double window_s = 0.4;    // distances the closing speed is taken from
    double lost_near_m = 1.5; // out of view with the last distance nearer than this, and closing: climb
};

class EscapeClimb {
public:
    explicit EscapeClimb(const EscapeClimbParams& p) : p_(p) {}

    // A distance measured by the camera at time t.
    void measure(double t, double range_m)
    {
        if (!(range_m > 0.0)) {
            return;
        }
        if (!pts_.empty() && (t <= pts_.back().first || t - pts_.back().first > 0.5)) {
            pts_.clear();
        }
        pts_.emplace_back(t, range_m);
        while (pts_.back().first - pts_.front().first > p_.window_s) {
            pts_.pop_front();
        }
    }

    // Once a control step; seen: the wearer is in view now. True while the drone should be up.
    bool update(double t, bool seen)
    {
        if (p_.near_m <= 0.0 || pts_.empty()) {
            return active_;
        }
        const auto [tl, rl] = pts_.back();
        const double v = closing();
        const double age = t - tl;
        if (age >= 0.0 && age <= 1.0 && v > 0.3) {
            const bool soon = pts_.size() >= 3 && rl - v * (age + p_.lead_s) < p_.near_m;
            if (soon || (!seen && rl < p_.lost_near_m)) {
                active_ = true;
                clear_since_ = -1.0;
                return true;
            }
        }
        if (active_) {
            if (seen && age < 0.5 && rl >= p_.clear_m) {
                if (clear_since_ < 0.0) {
                    clear_since_ = t;
                }
                if (t - clear_since_ >= p_.clear_s) {
                    active_ = false;
                    clear_since_ = -1.0;
                }
            } else {
                clear_since_ = -1.0;
            }
        }
        return active_;
    }

    // Down speed (negative = up) while active: to climb_m over the held height, then stay.
    double down_speed(double alt_m, double held_alt_m) const
    {
        return -std::clamp(3.0 * (held_alt_m + p_.climb_m - alt_m), -0.5, p_.speed_m_s);
    }

    bool active() const { return active_; }
    void reset()
    {
        pts_.clear();
        active_ = false;
        clear_since_ = -1.0;
    }

    // m/s the distance is shrinking by (a straight line through the window); 0 with fewer than three.
    double closing() const
    {
        if (pts_.size() < 3) {
            return 0.0;
        }
        double tm = 0, rm = 0;
        for (const auto& [a, b] : pts_) {
            tm += a;
            rm += b;
        }
        tm /= pts_.size();
        rm /= pts_.size();
        double stt = 0, str = 0;
        for (const auto& [a, b] : pts_) {
            stt += (a - tm) * (a - tm);
            str += (a - tm) * (b - rm);
        }
        return stt > 0 ? -str / stt : 0.0;
    }

private:
    EscapeClimbParams p_;
    std::deque<std::pair<double, double>> pts_;
    bool active_ = false;
    double clear_since_ = -1.0;
};
