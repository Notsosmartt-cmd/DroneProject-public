// The wearer's distance and the drone's height from their two shoulders (the owner's idea, 2026-12-18; problem F21).
//
// The box alone cannot tell a crouch, or legs behind a wall, from a drone that is higher or further off. The shoulders can: they are as far
// apart as ever. Their distance in the picture gives the distance without the feet. With the feet's row it gives the drone's height without
// taking the wearer to stand; with the shoulders' own row, taking them to stand, it gives the height without the feet. Standing, the two agree.
// Crouching the first is right, behind a wall the second; which of them, ShoulderHeight below weighs picture by picture.
//
// Only while the wearer faces the drone or has their back to it. Side-on the shoulders close up and read far: then none of this is used.
#pragma once

#include <algorithm>
#include <cmath>

#include "control/target_geometry.hpp"

struct ShoulderParams {
    bool on = false;
    double apart_frac = 0.20;    // shoulder joints apart, as a share of their height (the simulated figure: 0.344 of 1.723 m)
    double height_frac = 0.81;   // and their height above the ground, standing (1.40 of 1.723 m)
    double min_px = 30.0;        // closer together than this in the picture: too coarse
    double feet_ahead_m = 0.3;   // the box's feet row is this far in front of their middle (range_feet_offset_m)
    // Turning round they are side-on for a moment, the shoulders close up and read far: 3.0 and 3.3 m for 1.6 and 1.8 in walk38 flights 5 and 6. The
    // drone took them to walk away, did not back off and climbed half a second before they were under it. ShoulderDistance:
    double leave_m_s = 1.8;      // nobody followed walks away faster than this, over the ground ...
    double leave_slack_m = 0.25; // ... beyond this much: a further reading is left out ...
    double leave_again_s = 0.8;  // ... unless it goes on for so long (0: every reading is taken)
    // Their feet hidden when the shoulders were last let through: for so long after, the box's lower edge is not taken for their feet if it has
    // them further by more than hidden_jump_m all at once.
    // A wall's top read 1.5 to 2.5 m too far each time the shoulders dropped out, and the drone rocked between 2.1 and 4.2 m (low17 flight 6).
    double hidden_after_s = 4.0; // 0: as before
    double hidden_jump_m = 0.5;
    double stay_s = 1.0;         // of these, where they were last for so long, then by how wide they are
    double up_gate_m = 0.2;      // side-on, the whole box's height: at most this much higher than believed
    // The filter below. Tuned on 130 recorded flights with 5% error drawn into the true points, checked on 18 others (finding 246).
    double wander = 0.04;        // the autopilot's height slips by about this, m in the first second
    double carry = 1.0;          // the autopilot's slipping of the last seconds goes on while it is unsure how low they are (0: not)
    double carry_s = 2.5;        // learned over so long, while it is sure
    double stand_sd = 0.07;      // one picture's height by the shoulders' row, m
    double feet_sd = 0.12;       // and by the feet's
    double jump_rate = 0.25;     // they go down or up this often, per second
    double hide_rate = 0.15;     // their feet go behind something, or come out
    double hidden_min = 0.35;    // an edge that passes for their feet makes the drone read at least this much too low, m ...
    double hidden_max = 1.3;     // ... and at most this
    double count = 1.0;          // one picture counts for so much of an independent one: neighbours share their error
    double lean = 0.3;           // what is sent leans to the lower height, so the drone flies higher: so many spreads
    double unseen_slip = 0.07;   // out of view the autopilot's height may slip by so much a second, one way
    double remember_s = 10.0;    // out of view for longer: nothing is known of how low they are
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

// Which distances from the shoulders to believe. Nearer: always, at once. Further: no further than a walker gets, and with the feet below the
// picture no further than where its lower edge meets the ground. What is not believed leaves them where they were: to go by their box instead
// was worse, behind a wall it reads its edge (replayed, 2026-12-19).
class ShoulderDistance {
public:
    explicit ShoulderDistance(const ShoulderParams& p = ShoulderParams{}) : p_(p) {}
    // dist_m: measured; edge_m: to their middle when their feet stand at the picture's lower edge, negative with the feet in view; on_m: how far the
    // drone has come towards them since the last call. The distance to go by.
    double take(double t, double dist_m, double edge_m, double on_m)
    {
        as_measured_ = true;
        if (p_.leave_again_s <= 0.0) {
            return dist_m;
        }
        const double d = edge_m > 0.0 ? std::min(dist_m, edge_m) : dist_m;
        const bool known = last_call_ >= 0.0 && t - last_call_ < 2.0;
        last_call_ = t;
        ref_ -= on_m;
        if (known && d > ref_ + p_.leave_slack_m + p_.leave_m_s * (t - ref_t_) && t - ref_t_ < p_.leave_again_s) {
            as_measured_ = false;
            return std::max(0.3, ref_);
        }
        as_measured_ = d > 0.95 * dist_m;
        ref_ = d;
        ref_t_ = t;
        return d;
    }
    bool as_measured() const { return as_measured_; }   // false: held back or cut short, and then it says nothing about the height either

private:
    ShoulderParams p_;
    double last_call_ = -1.0, ref_ = 0.0, ref_t_ = 0.0;
    bool as_measured_ = true;
};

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

// How far they are while the shoulders do not say. since_s: since they last did; hidden: their feet were not in view then;
// stayed_m: the distance then, less what the drone came on; by_width_m: by their learned width, negative when not known; by_box_m: as without shoulders.
inline double without_shoulders(double since_s, bool hidden, double stayed_m, double by_width_m, double by_box_m, const ShoulderParams& p)
{
    if (!hidden || since_s > p.hidden_after_s || by_box_m <= stayed_m + p.hidden_jump_m) {
        return by_box_m;
    }
    if (since_s <= p.stay_s || by_width_m <= 0.0) {
        return since_s <= 3.0 * p.stay_s ? std::max(0.3, stayed_m) : by_box_m;
    }
    return by_width_m;
}

// Which of the two, and how low the wearer is: every possibility weighed at once.
//
// They stand, or are down by 5 cm, 10 cm, ... 1 m; and their feet are in view, or an edge passes for them. For each of these 42 the drone's
// height is followed on its own (a Kalman filter on the difference from the autopilot's height, which slips a little); each picture makes some
// likelier and others less so. Until low13 (2026-12-18) one choice was made half a second after a crouch: the autopilot had slipped 0.2 m by
// then, it was nearly a toss-up, and once wrong it stayed wrong, 0.4 to 0.6 m too high by its own account, so the drone sank.
class ShoulderHeight {
public:
    enum class Way { None, Stand, Feet, Kept };

    explicit ShoulderHeight(const ShoulderParams& p = ShoulderParams{}) : p_(p) {}

    // One picture: the two heights, the autopilot's and the one believed. The lens above the ground.
    double update(double t, const ShoulderHeights& h, double autopilot_m, double believed_m)
    {
        if (h.standing_m <= 0.0) {
            return -1.0;
        }
        if (lost_since_ >= 0.0 && t - lost_since_ > 0.5) {
            start(believed_m - autopilot_m, 1.0, 0.5);   // no picture fits any of the possibilities any more: the height was wrong, not they
        } else if (last_t_ < 0.0 || t - last_t_ > p_.remember_s) {
            start(believed_m - autopilot_m, last_t_ < 0.0 ? 0.15 : 0.15 + p_.unseen_slip * std::min(20.0, t - last_t_), last_t_ < 0.0 ? 0.9 : 0.5);
        } else {
            predict(std::max(0.0, t - last_t_));
        }
        const double dt = last_t_ < 0.0 ? 1e9 : t - last_t_;
        last_t_ = t;
        if (see(h.standing_m - autopilot_m, h.by_feet_m > 0.0, h.by_feet_m - autopilot_m)) {
            lost_since_ = -1.0;
        } else if (lost_since_ < 0.0) {
            lost_since_ = t;
        }
        double mean = 0.0, sq = 0.0, best = -1.0;
        lower_ = 0.0;
        for (int f = 0; f < 2; ++f) {
            for (int i = 0; i < N; ++i) {
                const One& o = s_[f][i];
                mean += o.w * o.m;
                sq += o.w * (o.v + o.m * o.m);
                lower_ += o.w * i * STEP;
                if (o.w > best) {
                    best = o.w;
                    way_ = f ? Way::Kept : i <= 2 ? Way::Stand : Way::Feet;
                }
            }
        }
        spread_ = std::sqrt(std::max(0.0, sq - mean * mean));
        if (dt > 1.0) {
            rate_ = 0.0;        // not seen for a while
        } else if (dt > 1e-3 && spread_ < 0.1 && std::fabs(lower_ - last_lower_) < 0.02) {
            rate_ += std::min(1.0, dt / p_.carry_s) * (std::clamp((mean - last_mean_) / dt, -0.5, 0.5) - rate_);
            rate_ = std::clamp(rate_, -0.2, 0.2);
        }
        last_mean_ = mean;
        last_lower_ = lower_;
        return autopilot_m + mean - p_.lean * spread_;
    }
    Way way() const { return way_; }              // the likeliest: stands; down, by their feet; feet hidden
    double lower_m() const { return lower_; }     // their shoulders this much lower than standing
    double spread_m() const { return spread_; }   // how unsure, m

private:
    static constexpr int N = 21;
    static constexpr double STEP = 0.05;
    struct One {
        double w = 0, m = 0, v = 0;  // how likely, the height less the autopilot's, its variance
    };
    void start(double diff, double sd, double upright)
    {
        for (int f = 0; f < 2; ++f) {
            for (int i = 0; i < N; ++i) {
                s_[f][i] = {(f ? 0.2 : 0.8) * (i == 0 ? upright : (1.0 - upright) / (N - 1)), diff, sd * sd};
            }
        }
        rate_ = 0.0;
        lost_since_ = -1.0;
    }
    void predict(double dt)
    {
        const double go = 1.0 - std::exp(-p_.jump_rate * dt), hide = 1.0 - std::exp(-p_.hide_rate * dt);
        const double unseen = dt > 0.4 ? p_.unseen_slip * dt : 0.0;
        One n[2][N];
        // the moves: half of them to standing, half to any depth; so only sums are needed
        for (int f = 0; f < 2; ++f) {
            double w = 0, m = 0, q = 0;
            for (int i = 0; i < N; ++i) {
                const One& o = s_[f][i];
                w += o.w; m += o.w * o.m; q += o.w * (o.v + o.m * o.m);
            }
            for (int i = 0; i < N; ++i) {
                const One& o = s_[f][i];
                const double in = go * (0.5 / N + (i == 0 ? 0.5 : 0.0)), stay = 1.0 - go;
                n[f][i] = {stay * o.w + in * w, stay * o.w * o.m + in * m, stay * o.w * (o.v + o.m * o.m) + in * q};   // weight, and moments
            }
        }
        for (int f = 0; f < 2; ++f) {
            for (int i = 0; i < N; ++i) {
                const One &a = n[f][i], &b = n[1 - f][i];
                const double w = (1.0 - hide) * a.w + hide * b.w, m = (1.0 - hide) * a.m + hide * b.m, q = (1.0 - hide) * a.v + hide * b.v;
                One& o = s_[f][i];
                o.w = w;
                o.m = w > 1e-30 ? m / w : 0.0;
                o.v = (w > 1e-30 ? std::max(1e-5, q / w - o.m * o.m) : 0.01) + p_.wander * p_.wander * dt + unseen * unseen;
                o.m += p_.carry * rate_ * std::min(dt, 1.0);
            }
        }
    }
    static double normal(double e, double var) { return std::exp(-0.5 * e * e / var) / std::sqrt(6.283185307179586 * var); }
    // One measurement of the height, which may also be nonsense (the floor): then it moves nothing.
    static double measure(One& o, double z, double sd, double floor)
    {
        const double e = z - o.m, var = o.v + sd * sd, l = normal(e, var), r = l / (l + floor), k = r * o.v / var;
        o.m += k * e;
        o.v *= 1.0 - k;
        return l + floor;
    }
    // False: the shoulders' row fits none of the possibilities worth speaking of.
    bool see(double standing, bool feet, double by_feet)
    {
        double sum = 0.0, fits = 0.0;
        for (int f = 0; f < 2; ++f) {
            for (int i = 0; i < N; ++i) {
                One& o = s_[f][i];
                double l = measure(o, standing - i * STEP, p_.stand_sd, 0.03);
                fits += o.w * l;
                if (feet && f == 0) {
                    l *= measure(o, by_feet, p_.feet_sd, 0.03);
                } else if (feet) {
                    const double sd = std::sqrt(o.v + p_.feet_sd * p_.feet_sd) * 1.4142135623730951, gap = o.m - by_feet;
                    l *= 0.03 + 0.5 * (std::erf((gap - p_.hidden_min) / sd) - std::erf((gap - p_.hidden_max) / sd)) / (p_.hidden_max - p_.hidden_min);
                }
                o.w *= std::pow(l, p_.count);
                sum += o.w;
            }
        }
        for (auto& f : s_) {
            for (One& o : f) {
                o.w = sum > 1e-250 ? o.w / sum : 1.0 / (2 * N);
            }
        }
        return fits > 0.06;
    }
    ShoulderParams p_;
    One s_[2][N];
    double last_t_ = -1.0, lower_ = 0.0, spread_ = 0.0;
    double lost_since_ = -1.0, rate_ = 0.0, last_mean_ = 0.0, last_lower_ = 0.0;
    Way way_ = Way::None;
};
