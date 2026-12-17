#include "safety/state_machine.hpp"

const char* to_string(State s)
{
    switch (s) {
    case State::Idle: return "idle";
    case State::Tracking: return "tracking";
    case State::Lost: return "lost";
    case State::Holding: return "holding";
    case State::Stopped: return "stopped";
    }
    return "?";
}

void StateMachine::drop(const std::string& why, bool px4_still_offboard)
{
    reason_ = why;
    if (p_.standby) {
        state_ = State::Idle;
        wait_for_offboard_off_ = px4_still_offboard;
    } else {
        state_ = State::Stopped;
    }
}

double StateMachine::coast_scale(double now_s) const
{
    if (state_ != State::Lost || p_.lost_coast_s <= 0.0) {
        return 0.0;
    }
    const double f = 1.0 - (now_s - lost_since_) / p_.lost_coast_s;
    return f < 0.0 ? 0.0 : (f > 1.0 ? 1.0 : f);
}

State StateMachine::update(double now_s, bool target_seen, bool offboard_active, bool link_ok)
{
    if (state_ == State::Stopped) {
        return state_;
    }
    if (!link_ok && state_ != State::Idle) {
        reason_ = "link to PX4 lost";
        state_ = State::Stopped;  // final even in standby
        return state_;
    }
    if (state_ == State::Idle) {
        if (!offboard_active) {
            wait_for_offboard_off_ = false;
            return state_;
        }
        if (wait_for_offboard_off_) {
            return state_;  // still the Offboard we just left (or a mode change in flight): do not re-engage
        }
        ++engagements_;
        seen_yet_ = target_seen;
        if (target_seen) {
            state_ = State::Tracking;
        } else {
            state_ = State::Holding;
            lost_since_ = now_s;
        }
        return state_;
    }
    if (!offboard_active) {
        drop("PX4 left Offboard (pilot or failsafe)", false);
        return state_;
    }

    if (target_seen) {
        seen_yet_ = true;
        state_ = State::Tracking;
        return state_;
    }
    if (state_ == State::Tracking) {
        state_ = State::Lost;
        lost_since_ = now_s;
    }
    const double unseen = now_s - lost_since_;
    const double look = seen_yet_ ? p_.find_again_s : p_.first_look_s;
    const double limit = look < p_.lost_stop_s ? p_.lost_stop_s : look;
    if (unseen >= limit) {
        drop("target lost for " + std::to_string(limit) + " s", true);
    } else if (unseen >= p_.lost_coast_s) {
        state_ = State::Holding;
    }
    return state_;
}
