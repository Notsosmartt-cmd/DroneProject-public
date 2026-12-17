// Turning after a person who has left the picture (problem F15). At the Pi's three pictures a second a wearer who turns round
// and walks past the drone is out of the picture between two of them; hovering where they were lost them in 15 of 16
// simulated follows, with the wearer 1 to 3 m away (2026-12-12). This gives a turn towards the side they left by, until they
// are seen again or max_turn_deg has been turned. It turns only: the drone stays where it is.
#pragma once

#include <algorithm>
#include <cmath>

struct LostTurnParams {
    double rate_deg_s = 0.0;      // 0 = off: hover and wait, as before
    double max_turn_deg = 150.0;
    double behind_deg = 330.0;    // they passed under the drone (escape_climb.hpp): look right round for them
    double min_error = 0.15;      // last seen nearer the middle than this (in half-widths): no side to turn to
};

class LostTurn {
public:
    explicit LostTurn(const LostTurnParams& p = LostTurnParams{}) : p_(p) {}
    // Each time the person is seen: where in the picture (error_x, + = right).
    void seen(double error_x)
    {
        last_ = error_x;
        turned_ = 0.0;
        has_ = true;
    }
    // While they are not: the turn rate to ask for (deg/s, clockwise +), dt seconds after the last call. under: the drone
    // has just climbed over them, so they are behind it now, whichever side of the middle they were last on.
    double rate(double dt, bool under = false)
    {
        if (p_.rate_deg_s <= 0.0 || !has_ || (!under && std::fabs(last_) < p_.min_error) ||
            turned_ >= (under ? p_.behind_deg : p_.max_turn_deg)) {
            return 0.0;
        }
        turned_ += p_.rate_deg_s * dt;
        return last_ > 0.0 ? p_.rate_deg_s : -p_.rate_deg_s;
    }
    // Somebody in view may be them: turn gently to keep them in the picture while the checks make up their mind.
    double towards(double error_x) const
    {
        return p_.rate_deg_s <= 0.0 || !has_ ? 0.0 : std::clamp(30.0 * error_x, -p_.rate_deg_s, p_.rate_deg_s);
    }
    // The turn is over (or there was no side to turn to): time for a slow look right round.
    bool done(bool under = false) const
    {
        return !has_ || (!under && std::fabs(last_) < p_.min_error) || turned_ >= (under ? p_.behind_deg : p_.max_turn_deg);
    }
    void reset() { has_ = false; }
    // The way it turned (+1 clockwise, -1 the other way), 0 when it has not turned. The slow look that follows goes on that way:
    // they were walking that way. In walk15's flight 8 (2026-12-17) it turned 146 degrees left after them, then looked round to
    // the right and went 290 degrees before it had them again, 61 degrees past where the quick turn had stopped.
    double side() const { return has_ && turned_ > 0.0 ? (last_ > 0.0 ? 1.0 : -1.0) : 0.0; }

private:
    LostTurnParams p_;
    double last_ = 0.0, turned_ = 0.0;
    bool has_ = false;
};
