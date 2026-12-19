#include "control/follow.hpp"

#include <algorithm>
#include <cmath>

namespace {
constexpr double kPi = 3.14159265358979323846;
double rad(double d) { return d * kPi / 180.0; }
} // namespace

void Follow::maybe_nearer(double t_capture, double range_m, double bearing_deg, const Pose& at)
{
    if (!(range_m > 0.0)) {
        return;
    }
    near_t_ = t_capture;
    near_north_ = at.north_m + range_m * std::cos(rad(at.yaw_deg + bearing_deg));
    near_east_ = at.east_m + range_m * std::sin(rad(at.yaw_deg + bearing_deg));
}

bool Follow::measure(double t_capture, double range_m, double bearing_deg, const Pose& at)
{
    if (range_m <= 0.0) {
        return true;
    }
    if (!pts_.empty() && (t_capture < pts_.back().t || t_capture - pts_.back().t > p_.gate_reset_s)) {
        pts_.clear();  // clock went back, or nothing accepted for a long while (hidden, out of view): start again
        first_reject_t_ = -1.0;
    }
    const double yaw = rad(at.yaw_deg);
    const double lateral = range_m * std::tan(rad(std::clamp(bearing_deg, -80.0, 80.0)));
    // Forward (cos, sin) and right (-sin, cos) in north/east, heading clockwise from north.
    Point pt;
    pt.t = t_capture;
    pt.north = at.north_m + range_m * std::cos(yaw) - lateral * std::sin(yaw);
    pt.east = at.east_m + range_m * std::sin(yaw) + lateral * std::cos(yaw);
    if (!pts_.empty()) {
        double n, e, vn, ve;
        target_at(t_capture, n, e, vn, ve);
        const double miss = std::hypot(pt.north - n, pt.east - e);
        if (miss > p_.gate_m + p_.gate_speed * (t_capture - pts_.back().t)) {
            if (first_reject_t_ < 0.0) {
                first_reject_t_ = t_capture;
            }
            if (t_capture - first_reject_t_ < p_.gate_reset_s) {
                return false;
            }
            pts_.clear();  // nothing else for a while: this is where the target is now
        }
    }
    first_reject_t_ = -1.0;
    pts_.push_back(pt);
    while (!pts_.empty() && pts_.back().t - pts_.front().t > p_.window_s) {
        pts_.pop_front();
    }
    return true;
}

bool Follow::fit(std::size_t first, double& north, double& east, double& v_north, double& v_east) const
{
    const std::size_t n_pts = pts_.size() - first;
    const Point& last = pts_.back();
    if (n_pts < 3 || last.t - pts_[first].t < p_.min_span_s) {
        return false;
    }
    double tm = 0, nm = 0, em = 0;
    for (std::size_t i = first; i < pts_.size(); ++i) {
        tm += pts_[i].t;
        nm += pts_[i].north;
        em += pts_[i].east;
    }
    const double n = static_cast<double>(n_pts);
    tm /= n;
    nm /= n;
    em /= n;
    double stt = 0, stn = 0, ste = 0;
    for (std::size_t i = first; i < pts_.size(); ++i) {
        stt += (pts_[i].t - tm) * (pts_[i].t - tm);
        stn += (pts_[i].t - tm) * (pts_[i].north - nm);
        ste += (pts_[i].t - tm) * (pts_[i].east - em);
    }
    if (stt <= 0) {
        return false;
    }
    v_north = stn / stt;
    v_east = ste / stt;
    const double speed = std::hypot(v_north, v_east);
    if (speed > p_.max_target_speed) {
        v_north *= p_.max_target_speed / speed;
        v_east *= p_.max_target_speed / speed;
    }
    // The fitted line's value at the newest point.
    north = nm + v_north * (last.t - tm);
    east = em + v_east * (last.t - tm);
    return true;
}

bool Follow::target_at(double t, double& north, double& east, double& v_north, double& v_east) const
{
    if (pts_.empty()) {
        return false;
    }
    const Point& last = pts_.back();
    v_north = v_east = 0.0;
    north = last.north;
    east = last.east;
    fit(0, north, east, v_north, v_east);
    if (p_.fast_window_s > 0.0) {
        // The short fit: used when it disagrees with the long one (a stop, a start, a turn).
        std::size_t first = pts_.size() - 1;
        while (first > 0 && last.t - pts_[first - 1].t <= p_.fast_window_s) {
            --first;
        }
        double fn, fe, fvn, fve;
        const double span_needed = 0.6 * p_.fast_window_s;
        if (pts_.size() - first >= 3 && last.t - pts_[first].t >= span_needed && fit(first, fn, fe, fvn, fve) &&
            std::hypot(fvn - v_north, fve - v_east) > p_.fast_switch_m_s) {
            north = fn;
            east = fe;
            v_north = fvn;
            v_east = fve;
        }
    }
    north += v_north * (t - last.t);
    east += v_east * (t - last.t);
    return true;
}

FollowOut Follow::command(double t, const Pose& now, double error_x, double closing_m_s) const
{
    FollowOut o;
    if (pts_.empty() || t - pts_.back().t > p_.max_age_s) {
        integral_ = 0.0;
        along_hist_.clear();
        last_cmd_t_ = -1.0;
        return o;
    }
    double n, e, vn, ve;
    target_at(t, n, e, vn, ve);
    const double yaw = rad(now.yaw_deg);
    const double fn = std::cos(yaw), fe = std::sin(yaw);
    o.active = true;
    o.range_now_m = (n - now.north_m) * fn + (e - now.east_m) * fe;
    o.target_along_m_s = vn * fn + ve * fe;
    double err = o.range_now_m - p_.standoff_m;
    err = std::fabs(err) <= p_.deadband_m ? 0.0 : (err > 0 ? err - p_.deadband_m : err + p_.deadband_m);
    double ff = p_.feedforward * o.target_along_m_s;
    bool rising = false;
    if (p_.ff_rise_m_s > 0.0) {
        along_hist_.emplace_back(t, o.target_along_m_s);
        while (along_hist_.size() > 1 && t - along_hist_.front().first > p_.ff_rise_window_s) {
            along_hist_.pop_front();
        }
        rising = o.target_along_m_s - along_hist_.front().second > p_.ff_rise_m_s;
    }
    if (p_.ff_fade_m > 0.0 && ff > 0.0 && !rising) {
        // The nearer of the predicted distance and the last measured one (the fit runs on after a stop).
        const Point& last = pts_.back();
        const double measured = (last.north - now.north_m) * fn + (last.east - now.east_m) * fe;
        const double nearest = std::min(o.range_now_m, measured);
        ff *= std::clamp((nearest - (p_.standoff_m - p_.ff_fade_start_m - p_.ff_fade_m)) / p_.ff_fade_m, 0.0, 1.0);
    }
    if (p_.closing_to_m_s > 0.0 && ff > 0.0 && o.range_now_m < p_.standoff_m + 0.7) {
        ff *= std::clamp((p_.closing_to_m_s - closing_m_s) / std::max(0.01, p_.closing_to_m_s - p_.closing_from_m_s), 0.0, 1.0);
    }
    double v = ff + p_.gain * err;
    if (p_.integral_gain > 0.0) {
        const double dt = last_cmd_t_ >= 0.0 ? std::clamp(t - last_cmd_t_, 0.0, 0.2) : 0.0;
        last_cmd_t_ = t;
        const double raw = o.range_now_m - p_.standoff_m;  // no dead band
        if (raw * integral_ < 0.0) {
            integral_ *= std::exp(-dt / 0.2);  // the error has changed sign: the old correction dies away fast
        }
        if (std::fabs(raw) < 1.5 && std::fabs(error_x) <= p_.centre_zero) {
            integral_ = std::clamp(integral_ + p_.integral_gain * raw * dt, -p_.integral_max_m_s, p_.integral_max_m_s);
        }
        v += integral_;
    }
    if (v > 0.0) {
        const double ax = std::fabs(error_x);
        const double k = ax <= p_.centre_full ? 1.0
                       : ax >= p_.centre_zero ? 0.0
                                              : (p_.centre_zero - ax) / (p_.centre_zero - p_.centre_full);
        v *= k;
    }
    if (p_.brake_floor_m > 0.0) {
        // No faster than can still stop brake_floor_m short of a person who stops dead now.
        const Point& last = pts_.back();
        const double measured = (last.north - now.north_m) * fn + (last.east - now.east_m) * fe;
        double nearest = std::min(o.range_now_m, measured);
        if (near_t_ >= 0.0 && t >= near_t_ && t - near_t_ <= 0.5) {
            nearest = std::min(nearest, (near_north_ - now.north_m) * fn + (near_east_ - now.east_m) * fe);
        }
        const double room = nearest - p_.brake_floor_m;
        const double cap = (room > 0.0 ? std::sqrt(2.0 * p_.brake_accel_m_s2 * room) : 0.0) - p_.brake_accel_m_s2 * p_.brake_react_s
                         - (p_.brake_closing ? std::max(0.0, -o.target_along_m_s) : 0.0);
        v = std::min(v, cap);
        if (p_.catch_floor_m > 0.0) {
            const double more = nearest - p_.catch_floor_m;
            const double hurry = (more > 0.0 ? std::sqrt(2.0 * p_.brake_accel_m_s2 * more) : 0.0) - p_.brake_accel_m_s2 * p_.brake_react_s;
            v = std::min(v, std::max(hurry, std::max(0.0, o.target_along_m_s) + p_.catch_extra_m_s));
        }
    }
    if (p_.depart_hold_m_s > 0.0 && o.target_along_m_s >= p_.depart_hold_m_s && o.range_now_m >= p_.depart_hold_min_m) {
        v = std::max(v, 0.0);
    }
    o.forward_m_s = std::clamp(v, -p_.max_backward_m_s, p_.max_forward_m_s);
    return o;
}
