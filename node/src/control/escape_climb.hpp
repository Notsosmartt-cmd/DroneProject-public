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
#include <string>

struct EscapeClimbParams {
    double near_m = 0.0;      // 0 = off
    double lead_s = 0.4;
    double climb_m = 1.5;
    double speed_m_s = 1.5;
    double clear_m = 2.0;
    double clear_s = 1.0;
    double window_s = 0.4;    // distances the closing speed is taken from
    double late_s = 0.15;     // pictures further apart than this: look that much further ahead (what is known is older)
    // Someone who comes nearer also gets wider in the picture, by closing speed / distance. The other measures also change when
    // the drone tips (feet out of the picture) or its height is corrected: three climbs from a wearer who stood still, hand5,
    // 2026-12-16. Wanted: at least this share of the widening the closing speed means. 0 = off. Nearer than wide_near_m: not asked.
    double wide_share = 0.0;
    double wide_near_m = 1.0;
    double lost_near_m = 1.5; // out of view with the last distance nearer than this, and closing: climb
};

class EscapeClimb {
public:
    explicit EscapeClimb(const EscapeClimbParams& p) : p_(p) {}

    // A distance measured by the camera at time t, and how (the feet row, the head row, the width ...). Two ways of measuring
    // can differ by half a metre: the moment the feet went out of the picture the distance fell from 2.39 to 1.89 m between two
    // frames and the drone shot up from a wearer who stood still (hand-over flights, 2026-12-16). So when the way changes, the
    // earlier distances are moved onto the new one, as if the wearer had gone on at the speed they had: the jump is no speed,
    // and the speed is not forgotten. (Forgetting it cost 0.4 s with a wearer walking up, whose feet leave the picture just
    // then: 0.39 m over the head instead of 1.3, round cross_first2.) how empty: not told, as before.
    void measure(double t, double range_m, const std::string& how = "")
    {
        if (!(range_m > 0.0)) {
            return;
        }
        if (how != how_) {
            if (pts_.size() >= 3 && t > pts_.back().first) {
                const double jump = range_m - (pts_.back().second - closing() * (t - pts_.back().first));
                for (auto& p : pts_) {
                    p.second += jump;
                }
            } else {
                pts_.clear();
            }
            how_ = how;
        }
        if (!pts_.empty() && (t <= pts_.back().first || t - pts_.back().first > 0.5)) {
            pts_.clear();
        }
        pts_.emplace_back(t, range_m);
        // never fewer than three: after skipped pictures the window alone held two, no speed could be taken from them, and a
        // second change of measure then threw those away too (cross_first4, 2026-12-16: 0.33 m over the head)
        while (pts_.size() > 3 && pts_.back().first - pts_.front().first > p_.window_s) {
            pts_.pop_front();
        }
    }

    // The width of the wearer's whole box in the same picture; <= 0: cut by the picture's side, not known.
    void width(double t, double px)
    {
        if (!(px > 1.0) || (!wide_.empty() && t <= wide_.back().first)) {
            if (!(px > 1.0)) {
                wide_.clear();
            }
            return;
        }
        wide_.emplace_back(t, std::log(px));
        while (t - wide_.front().first > 1.5) {
            wide_.pop_front();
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
            const bool soon = pts_.size() >= 3 && rl - v * (age + p_.lead_s + late()) < p_.near_m;
            if ((soon && widens(v, rl)) || (!seen && rl < p_.lost_near_m && widens(v, rl))) {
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
        wide_.clear();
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

    // How much longer than late_s one of the last two waits for a picture was.
    double late() const
    {
        const std::size_t n = pts_.size();
        if (n < 3) {
            return 0.0;
        }
        const double gap = std::max(pts_[n - 1].first - pts_[n - 2].first, pts_[n - 2].first - pts_[n - 3].first);
        return std::max(0.0, gap - p_.late_s);
    }

    // Did the box widen as someone does who closes at v from r? The fastest widening over 0.55 s ending in the last second counts
    // (arms and turning hide it for a moment). Too few widths: yes, the climb is the safe answer.
    bool widens(double v, double r) const
    {
        if (p_.wide_share <= 0.0 || r <= p_.wide_near_m) {
            return true;
        }
        double best = -1e9;
        bool any = false;
        for (std::size_t e = 0; e < wide_.size(); ++e) {
            if (wide_.back().first - wide_[e].first > 1.0) {
                continue;
            }
            double n = 0, tm = 0, wm = 0, stt = 0, stw = 0;
            for (std::size_t i = 0; i <= e; ++i) {
                if (wide_[e].first - wide_[i].first <= 0.55) {
                    n += 1; tm += wide_[i].first; wm += wide_[i].second;
                }
            }
            if (n < 3) {
                continue;
            }
            tm /= n;
            wm /= n;
            for (std::size_t i = 0; i <= e; ++i) {
                if (wide_[e].first - wide_[i].first <= 0.55) {
                    stt += (wide_[i].first - tm) * (wide_[i].first - tm);
                    stw += (wide_[i].first - tm) * (wide_[i].second - wm);
                }
            }
            // three widths close together say little: wait for 0.25 s of them
            if (stt > 0 && wide_[e].first - wide_.front().first >= 0.25) {
                best = std::max(best, stw / stt);
                any = true;
            }
        }
        return !any || best >= p_.wide_share * v / r;
    }

private:
    EscapeClimbParams p_;
    std::deque<std::pair<double, double>> wide_;
    std::deque<std::pair<double, double>> pts_;
    bool active_ = false;
    double clear_since_ = -1.0;
    std::string how_;
};
