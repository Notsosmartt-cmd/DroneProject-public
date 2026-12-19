// Out of view, the wearer walks on (problem F22, 2026-12-19). The commonest way a turning walk went wrong was not the pass itself but what came
// after it: they walked under or past the drone and it looked for them right round, at 40 deg/s, for 10 s in the middle, while they went 9 m away;
// back in the picture they were followed again within half a second. Where they were, which way and how fast they walked was known all along.
// This turns to where they must be by now, the shorter way, and stays with it; only when they are not there the look right round begins.
#pragma once

#include <algorithm>
#include <cmath>
#include <deque>

struct WalkOnParams {
    double rate_deg_s = 0.0;     // as fast as this; 0 = off
    double for_s = 6.0;          // the guess is worth something this long after they were last seen
    double fit_s = 1.0;          // their way and speed from this much of their walk
    double min_m_s = 0.3;        // slower than this they stand
    double max_m_s = 2.0;
    double ahead_s = 0.3;        // look this much further on: the turn takes time
    double gain = 4.0;           // deg/s for each degree still to go
    double there_deg = 12.0;     // this near the guess, and not seen for stay_s: they are not there
    double stay_s = 1.0;
};

class WalkOn {
public:
    explicit WalkOn(const WalkOnParams& p = WalkOnParams{}) : p_(p) {}
    // The wearer, seen at time t at this place (m north and east, the drone's own frame).
    void seen(double t, double north, double east)
    {
        if (!pts_.empty() && (t <= pts_.back().t || t - pts_.back().t > 0.6)) {
            pts_.clear();
        }
        pts_.push_back({t, north, east});
        while (t - pts_.front().t > p_.fit_s) {
            pts_.pop_front();
        }
        over_ = false;
        way_ = 0.0;
        there_t_ = -1.0;
    }
    // Where they must be at time t.
    bool guess(double t, double& north, double& east) const
    {
        if (pts_.empty()) {
            return false;
        }
        double vn = 0.0, ve = 0.0;
        if (pts_.size() >= 4 && pts_.back().t - pts_.front().t >= 0.4) {
            double tm = 0, nm = 0, em = 0, stt = 0, stn = 0, ste = 0;
            for (const auto& q : pts_) {
                tm += q.t, nm += q.n, em += q.e;
            }
            const double k = static_cast<double>(pts_.size());
            tm /= k, nm /= k, em /= k;
            for (const auto& q : pts_) {
                stt += (q.t - tm) * (q.t - tm), stn += (q.t - tm) * (q.n - nm), ste += (q.t - tm) * (q.e - em);
            }
            vn = stn / stt, ve = ste / stt;
            const double v = std::hypot(vn, ve);
            const double s = v < p_.min_m_s ? 0.0 : v > p_.max_m_s ? p_.max_m_s / v : 1.0;
            vn *= s, ve *= s;
        }
        const double on = std::max(0.0, t - pts_.back().t) + p_.ahead_s;
        north = pts_.back().n + vn * on;
        east = pts_.back().e + ve * on;
        return true;
    }
    // Not in view: the turn rate towards them (clockwise +). False: off, too long ago, or they were not there.
    bool turn(double t, double north, double east, double yaw_deg, double& rate)
    {
        double n = 0, e = 0;
        if (p_.rate_deg_s <= 0.0 || over_ || !guess(t, n, e) || t - pts_.back().t > p_.for_s) {
            return false;
        }
        double off = std::remainder(std::atan2(e - east, n - north) * 180.0 / 3.14159265358979323846 - yaw_deg, 360.0);
        // nearly behind, either way is as short: the one begun is kept
        if (way_ != 0.0 && std::fabs(off) > 120.0 && off * way_ < 0.0) {
            off += 360.0 * way_;
        }
        if (std::fabs(off) > 5.0) {
            way_ = off > 0.0 ? 1.0 : -1.0;
        }
        if (std::fabs(off) <= p_.there_deg) {
            there_t_ = there_t_ < 0.0 ? t : there_t_;
            if (t - there_t_ > p_.stay_s) {
                over_ = true;
                return false;
            }
        } else {
            there_t_ = -1.0;
        }
        rate = std::clamp(p_.gain * off, -p_.rate_deg_s, p_.rate_deg_s);
        return true;
    }
    double most_deg_s() const { return p_.rate_deg_s; }
    double way() const { return way_; }
    void reset()
    {
        pts_.clear();
        over_ = false;
    }

private:
    struct At {
        double t, n, e;
    };
    WalkOnParams p_;
    std::deque<At> pts_;
    bool over_ = false;
    double way_ = 0.0, there_t_ = -1.0;
};
