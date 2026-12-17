// How far away the wearer is once their feet are out of the picture (problem F18, 2026-12-16).
//
// With the camera as mounted the feet leave the picture at about 2.0 m in the hover, and from 2.4 m while the drone brakes with its
// nose up: inside the range it is to hold. Nothing in the box then says the distance well: the head's row does not, the lens is only
// a few decimetres above the head and 10 cm of height are half a metre of distance. Taking the nearest of three such guesses
// (estimate_range) read over 0.4 m short in 29 of 100 such pictures, and the drone climbed from a wearer who stood still.
//
// Known well are: where they were when the feet were last seen, how they walked, and where the drone has flown since. That is
// carried on here, and corrected softly by how wide they are in the picture (the width learned while the feet showed), each by how
// far it can be trusted. And they cannot be farther than the ground at the picture's bottom edge: their feet are below it.
// Worked out on recorded flights against the true distance: over 0.4 m short in 11 of 100 (finding 222).
#pragma once

#include <algorithm>
#include <cmath>
#include <deque>
#include <utility>

struct CarriedRangeParams {
    bool on = false;
    double accel_m_s2 = 1.5;    // how fast a person changes their walk
    double width_share = 0.15;  // the width's distance is trusted to this share of it ...
    double width_min_m = 0.2;
    // Turning round, with arms and stride seen from the side, a person is for a moment much wider (0.95 m for 0.55, walk11) and the width
    // says they rush at the drone. While the feet still show, both distances are known: by how much the width was off in the last
    // mistrust_s is added to its error. 0 = off. Longer, or stronger, and somebody really near is read too far.
    double mistrust = 0.0;
    double mistrust_s = 1.0;
    // Near the drone the head's row does tell: at 1 m, with the lens half a metre above it, 0.15 m of height error are 0.3 m of distance;
    // at 2.5 m they are 0.75. Weighed by that. Without it a wearer 1.05 m away read 2.6 m (walk13). 0 = off.
    double head_err_m = 0.0;
    // Out of the feet's sight they are taken to come to a stand within about this time, not to walk on as before: somebody who does walk on
    // is seen with their feet again soon, somebody who stopped is not. 0 = walk on.
    double slowing_s = 0.0;
    // ... but not one who comes at the drone: their feet go further out of the picture the nearer they come, so they are never seen
    // again to say they walk on. Taken as stopping, they read 0.5 to 0.7 m too far and the climb came late (walk16 flight 4: 0.66 m
    // over the head; walk17 flight 6: 0.52 m, 2026-12-17). On: only the part of their walk that is not towards the drone slows.
    bool keep_coming = false;
    double alike = 8.0;         // ... and neighbouring pictures err alike: so many count as one
    double edge_slack_m = 0.2;  // beyond the ground at the bottom edge, at most
    double max_speed_m_s = 2.0;
    double max_gap_s = 2.0;     // not seen for longer: start again
};

class CarriedRange {
public:
    explicit CarriedRange(const CarriedRangeParams& p = CarriedRangeParams{}) : p_(p) {}
    // Much wider than their distance explains, while the feet still showed, within the last keep_s: they are turning round. It comes
    // before they have stopped, and well before the distance says so: time to stop going towards them (approach.hpp).
    bool turning(double t, double wider, double keep_s) const
    {
        for (const auto& o : off_) {
            if (t - o.first <= keep_s && o.second >= wider) {
                return true;
            }
        }
        return false;
    }
    void reset()
    {
        have_ = false;
        off_.clear();
    }

    // One picture taken at t from north, east; bearing_deg of the wearer clockwise from north. feet_m: the distance from the feet's
    // row; with the feet out of the picture feet_m <= 0; width_m is the distance the width gives, edge_m the ground at the
    // bottom edge, head_m what the head's row gives with the head head_drop_m below the lens (each <= 0: not known). Returns the distance along the bearing, or -1 when nothing is known.
    double update(double t, double feet_m, double width_m, double edge_m, double bearing_deg, double north, double east, double head_m = -1.0,
                  double head_drop_m = 0.0)
    {
        const double b = bearing_deg * 3.14159265358979323846 / 180.0;
        const double un = std::cos(b), ue = std::sin(b), o = un * north + ue * east;
        const bool feet = feet_m > 0.0;
        double z = feet ? feet_m : width_m;
        if (feet && width_m > 0.0 && p_.mistrust > 0.0) {
            off_.emplace_back(t, std::log(feet_m / width_m));   // > 0: wider than it should be
        }
        double off = 0.0;
        while (!off_.empty() && (t - off_.front().first > p_.mistrust_s || t < off_.front().first)) {
            off_.pop_front();
        }
        for (const auto& o : off_) {
            off = std::max(off, std::fabs(o.second));
        }
        if (!feet && z > 0.0 && edge_m > 0.0) {
            z = std::min(z, edge_m + p_.edge_slack_m);
        }
        const double sd = feet ? std::hypot(0.12, 0.06 * z) * std::sqrt(2.0)
                               : std::max(p_.width_min_m, std::hypot(p_.width_share, p_.mistrust * off) * z) * std::sqrt(p_.alike);
        if (!have_ || t < t_ || t - t_ > p_.max_gap_s) {
            have_ = false;
            if (!(z > 0.0)) {
                return -1.0;
            }
            have_ = true;
            t_ = t;
            x_[0] = north + z * un;
            x_[1] = east + z * ue;
            x_[2] = x_[3] = 0.0;
            for (auto& row : P_) {
                std::fill(row, row + 4, 0.0);
            }
            P_[0][0] = P_[1][1] = 0.3;
            P_[2][2] = P_[3][3] = 1.0;
            return z;
        }
        step(t - t_);
        if (!feet && p_.slowing_s > 0.0) {
            const double k = std::exp(-(t - t_) / p_.slowing_s);
            const double vr = un * x_[2] + ue * x_[3];   // < 0: coming nearer
            if (p_.keep_coming && vr < 0.0) {
                x_[2] = vr * un + (x_[2] - vr * un) * k;
                x_[3] = vr * ue + (x_[3] - vr * ue) * k;
            } else {
                x_[2] *= k;
                x_[3] *= k;
            }
        }
        t_ = t;
        const double r0 = along(un, ue) - o;
        correct(-ue, un, -ue * north + un * east, 0.05 * std::max(0.5, r0));  // the bearing is known to about 3 degrees
        if (z > 0.0) {
            correct(un, ue, o + z, sd);
        }
        if (!feet && p_.head_err_m > 0.0 && head_m > 0.0 && head_drop_m > 0.15) {
            const double h = edge_m > 0.0 ? std::min(head_m, edge_m + p_.edge_slack_m) : head_m;
            correct(un, ue, o + h, std::max(0.15, h * p_.head_err_m / head_drop_m) * std::sqrt(p_.alike));
        }
        if (!feet && edge_m > 0.0 && along(un, ue) - o > edge_m + p_.edge_slack_m) {
            correct(un, ue, o + edge_m + p_.edge_slack_m, 0.15);
        }
        const double v = std::hypot(x_[2], x_[3]);
        if (v > p_.max_speed_m_s) {
            x_[2] *= p_.max_speed_m_s / v;
            x_[3] *= p_.max_speed_m_s / v;
        }
        return std::max(0.05, along(un, ue) - o);
    }

private:
    double along(double a, double b) const { return a * x_[0] + b * x_[1]; }

    void step(double dt)
    {
        if (dt <= 0.0) {
            return;
        }
        for (int i = 0; i < 2; ++i) {
            x_[i] += dt * x_[i + 2];
        }
        // P = A P A' + noise, A = [1 dt; 0 1] for each axis
        for (int j = 0; j < 4; ++j) {
            P_[0][j] += dt * P_[2][j];
            P_[1][j] += dt * P_[3][j];
        }
        for (auto& row : P_) {
            row[0] += dt * row[2];
            row[1] += dt * row[3];
        }
        const double q = p_.accel_m_s2 * p_.accel_m_s2 * 0.25 / std::max(dt, 0.01);
        for (int i = 0; i < 2; ++i) {
            P_[i][i] += q * dt * dt * dt * dt / 4.0;
            P_[i][i + 2] += q * dt * dt * dt / 2.0;
            P_[i + 2][i] += q * dt * dt * dt / 2.0;
            P_[i + 2][i + 2] += q * dt * dt;
        }
    }

    // a x north + b x east was measured as z, give or take sd
    void correct(double a, double b, double z, double sd)
    {
        double k[4];
        for (int i = 0; i < 4; ++i) {
            k[i] = P_[i][0] * a + P_[i][1] * b;
        }
        const double s = a * k[0] + b * k[1] + sd * sd, miss = z - along(a, b);
        for (int i = 0; i < 4; ++i) {
            x_[i] += k[i] / s * miss;
            for (int j = 0; j < 4; ++j) {
                P_[i][j] -= k[i] * k[j] / s;
            }
        }
    }

    CarriedRangeParams p_;
    bool have_ = false;
    std::deque<std::pair<double, double>> off_;  // how far the width was off, while the feet showed
    double t_ = 0.0, x_[4] = {0, 0, 0, 0}, P_[4][4] = {};
};
