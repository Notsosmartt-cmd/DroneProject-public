// The hand-over from the automatic take-off (problem S28; the owner, 2026-12-16): PX4 takes the drone up by itself, to a height
// and a place that are only roughly right, the pilot switches Follow on, and the node does the rest.
//
//   FirstLook   nobody has been seen since Follow was switched on: turn slowly on the spot until somebody is, at most
//               max_turn_deg round. Somebody who may be the wearer: keep them in the picture while the lock makes up its mind.
//   FirstApproach  after the hand-over the wearer may be 5 to 10 m away. The follow's own speed there is up to 2.5 m/s; it closed the
//               last metres so fast that the climb away from somebody running at the drone (escape_climb.hpp) took the drone's own
//               speed for theirs, went up to 3.7 m and lost them (2026-12-16). Until it has been near the set distance once, the
//               drone goes no faster than max_m_s plus the wearer's own speed away from it.
//   GoalHeight  which height to hold: the one the drone was at when Follow came on, until the picture has shown how far the
//               autopilot's height is out (VisualHeight settled); from then on the goal's. Never before: the goal's number means
//               nothing while the autopilot's own height may be a metre out.
#pragma once

#include <algorithm>

struct FirstLookParams {
    double rate_deg_s = 0.0;       // 0 = off: hover and wait, as before
    double max_turn_deg = 760.0;   // twice round and a bit
    double towards_gain = 30.0;    // deg/s for each half picture width off the middle
};

class FirstLook {
public:
    explicit FirstLook(const FirstLookParams& p = FirstLookParams{}) : p_(p) {}
    // bearing_deg: where the wearer was last seen, against the nose now (clockwise +), if that was not long ago. The look begins to that
    // side: in join1 (2026-12-16) they had slid out to the left in the climb, and it turned right, 280 degrees, before it had them.
    // rate_deg_s: this look's own speed (0: the set one). The look after a loss in the follow goes faster than the first look after the
    // take-off: the wearer is near and walking, and at 20 deg/s half a turn took 8 s (walk15, flight 6, 2026-12-17).
    void engaged(double bearing_deg = 0.0, double rate_deg_s = 0.0)
    {
        seen_ = false;
        turned_ = 0.0;
        side_ = bearing_deg < 0.0 ? -1.0 : 1.0;
        rate_ = rate_deg_s > 0.0 ? rate_deg_s : p_.rate_deg_s;
    }
    void seen() { seen_ = true; }
    bool looking() const { return p_.rate_deg_s > 0.0 && !seen_; }
    double turned_deg() const { return turned_; }
    // Turn rate to ask for, deg/s, clockwise +.
    double rate(double dt)
    {
        if (!looking() || turned_ >= p_.max_turn_deg) {
            return 0.0;
        }
        turned_ += rate_ * dt;
        return side_ * rate_;
    }
    double towards(double error_x) const
    {
        return looking() ? std::clamp(p_.towards_gain * error_x, -rate_, rate_) : 0.0;
    }

private:
    FirstLookParams p_;
    bool seen_ = true;             // before the first engagement there is nothing to look for
    double turned_ = 0.0;
    double side_ = 1.0;
    double rate_ = 0.0;
};

class FirstApproach {
public:
    explicit FirstApproach(double max_m_s = 0.0, double near_m = 0.5) : max_(max_m_s), near_(near_m) {}   // max 0 = off
    void engaged() { arrived_ = false; }
    // The forward speed allowed: speed as the follow asks, range now, the distance to keep, the wearer's speed away.
    double limit(double speed, double range_m, double standoff_m, double away_m_s)
    {
        if (max_ <= 0.0 || arrived_) {
            return speed;
        }
        if (range_m > 0.0 && range_m <= standoff_m + near_) {
            arrived_ = true;
            return speed;
        }
        return std::min(speed, max_ + std::max(0.0, away_m_s));
    }
    bool arrived() const { return arrived_; }

private:
    double max_, near_;
    bool arrived_ = true;
};

class GoalHeight {
public:
    GoalHeight(bool on, double goal_m) : on_(on), goal_m_(goal_m) {}
    void engaged() { given_ = false; }
    // True once for each engagement: now hold goal_m().
    bool take(bool picture_height_settled)
    {
        if (!on_ || given_ || !picture_height_settled) {
            return false;
        }
        given_ = true;
        return true;
    }
    double goal_m() const { return goal_m_; }

private:
    bool on_;
    double goal_m_;
    bool given_ = true;
};
