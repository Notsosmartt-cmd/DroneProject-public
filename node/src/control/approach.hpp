// Coming up to the wearer without gliding on into them (problem F20, 2026-12-16). Two things the follow's own rule cannot do:
//
// 1. The drone answers a speed 0.25 s late and then with a lag of 0.5 s (fitted on 24 simulated flights to 0.06 m/s). The wearer stops,
//    the node asks for 0, and the drone glides on for most of a metre: of 38 climbs of the set walk8, 26 were from a wearer who had only
//    stopped or was turning round. lead: when the drone flies faster towards them than it should, ask for that much less again, so the
//    lag is mostly taken out. Only for slowing and backing away: gathering speed stays as gentle as it was.
// 2. They turn round and walk at the drone. The fit of their speed needs over half a second to say so; the shrinking distance less the
//    drone's own speed (EscapeClimb::theirs) says it at once: back away as fast as they come, and the climb is seldom needed.
//
// Settings chosen on tools/audit/approach_bench.cpp; judged in the simulator.
#pragma once

#include <algorithm>

struct ApproachParams {
    double lead = 0.0;           // 0 = off
    double lead_from_m_s = 0.0;  // so much too fast is left alone: the feet's row swings with the steps, the follow's speed with it, and
                                 // answered in full the drone rocked to and fro, 0.55 m/s in place of 0.32 (walk9, 2026-12-16)
    double lead_out = 0.0;       // the same for ending a retreat: flying back faster than wanted. 0 = off
    double back_away = 0.0;      // share of their speed at the drone answered at once; 0 = off
    double back_from_m_s = 0.3;  // slower than this: noise
    double back_within_m = 3.0;  // farther away: no need
    double turn_wider = 0.0;     // they look this much wider (the logarithm): turning round; not towards them for turn_keep_s. 0 = off
    double turn_keep_s = 0.7;
    double turn_back_m_s = 0.0;  // ask for this much backwards meanwhile: with the drone's lag it is a firm brake, not a retreat
    double turn_within_m = 4.0;
};

// Follow switched on while the take-off still climbs (the owner, 2026-12-16): the drone may be at 0.7 m, below the wearer's head, and the
// autopilot's height a metre out. Towards them only from min_height_m up, by a height the picture has confirmed; backwards always.
inline double not_while_low(double forward_m_s, double min_height_m, bool height_known, double height_m)
{
    return min_height_m > 0.0 && !(height_known && height_m >= min_height_m) ? std::min(0.0, forward_m_s) : forward_m_s;
}

// The follow's speed, or less when they come at the drone at theirs_m_s from range_m.
inline double back_away(const ApproachParams& p, double forward_m_s, double theirs_m_s, double range_m, double standoff_m, double gain)
{
    if (p.back_away <= 0.0 || theirs_m_s <= p.back_from_m_s || range_m >= p.back_within_m) {
        return forward_m_s;
    }
    return std::min(forward_m_s, -p.back_away * theirs_m_s + gain * std::min(0.0, range_m - standoff_m));
}

// What to ask of PX4 so that the drone, now at own_m_s, gets to wanted_m_s soon.
inline double lag_lead(const ApproachParams& p, double wanted_m_s, double own_m_s, double max_backward_m_s)
{
    const double under = std::min(0.0, wanted_m_s) - own_m_s - p.lead_from_m_s;  // backwards faster than wanted
    if (p.lead_out > 0.0 && own_m_s < 0.0 && under > 0.0) {
        return std::min(std::max(0.0, wanted_m_s), wanted_m_s + p.lead_out * under);  // never forwards for that
    }
    const double over = own_m_s - wanted_m_s - p.lead_from_m_s;
    if (p.lead <= 0.0 || over <= 0.0) {
        return wanted_m_s;
    }
    return std::max(std::min(wanted_m_s, -max_backward_m_s), wanted_m_s - p.lead * over);
}
