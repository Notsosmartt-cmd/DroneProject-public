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
    double side_m_s = 0.0;        // while only their side has been seen: no faster than this forwards (a corner, or the first half of a turn)
};

class TurnedRound {
public:
    enum class Way { Nothing, Back, Side, Front };
    explicit TurnedRound(const TurnedRoundParams& p = TurnedRoundParams{}) : p_(p) {}
    bool on() const { return p_.back_m_s > 0.0; }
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
        if (t - front_t_ < p_.keep_s) {
            return wanted < -p_.back_m_s ? wanted : -p_.back_m_s;
        }
        return t - side_t_ < p_.keep_s && wanted > p_.side_m_s ? p_.side_m_s : wanted;
    }
    bool climb(double t, double range_m) const { return on() && range_m > 0.0 && range_m < p_.climb_within_m && t - front_t_ < 0.5; }
    void reset()
    {
        looks_.clear();
        side_t_ = front_t_ = -1e9;
    }

private:
    struct Look {
        double t;
        Way w;
    };
    TurnedRoundParams p_;
    std::deque<Look> looks_;
    double side_t_ = -1e9, front_t_ = -1e9;
};
