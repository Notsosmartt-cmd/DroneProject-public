// What the node is allowed to send, decided from target sightings, PX4's flight mode and time.
//
//   Idle      not in Offboard yet: send nothing (the main loop streams zero setpoints only while starting Offboard)
//   Tracking  target seen: send the controller's command
//   Lost      target unseen for less than lost_coast_s: send the last command, fading to zero
//   Holding   unseen for lost_coast_s up to lost_stop_s: send zero velocity (hover in place)
//   Stopped   unseen for lost_stop_s, PX4 left Offboard (the pilot took over), or the link dropped:
//             send nothing ever again in this run, so PX4's offboard-loss failsafe takes over.
//             Stopped is final: the node never re-enters Offboard by itself.
#pragma once

#include <string>

enum class State { Idle, Tracking, Lost, Holding, Stopped };

const char* to_string(State s);

struct SafetyParams {
    double lost_coast_s = 0.5;
    double lost_stop_s = 3.0;
};

class StateMachine {
public:
    explicit StateMachine(const SafetyParams& p) : p_(p) {}

    // Call once per loop. now_s is a monotonic time in seconds.
    // offboard_active: PX4 reports Offboard mode. link_ok: heartbeats from PX4 are arriving.
    State update(double now_s, bool target_seen, bool offboard_active, bool link_ok);

    State state() const { return state_; }
    // In Lost: fraction of the last command still applied (1 at loss, 0 at lost_coast_s).
    double coast_scale(double now_s) const;
    bool sends_setpoints() const { return state_ == State::Tracking || state_ == State::Lost || state_ == State::Holding; }
    const std::string& stop_reason() const { return stop_reason_; }

private:
    void stop(const std::string& why);

    SafetyParams p_;
    State state_ = State::Idle;
    bool was_offboard_ = false;
    double lost_since_ = 0.0;
    std::string stop_reason_;
};
