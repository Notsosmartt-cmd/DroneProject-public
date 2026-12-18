// The wearer's distance and the drone's height from their two shoulders (the owner's idea, 2026-12-18; problem F21).
//
// The box alone cannot tell a crouch, or legs behind a wall, from a drone that is higher or further off. The shoulders can: they are as far
// apart as ever. Their distance in the picture gives the distance without the feet. With the feet's row it gives the drone's height without
// taking the wearer to stand; with the shoulders' own row, taking them to stand, it gives the height without the feet. Standing, the two agree.
// Crouching the first is right, behind a wall the second. Which: a person crouches, or steps behind something, within a second or so; the
// autopilot's height wanders by 0.1 to 0.2 m in that time. So while something changes the drone keeps its height, and when it is over the one
// that did not jump is right, and stays so until the two agree again. (Tried first and not kept, on 36 replayed crouch and wall flights, 11 to
// 13 of which would have sunk by over 0.3 m: the nearer to the height believed; limits on how far from it, for while both were refused the
// autopilot wandered until the wrong one passed; and choosing at once, half way through the crouch.)
//
// Only while the wearer faces the drone or has their back to it. Side-on the shoulders close up and read far: then none of this is used.
#pragma once

#include <algorithm>
#include <cmath>
#include <deque>
#include <vector>

#include "control/target_geometry.hpp"

struct ShoulderParams {
    bool on = false;
    double apart_frac = 0.20;    // shoulder joints apart, as a share of their height (the simulated figure: 0.344 of 1.723 m)
    double height_frac = 0.81;   // and their height above the ground, standing (1.40 of 1.723 m)
    double min_px = 30.0;        // closer together than this in the picture: too coarse
    double feet_ahead_m = 0.3;   // the box's feet row is this far in front of their middle (range_feet_offset_m)
    double agree_m = 0.2;        // the two this close together: they stand
    double jump_m = 0.25;        // a height that changes by more than this against the autopilot's ...
    double jump_s = 1.2;         // ... in this time: the wearer moved, not the drone
    double still_m = 0.1;        // over when neither changes by more than this ...
    double still_s = 0.5;        // ... in this time
    double event_max_s = 3.0;
    double drift = 1.0;          // meanwhile the autopilot's wandering of the last seconds is carried on (0: not)
    double hidden_m = 0.7;       // feet back in view that read further off than this: a wall's edge (1.2 m high: 0.8)
    double remember_s = 10.0;    // out of view for less: they are taken to be as low as they were
    double up_gate_m = 0.2;      // side-on, the whole box's height: at most this much higher than believed
    double middle_s = 0.7;       // each height is the middle one of so long: single pictures are noisy, and the choice leans to the lower
};

struct ShoulderFix {
    bool ok = false;
    double dist_m = -1.0;  // over the ground, lens to the middle between the shoulders
    double below_m = 0.0;  // the shoulders' middle this far below the lens
};

inline ShoulderFix shoulder_fix(double u1, double v1, double u2, double v2, double pitch_deg, const CameraModel& cam, double person_h_m,
                                const ShoulderParams& p)
{
    ShoulderFix f;
    const double px = std::hypot(u2 - u1, v2 - v1);
    if (px < p.min_px) {
        return f;
    }
    const double tilt = (pitch_deg + cam.mount_pitch_deg) * 3.14159265358979323846 / 180.0;  // nose up positive
    const double deep = cam.fx * p.apart_frac * person_h_m / px;                             // along the lens axis
    const double y = (0.5 * (v1 + v2) - cam.cy) / cam.fy, x = (0.5 * (u1 + u2) - cam.cx) / cam.fx;
    const double ahead = deep * (std::cos(tilt) + y * std::sin(tilt));
    f.below_m = deep * (y * std::cos(tilt) - std::sin(tilt));
    f.dist_m = std::hypot(ahead, deep * x);
    f.ok = ahead > 0.0;
    return f;
}

// A height that takes the wearer to stand, with no feet to bear it out (also the whole box's, side-on).
inline bool believable_standing(double standing_m, double believed_m, const ShoulderParams& p)
{
    return standing_m > 0.0 && standing_m - believed_m <= p.up_gate_m;
}

// The lens above the ground by the two ways; negative: not known.
struct ShoulderHeights {
    double standing_m = -1.0, by_feet_m = -1.0;
};

// feet_v_px: the box's bottom row, negative when it is out of the picture.
inline ShoulderHeights shoulder_heights(const ShoulderFix& f, double feet_v_px, double pitch_deg, const CameraModel& cam, double person_h_m,
                                        const ShoulderParams& p)
{
    ShoulderHeights h;
    if (!f.ok) {
        return h;
    }
    h.standing_m = f.below_m + p.height_frac * person_h_m;
    if (feet_v_px > 0.0) {
        const double down = std::atan((feet_v_px - cam.cy) / cam.fy) - (pitch_deg + cam.mount_pitch_deg) * 3.14159265358979323846 / 180.0;
        if (down > 0.05 && down < 1.4 && f.dist_m > p.feet_ahead_m) {
            h.by_feet_m = (f.dist_m - p.feet_ahead_m) * std::tan(down);
        }
    }
    return h;
}

// Which of the two, from the middle of the last pictures and what they were a moment ago.
class ShoulderHeight {
public:
    enum class Way { None, Stand, Feet, Kept };

    explicit ShoulderHeight(const ShoulderParams& p = ShoulderParams{}) : p_(p) {}

    // One picture: the two heights, the autopilot's and the one believed. The lens above the ground; negative while there is too little to go by.
    // All is kept as the difference from the autopilot's height, so that the drone's own climbing and sinking does not count.
    double update(double t, const ShoulderHeights& h, double autopilot_m, double believed_m)
    {
        const bool back = !q_.empty() && t - q_.back().t > p_.middle_s;
        if (back) {
            if (t - q_.back().t > p_.remember_s) {
                way_ = Way::None;
                lower_ = 0.0;
            }
            q_.clear();
            past_.clear();
            event_ = false;
            fresh_ = true;
        }
        q_.push_back({t, h.standing_m, h.by_feet_m, autopilot_m});
        while (t - q_.front().t > p_.middle_s) {
            q_.pop_front();
        }
        std::vector<double> s, f;
        for (const One& o : q_) {
            if (o.standing > 0.0) s.push_back(o.standing - o.autopilot);
            if (o.feet > 0.0) f.push_back(o.feet - o.autopilot);
        }
        if (s.size() < 3) {
            return -1.0;
        }
        const double standing = middle(s);
        const bool feet = f.size() >= 3 && h.by_feet_m > 0.0;
        const double by_feet = feet ? middle(f) : 0.0;
        const bool agree = feet && std::fabs(by_feet - standing) <= p_.agree_m;
        const double now = past_.empty() ? believed_m - autopilot_m : past_.back().used;
        if (fresh_ && !agree) {
            settle(feet, by_feet, standing, now);
        }
        fresh_ = false;
        if (!event_ && !agree && starts(t, feet, by_feet, standing)) {
            event_ = true;
            const Past* r = ago(t, p_.jump_s);
            event_t_ = r ? r->t : t;
            event_use_ = r ? r->used : now;
            event_rate_ = p_.drift * wandering(event_t_);
            event_from_ = t;
        }
        double use;
        if (event_) {
            use = event_use_ + event_rate_ * (t - event_t_);
            if (agree && t - event_from_ >= p_.still_s) {
                event_ = false;
            } else if ((t - event_from_ >= p_.still_s && still(t, feet, by_feet, standing)) || t - event_from_ >= p_.event_max_s) {
                event_ = false;
                lower_ = 0.0;
                settle(feet, by_feet, standing, use, p_.still_m);   // something did happen: a small crouch counts too
            }
        }
        if (!event_) {
            if (agree) {
                way_ = Way::Stand;
                lower_ = 0.0;
                use = 0.5 * (by_feet + standing);
            } else if (way_ == Way::Feet && feet) {
                use = by_feet;
            } else {
                if (way_ == Way::Feet) {
                    lower_ = std::clamp(standing - now, 0.0, 1.0);  // the feet are gone from the picture: as low as they were
                } else if (way_ == Way::Kept && feet && !had_feet_) {
                    // the feet are back: theirs, if they showed truly before they went, unless something now hides them
                    if (clear_ && std::fabs(by_feet - now) < p_.hidden_m) {
                        way_ = Way::Feet;
                    } else {
                        settle(feet, by_feet, standing, now);
                    }
                }
                way_ = way_ == Way::Feet && feet ? Way::Feet : Way::Kept;
                use = way_ == Way::Feet ? by_feet : standing - lower_;
            }
        }
        had_feet_ = feet;
        if (feet && !event_) {
            clear_ = way_ != Way::Kept;
        }
        past_.push_back({t, standing, by_feet, use, feet});
        while (t - past_.front().t > 5.0) {
            past_.pop_front();
        }
        return autopilot_m + use;
    }
    Way way() const { return way_; }
    bool waits() const { return event_; }
    double lower_m() const { return lower_; }  // their shoulders this much lower than standing

private:
    struct One {
        double t, standing, feet, autopilot;
    };
    struct Past {
        double t, standing, by_feet, used;
        bool feet;
    };
    // The newest picture at least this old; nullptr when there is none that old (half of it will do).
    const Past* ago(double t, double s) const
    {
        const Past* r = nullptr;
        for (const Past& o : past_) {
            if (t - o.t >= s) r = &o;
        }
        return r ? r : !past_.empty() && t - past_.front().t >= 0.5 * s ? &past_.front() : nullptr;
    }
    // How fast the difference in use had been changing before t0: the autopilot's wandering.
    double wandering(double t0) const
    {
        double n = 0, a = 0, b = 0, aa = 0, ab = 0;
        for (const Past& o : past_) {
            if (o.t <= t0) {
                const double x = o.t - t0;
                n += 1; a += x; b += o.used; aa += x * x; ab += x * o.used;
            }
        }
        const double d = n * aa - a * a;
        return n >= 15 && d > 1e-6 && -a / n > 0.5 ? std::clamp((n * ab - a * b) / d, -0.2, 0.2) : 0.0;
    }
    bool starts(double t, bool feet, double by_feet, double standing) const
    {
        if (feet && way_ == Way::Stand) {
            return true;  // the two part
        }
        const Past* r = ago(t, p_.jump_s);
        return r && ((way_ != Way::Feet && std::fabs(standing - r->standing) > p_.jump_m) ||
                     (way_ == Way::Feet && feet && r->feet && std::fabs(by_feet - r->by_feet) > p_.jump_m));
    }
    bool still(double t, bool feet, double by_feet, double standing) const
    {
        const Past* r = ago(t, p_.still_s);
        return r && std::fabs(standing - r->standing) <= p_.still_m && (!feet || !r->feet || std::fabs(by_feet - r->by_feet) <= p_.still_m);
    }
    // The feet's or the shoulders', whichever is nearer to what it ought to be. The shoulders' may have come down, never up.
    void settle(bool feet, double by_feet, double standing, double ought, double least = -1.0)
    {
        if (feet && std::fabs(by_feet - ought) <= std::fabs(standing - lower_ - ought)) {
            way_ = Way::Feet;
            return;
        }
        way_ = Way::Kept;
        if (std::fabs(standing - lower_ - ought) > (least > 0.0 ? least : p_.jump_m)) {
            lower_ = std::clamp(standing - ought, 0.0, 1.0);
        }
    }
    static double middle(std::vector<double>& x)
    {
        std::nth_element(x.begin(), x.begin() + static_cast<long>(x.size() / 2), x.end());
        return x[x.size() / 2];
    }
    ShoulderParams p_;
    std::deque<One> q_;
    std::deque<Past> past_;
    Way way_ = Way::None;
    double lower_ = 0.0;
    bool had_feet_ = false, event_ = false, fresh_ = true;
    bool clear_ = false;  // the last feet seen were the wearer's, not a wall's edge
    double event_t_ = 0.0, event_from_ = 0.0, event_use_ = 0.0, event_rate_ = 0.0;
};
