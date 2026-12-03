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

void StateMachine::stop(const std::string& why)
{
    state_ = State::Stopped;
    stop_reason_ = why;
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
        stop("link to PX4 lost");
        return state_;
    }
    if (state_ == State::Idle) {
        if (!offboard_active) {
            return state_;
        }
        was_offboard_ = true;
        if (target_seen) {
            state_ = State::Tracking;
        } else {
            state_ = State::Holding;
            lost_since_ = now_s;
        }
        return state_;
    }
    if (was_offboard_ && !offboard_active) {
        stop("PX4 left Offboard (pilot or failsafe)");
        return state_;
    }

    if (target_seen) {
        state_ = State::Tracking;
        return state_;
    }
    if (state_ == State::Tracking) {
        state_ = State::Lost;
        lost_since_ = now_s;
    }
    const double unseen = now_s - lost_since_;
    if (unseen >= p_.lost_stop_s) {
        stop("target lost for " + std::to_string(p_.lost_stop_s) + " s");
    } else if (unseen >= p_.lost_coast_s) {
        state_ = State::Holding;
    }
    return state_;
}
