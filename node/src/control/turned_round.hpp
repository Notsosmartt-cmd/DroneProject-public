// The wearer turns round: seen from their shoulders, before the distance shows it (problem F22, 2026-12-19). From behind, the left shoulder is
// on the left of the picture; side-on the two nearly fall together; from the front they have changed sides. Every pass with under a metre over
// the head began alike: the wearer had got 3.5 to 5 m ahead, the drone was catching up at 2 m/s, they turned and came back, and the two met
// 1.3 s later. The shrinking distance told of it half a second before. In the recorded walks two looks at the shoulders told of all 106 turns,
// 0.26 s after they began. A corner looks the same at first (they are side-on), so this only brakes; the climb asks for the front.
#pragma once

#include <deque>

struct TurnedRoundParams {
    double back_m_s = 0.0;        // for keep_s no faster than this backwards; 0 = off
    double keep_s = 1.2;
    double within_m = 5.0;        // only with the wearer nearer than this
    double climb_within_m = 0.0;  // their front seen from nearer than this just after the turn: up at once (escape_climb.hpp); 0 = never
    double min_sure = 0.5;
    double side_share = 0.4;      // shoulder to shoulder over shoulders to hips: less is side-on
    // Their front seen just after the turn: they come. Out of their way to the side at this speed for aside_s, still turned to them, so that they
    // pass beside the drone and in view, not under it. 0 = off. The camera does not look that way: only where there is room.
    double aside_m_s = 0.0;
    double aside_s = 1.6;
    double aside_accel_m_s2 = 4.0;
    // And a little up, for up_s, then down again by itself: when the turn is known they are 2.5 m away and there in a second, in which the drone
    // gets half a metre aside; 0.7 m up makes 1 m over the head. The escape climb goes 1.5 m up and stays until they are clear, out of its view.
    double up_m = 0.0;            // 0 = off
    double up_s = 1.5;
    double up_within_m = 3.5;
    double side_m_s = 0.0;        // while only their side has been seen: no faster than this forwards (a corner, or the first half of a turn)
};

class TurnedRound {
public:
    enum class Way { Nothing, Back, Side, Front };
    explicit TurnedRound(const TurnedRoundParams& p = TurnedRoundParams{}) : p_(p) {}
    bool on() const { return p_.back_m_s > 0.0 || p_.aside_m_s > 0.0 || p_.up_m > 0.0; }
    static Way way(double u_left, double u_right, double sure, double wide_over_torso, const TurnedRoundParams& p)
    {
        return sure < p.min_sure ? Way::Nothing : wide_over_torso < p.side_share ? Way::Side : u_left < u_right ? Way::Back : Way::Front;
    }
    // one look at the shoulders, taken at time t
    void see(double t, double u_left, double u_right, double sure, double wide_over_torso)
    {
        const Way w = way(u_left, u_right, sure, wide_over_torso, p_);
        if (w == Way::Nothing || (!looks_.empty() && t <= looks_.back().t)) {
            return;
        }
        looks_.push_back({t, w});
        while (t - looks_.front().t > 1.6) {
            looks_.pop_front();
        }
        const std::size_t n = looks_.size();
        int backs = 0;
        for (const auto& q : looks_) {
            backs += q.w == Way::Back;
        }
        if (n >= 2 && backs >= 3 && looks_[n - 1].w != Way::Back && looks_[n - 2].w != Way::Back) {
            if (t - side_t_ > 1.6) {
                side_t_ = t;
            }
            if (looks_[n - 1].w == Way::Front) {
                front_t_ = front_t_ >= side_t_ ? front_t_ : t;
            }
        }
    }
    // They have just turned: the most the drone may go forwards now (negative: back). wanted when there is nothing to say.
    double limit(double t, double wanted, double range_m) const
    {
        if (!on() || !(range_m > 0.0) || range_m > p_.within_m) {
            return wanted;
        }
        if (t - front_t_ < p_.keep_s && p_.back_m_s > 0.0) {
            return wanted < -p_.back_m_s ? wanted : -p_.back_m_s;
        }
        return t - side_t_ < p_.keep_s && wanted > p_.side_m_s ? p_.side_m_s : wanted;
    }
    // Sideways speed now (+ = to the right of the camera's view), dt after the last call. error_x: where they are in the picture; away from
    // that side, and the way once chosen is kept until it is over.
    double aside(double t, double dt, double error_x, double range_m)
    {
        double want = 0.0;
        if (p_.aside_m_s > 0.0 && t - front_t_ < p_.aside_s) {
            if (gone_for_ != front_t_ && range_m > 0.0 && range_m < p_.within_m) {
                gone_for_ = front_t_;
                way_ = error_x > 0.0 ? -1.0 : 1.0;
            }
            want = gone_for_ == front_t_ ? way_ * p_.aside_m_s : 0.0;
        }
        const double most = p_.aside_accel_m_s2 * dt;
        aside_ += want > aside_ + most ? most : want < aside_ - most ? -most : want - aside_;
        return aside_;
    }
    // Metres over the held height to be at now.
    double up(double t, double range_m)
    {
        if (p_.up_m > 0.0 && up_for_ != front_t_ && t - front_t_ < p_.up_s && range_m > 0.0 && range_m < p_.up_within_m) {
            up_for_ = front_t_;
            up_since_ = t;
        }
        return p_.up_m > 0.0 && t - up_since_ < p_.up_s ? p_.up_m : 0.0;
    }
    bool climb(double t, double range_m) const { return on() && range_m > 0.0 && range_m < p_.climb_within_m && t - front_t_ < 0.5; }
    void reset()
    {
        looks_.clear();
        side_t_ = front_t_ = -1e9;
        aside_ = 0.0;
        up_since_ = -1e9;
    }

private:
    struct Look {
        double t;
        Way w;
    };
    TurnedRoundParams p_;
    std::deque<Look> looks_;
    double side_t_ = -1e9, front_t_ = -1e9, gone_for_ = 0.0, way_ = 1.0, aside_ = 0.0, up_for_ = 0.0, up_since_ = -1e9;
};
