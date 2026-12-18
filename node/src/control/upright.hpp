// Is the wearer known to be upright? (problem F21, set low1, 2026-12-18)
//
// The height from the picture (VisualHeight) takes them to be as tall as they are. Somebody who crouches looks like a drone that is too
// high, and the drone came down on them: to 1.41 m of 2, in steps too small for the old guard, which asked their width only beyond 0.6 m.
// The width does not settle it either: side-on they are narrower, and a crouch then fits. What does: a person loses height within a second
// or two, the barometer over tens of seconds; and nobody walks at an ordinary pace while crouching. So "higher than believed" counts only
// while they are known to be upright. "Lower than believed" always counts: it only ever sends the drone up.
//
// The same watch catches legs that are hidden (low1 flight 7: a wall 1.2 m high, half a metre before them). The wall's top then passes for
// their feet, feet and height both say "twice as far", and the drone came in to 0.04 m, 0.16 m over the head. The width, learned while all
// was well, still tells the distance; main.cpp takes the nearer of the two and learns no new width until they are known to be upright.
#pragma once

#include <algorithm>
#include <cmath>
#include <deque>
#include <vector>

struct UprightParams {
    bool on = false;
    double drop = 0.18;        // this much of their seeming height gone (as a logarithm: 16%) within the window ...
    double squat = 0.2;        // ... and this much of their shape, height over width: not upright. The height alone raised a false alarm one to
                               // three times a flight with nobody crouching (line6): it was the autopilot's height that slipped. The
                               // barometer, the pitch and the distance leave the shape alone, turning round leaves the height. 0 = not asked
    double walk_m_s = 0.6;     // at this speed over the ground ...
    double walk_s = 1.0;       // ... for this long without a break they are upright again
    double rise_fit = 0.15;    // or they rise as suddenly, to within this share of the height believed
    double gap_s = 1.0;        // out of sight for longer: not known
    double agree_m = 0.15;     // seen anew: upright when for agree_s the picture does not say "higher" by more than this
    double agree_s = 1.0;
    double too_wide = 0.62;    // their width's distance under this share of their height's for too_wide_s: legs hidden little by little ...
    double too_wide_s = 1.0;   // (front and side differ by a third at most, so turning round does not do it)
    double fits = 0.75;        // ... and walking makes them upright only with the width's distance at least this share of the height's
};

// How far a wearer is who is not known to be upright, from whole boxes: by_feet and by_height as measured, by_width from the width learned
// while they were. Crouching, their feet are right and their height reads far; legs hidden, both read far. So the width's, unless the feet
// say nearer. But when feet and height do not agree at all there was no distance, and the drone stayed 4 to 8 m off for 45 s (low3 flight 4;
// its own height was wrong, and the feet's distance with it): then the width's, or the height's if that is nearer, which can only read far.
// Negative: the width does not help, keep what there is.
inline double distance_not_upright(double by_feet, double by_height, double by_width, bool agree)
{
    if (by_width <= 0.0) {
        return -1.0;
    }
    if (!agree) {
        return by_height > 0.0 ? std::min(by_width, by_height) : by_width;
    }
    return by_width < by_feet ? by_width : -1.0;
}

class UprightWatch {
public:
    explicit UprightWatch(const UprightParams& p = UprightParams{}) : p_(p) {}

    // One whole picture of them: the autopilot's camera height, the picture's, the difference in use (VisualHeight::bias_m) and where they
    // stand: by their feet, and by the nearer of feet and width, used while they are not upright; width_share: the width's distance over the
    // height's, 0 when not known; shape: their box, height over width, 0 when not known. After it upright() is current; bias_floor() is the difference of before a sudden loss, to go back to, when just_lost().
    void update(double t, double autopilot_h, double picture_h, double bias, double north_m, double east_m, double near_north_m, double near_east_m,
                double width_share = 0.0, double shape = 0.0)
    {
        just_lost_ = false;
        if (!p_.on || picture_h <= 0.0) {
            return;
        }
        if (!q_.empty() && t - q_.back().t > p_.gap_s) {
            q_.clear();
            upright_ = false;
            after_gap_ = true;
            walks_since_ = agrees_since_ = wide_since_ = -1.0;
        }
        q_.push_back({t, picture_h, autopilot_h, bias, upright_ ? north_m : near_north_m, upright_ ? east_m : near_east_m, shape});
        while (q_.front().t < t - 4.0) {
            q_.pop_front();
        }
        std::vector<const One*> now, then, step, lately;
        for (const One& o : q_) {
            if (o.t >= t - 0.4) {
                now.push_back(&o);
            }
            if (o.t >= t - 0.7) {  // longer than now: arms and legs swing
                lately.push_back(&o);
            }
            if (o.t <= t - 1.5) {
                then.push_back(&o);
            }
            if (o.t >= t - 1.7 && o.t <= t - 1.3) {
                step.push_back(&o);
            }
        }
        if (now.size() >= 3 && step.size() >= 3) {
            const double v = std::hypot(median(now, [](const One& o) { return o.n; }) - median(step, [](const One& o) { return o.n; }),
                                        median(now, [](const One& o) { return o.e; }) - median(step, [](const One& o) { return o.e; })) / 1.3;
            since(walks_since_, v > p_.walk_m_s && (width_share <= 0.0 || width_share >= p_.fits), t);
        }
        if (now.size() >= 3 && then.size() >= 5) {
            // how tall they seem, as a share of their height, with the difference held still over the window
            const double b0 = upright_ ? then.back()->bias : bias;
            const auto seem = [b0](const One& o) { return std::log(std::max(0.3, o.autopilot - b0) / o.picture); };
            const double is = median(now, seem), was = median(then, seem);
            const auto log_shape = [](const One& o) { return o.shape > 0.0 ? std::log(o.shape) : 0.0; };
            const bool squats = p_.squat <= 0.0 || shape <= 0.0 || median(then, log_shape) - median(lately, log_shape) > p_.squat;
            if (upright_ && is - was < -p_.drop && squats) {
                lose(b0);
            } else if (!upright_ && is - was > p_.drop && is > -p_.rise_fit) {
                upright_ = true;
            }
        }
        since(wide_since_, width_share > 0.0 && width_share < p_.too_wide, t);
        if (upright_ && wide_since_ >= 0.0 && t - wide_since_ >= p_.too_wide_s) {
            lose(q_.front().bias);
        }
        since(agrees_since_, autopilot_h - picture_h > bias - p_.agree_m, t);
        if (!upright_ && !just_lost_ && after_gap_ && agrees_since_ >= 0.0 && t - agrees_since_ >= p_.agree_s) {
            upright_ = true;
        }
        if (!just_lost_ && walks_since_ >= 0.0 && t - walks_since_ >= p_.walk_s) {
            upright_ = true;
        }
        after_gap_ = after_gap_ && !upright_;
    }
    bool upright() const { return !p_.on || upright_; }
    bool just_lost() const { return just_lost_; }
    double bias_floor() const { return floor_; }

private:
    void lose(double floor)
    {
        upright_ = false;
        just_lost_ = true;
        floor_ = floor;
        walks_since_ = -1.0;
        q_.clear();  // places by the feet and by the width do not mix: the step between them is no walk
    }
    struct One {
        double t, picture, autopilot, bias, n, e, shape;
    };
    template <class F>
    static double median(const std::vector<const One*>& v, F f)
    {
        std::vector<double> x;
        x.reserve(v.size());
        for (const One* o : v) {
            x.push_back(f(*o));
        }
        std::nth_element(x.begin(), x.begin() + static_cast<long>(x.size() / 2), x.end());
        return x[x.size() / 2];
    }
    static void since(double& t0, bool yes, double t) { t0 = yes ? (t0 < 0.0 ? t : t0) : -1.0; }

    UprightParams p_;
    std::deque<One> q_;
    bool upright_ = true, just_lost_ = false, after_gap_ = false;
    double walks_since_ = -1.0, agrees_since_ = -1.0, wide_since_ = -1.0, floor_ = 0.0;
};
