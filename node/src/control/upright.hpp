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
    // Seen anew, standing still, and the autopilot's height had wandered: the picture went on saying "higher", agree_m never came, and the
    // drone flew by a height half a metre wrong (low7 flight 4). So also upright when their width fits their height this well for anew_s, and
    // they seem no shorter than this: a crouch of half a metre is 0.34, the autopilot's wandering there was 0.2, and 0.28 in line4 flight 8.
    // A second of this was too long: close by, their feet leave the picture every few seconds, each return was "anew", and the drone flew up
    // to 1.0 m too high in three straight-line flights that were good without the watch (replayed: line3 flight 11, line4 flights 8 and 11).
    double anew_fits = 0.85;
    double anew_short = 0.30;
    double anew_s = 0.3;
    // While they are not upright the drone still has to notice that it sinks: the autopilot's height wandered 0.6 m in 8 s of a crouch, and
    // the drone came down to 1.35 m (low7 flight 2). How tall they seem from base_from_s to base_to_s after is then their height; seeming
    // taller than that by more than sink_m is the drone lower than believed (or they, rising: up is the safe answer), sink_max_m in all.
    double base_from_s = 1.0;
    double base_to_s = 2.0;
    // Their width over their height says it too, whatever the autopilot does: the height had slipped 0.3 m before the first was taken (low5
    // flight 1). Turned another way they are up to this much wider: so much is left out.
    double base_turn = 0.15;
    double sink_m = 0.12;
    double sink_max_m = 1.0;
    double sink_m_s = 0.15;    // and no faster: the autopilot's height wanders by under 0.1 m/s, somebody who stands up rises by 0.5
    // Not while the drone itself climbs or comes down faster than this: climbing out of their way it lost them for a moment, they were seen
    // anew from above, as wide as a crouch, and the descent was then taken for sinking: 0.55 m too high (walk34 flights 9 and 11).
    double sink_still_m_s = 0.3;
    // Their width's distance under this share of their feet's: the width's at once, without the second of too_wide_s. The wearer stepped behind
    // a wall 2.5 m off, its edge read 4.9 m, and in that second the drone came on at 1.7 m/s to 0.73 m, 0.3 m over the head (low10 flight 7).
    // Over 130 flights: 28 pictures at walls and crouches, the width right in all; 28 of 78,029 others, a moment's braking.
    double at_once = 0.55;
    // After a sudden loss the drone keeps this much higher, for wary_s and until they are upright: what is left of the height's error in a
    // crouch is 0.3 to 0.5 m, and no setting of the above took it away (low10 flights 3 and 4: 1.55 and 1.58 m up, mark 1.6).
    double wary_m = 0.25;
    double wary_s = 10.0;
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

// The feet's distance is not theirs: their width says they are far nearer.
inline bool far_nearer_by_width(double by_feet, double by_width, double at_once)
{
    return by_feet > 0.0 && by_width > 0.0 && by_width < at_once * by_feet;
}

// How much higher than the set height to keep, after a sudden loss.
class WaryHeight {
public:
    explicit WaryHeight(const UprightParams& p = UprightParams{}) : p_(p) {}
    void lost(double t) { lost_t_ = t; }
    double more_m(double t, bool upright)
    {
        if (lost_t_ >= 0.0 && upright && t - lost_t_ >= p_.wary_s) {
            lost_t_ = -1.0;
        }
        return lost_t_ >= 0.0 ? p_.wary_m : 0.0;
    }

private:
    UprightParams p_;
    double lost_t_ = -1.0;
};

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
        lower_ = 0.0;
        if (!p_.on || picture_h <= 0.0) {
            return;
        }
        if (!q_.empty() && t - q_.back().t > p_.gap_s) {
            q_.clear();
            upright_ = false;
            after_gap_ = true;
            walks_since_ = agrees_since_ = wide_since_ = fits_since_ = -1.0;
            no_base(t);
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
                lose(b0, t);
            } else if (!upright_ && is - was < -p_.drop && squats) {
                no_base(t);  // lower still
            } else if (!upright_ && is - was > p_.drop && is > -p_.rise_fit) {
                upright_ = true;
            }
        }
        since(wide_since_, width_share > 0.0 && width_share < p_.too_wide, t);
        if (upright_ && wide_since_ >= 0.0 && t - wide_since_ >= p_.too_wide_s) {
            lose(q_.front().bias, t);
        }
        since(agrees_since_, autopilot_h - picture_h > bias - p_.agree_m && (width_share <= 0.0 || width_share >= p_.fits), t);
        if (!upright_ && !just_lost_ && after_gap_ && agrees_since_ >= 0.0 && t - agrees_since_ >= p_.agree_s) {
            upright_ = true;
        }
        since(fits_since_, width_share >= p_.anew_fits && std::log(std::max(0.3, autopilot_h - bias) / picture_h) > -p_.anew_short, t);
        if (!upright_ && !just_lost_ && (after_gap_ || sunk_ > 0.2) && fits_since_ >= 0.0 && t - fits_since_ >= p_.anew_s) {
            upright_ = true;
        }
        if (!just_lost_ && walks_since_ >= 0.0 && t - walks_since_ >= p_.walk_s) {
            upright_ = true;
        }
        after_gap_ = after_gap_ && !upright_;
        if (upright_) {
            sunk_ = 0.0;
        } else if (moves_up_or_down(t, autopilot_h)) {
            last_sink_t_ = t;
            if (!have_base_) {
                no_base(t);
            }
        } else {
            sinks(t, autopilot_h, picture_h, bias, width_share);
        }
    }
    // Not upright, and the drone is this much lower than believed (0: not, or not known).
    double lower_m() const { return lower_; }
    bool upright() const { return !p_.on || upright_; }
    bool just_lost() const { return just_lost_; }
    double bias_floor() const { return floor_; }

private:
    void no_base(double t)
    {
        base_t0_ = t;
        have_base_ = false;
        tall_.clear();
    }
    // over the last half second, by the autopilot
    bool moves_up_or_down(double t, double autopilot_h) const
    {
        for (auto o = q_.rbegin(); o != q_.rend(); ++o) {
            if (t - o->t >= 0.45) {
                return std::fabs(autopilot_h - o->autopilot) > p_.sink_still_m_s * (t - o->t);
            }
        }
        return false;
    }
    void sinks(double t, double autopilot_h, double picture_h, double bias, double width_share)
    {
        tall_.push_back({t, autopilot_h, picture_h, width_share});
        if (!have_base_) {
            if (t - base_t0_ < p_.base_to_s) {
                return;
            }
            std::vector<double> x, wide;
            for (const Tall& o : tall_) {
                if (o.t - base_t0_ >= p_.base_from_s) {
                    if (o.share > 0.0) {
                        wide.push_back(-std::log(o.share) - p_.base_turn);
                    }
                    x.push_back(std::log(o.picture / std::max(0.3, o.autopilot - bias)));
                }
            }
            if (x.size() < 5) {
                return;
            }
            base_ = std::max(0.0, middle(x));
            if (wide.size() >= 5) {
                base_ = std::max(base_, middle(wide));
            }
            have_base_ = true;
            last_sink_t_ = t;
        }
        while (tall_.front().t < t - 0.7) {
            tall_.pop_front();
        }
        std::vector<double> x;
        for (const Tall& o : tall_) {
            x.push_back(o.autopilot - bias - o.picture * std::exp(-base_));
        }
        const double by = x.size() >= 4 ? middle(x) - p_.sink_m : 0.0;
        const double dt = std::clamp(t - last_sink_t_, 0.0, 0.5);
        last_sink_t_ = t;
        lower_ = std::clamp(by, 0.0, std::max(0.0, std::min(p_.sink_max_m - sunk_, p_.sink_m_s * dt)));
        sunk_ += lower_;
    }
    void lose(double floor, double t)
    {
        sunk_ = 0.0;
        no_base(t);
        upright_ = false;
        just_lost_ = true;
        floor_ = floor;
        walks_since_ = -1.0;
        q_.clear();  // places by the feet and by the width do not mix: the step between them is no walk
    }
    struct One {
        double t, picture, autopilot, bias, n, e, shape;
    };
    struct Tall {
        double t, autopilot, picture, share;
    };
    static double middle(std::vector<double>& x)
    {
        std::nth_element(x.begin(), x.begin() + static_cast<long>(x.size() / 2), x.end());
        return x[x.size() / 2];
    }
    template <class F>
    static double median(const std::vector<const One*>& v, F f)
    {
        std::vector<double> x;
        x.reserve(v.size());
        for (const One* o : v) {
            x.push_back(f(*o));
        }
        return middle(x);
    }
    static void since(double& t0, bool yes, double t) { t0 = yes ? (t0 < 0.0 ? t : t0) : -1.0; }

    UprightParams p_;
    std::deque<One> q_;
    std::deque<Tall> tall_;
    bool have_base_ = false;
    double base_t0_ = 0.0, base_ = 0.0, lower_ = 0.0, sunk_ = 0.0, last_sink_t_ = 0.0, fits_since_ = -1.0;
    bool upright_ = true, just_lost_ = false, after_gap_ = false;
    double walks_since_ = -1.0, agrees_since_ = -1.0, wide_since_ = -1.0, floor_ = 0.0;
};
