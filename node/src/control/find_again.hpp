// Knowing the wearer again by where they are (walking wearer, 2026-12-16). Lost for a moment, most often after they walked under the
// drone, they are next seen from behind: a blue top with no print in view, to which the shirt check rightly answers "can't tell". The
// search then turned on past them, again and again, and took 10 to 25 s to find them.
//
// Somebody in such a top is taken for the wearer when they can be them: the wearer was seen no longer than window_s ago, nobody else
// in view could be, and they could have walked there since. The shirt check goes on, and a top that turns out to be another lets go
// again. Nobody who can be them by place, but "can't tell" all the same: the drone keeps looking at them for look_s, then goes on.
#pragma once

#include <cmath>
#include <set>

struct FindAgainParams {
    double window_s = 0.0;      // 0 = off
    double walk_m_s = 1.6;      // as fast as a person walks
    double slack_m = 1.5;       // the places' own error ...
    double slack_share = 0.15;  // ... and this share of the distance
    double look_s = 6.0;
};

class FindAgain {
public:
    explicit FindAgain(const FindAgainParams& p = FindAgainParams{}) : p_(p) {}
    // The wearer, followed, at this place on the ground (m north and east, the drone's own frame).
    void seen(double t, double north, double east)
    {
        t_ = t;
        n_ = north;
        e_ = east;
        given_up_.clear();
        looking_at_ = -1;
    }
    // Could somebody at this place, range_m from the drone, be them?
    bool can_be(double t, double north, double east, double range_m) const
    {
        return p_.window_s > 0.0 && t_ >= 0.0 && t - t_ <= p_.window_s &&
               std::hypot(north - n_, east - e_) <= p_.slack_m + p_.slack_share * range_m + p_.walk_m_s * (t - t_);
    }
    // Somebody to keep looking at although nothing tells who they are? Each for look_s in all.
    bool worth_a_look(double t, int track_id)
    {
        if (p_.window_s <= 0.0 || track_id < 0 || given_up_.count(track_id)) {
            return false;
        }
        if (track_id != looking_at_) {
            looking_at_ = track_id;
            since_ = t;
        }
        if (t - since_ > p_.look_s) {
            given_up_.insert(track_id);
            return false;
        }
        return true;
    }
    // Somebody in view who is not ruled out: not to be turned away from, each for at most this long in a row. In 76 losses of over 4 s in
    // turning walks (2026-12-19) the wearer stood straight ahead, 2 degrees off and 1.7 m away in the middle, half of them in the picture still,
    // and the drone turned on past them to look right round.
    bool stay_with(double t, int track_id, double at_most_s)
    {
        if (track_id < 0 || at_most_s <= 0.0) {
            with_ = -1;
            return false;
        }
        if (track_id != with_) {
            with_ = track_id;
            with_since_ = t;
        }
        return t - with_since_ <= at_most_s;
    }
    void reset()
    {
        t_ = -1.0;
        given_up_.clear();
        looking_at_ = -1;
    }

private:
    FindAgainParams p_;
    double t_ = -1.0, n_ = 0.0, e_ = 0.0, since_ = 0.0;
    int looking_at_ = -1, with_ = -1;
    double with_since_ = 0.0;
    std::set<int> given_up_;
};
