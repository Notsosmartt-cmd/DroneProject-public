// What the node is allowed to send, decided from target sightings, PX4's flight mode and time.
//
//   Idle      not in Offboard: send nothing (the main loop streams zero setpoints so the pilot can select Offboard)
//   Tracking  target seen: send the controller's command
//   Lost      target unseen for less than lost_coast_s: send the last command, fading to zero
//   Holding   unseen for lost_coast_s up to lost_stop_s: send zero velocity (hover in place)
//   Stopped   the run is over: send nothing ever again, so PX4's offboard-loss failsafe takes over.
//
// Without standby, Stopped follows a lost_stop_s target loss, PX4 leaving Offboard (the pilot took over) or a lost
// link, and is final. With standby, the first two return to Idle instead: the pilot can select Offboard again and the
// node tracks again, as often as wanted. Only a lost link (or the program ending) stops it for good.
// Either way the node never selects Offboard by itself: after returning to Idle it waits until PX4 has been seen out
// of Offboard before it will engage again, so a mode change still in flight cannot re-engage it.
#pragma once

#include <string>

enum class State { Idle, Tracking, Lost, Holding, Stopped };

const char* to_string(State s);

struct SafetyParams {
    double lost_coast_s = 0.5;
    double lost_stop_s = 3.0;
    double first_look_s = 0.0;  // nobody seen yet since engaging: this long in place of lost_stop_s when longer (control/first_look.hpp)
    double find_again_s = 0.0;  // seen before and lost: look for them this long in place of lost_stop_s when longer (the drone hovers and turns)
    bool standby = false;  // return to Idle instead of Stopped when the pilot takes over or the target is lost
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
    // Why the node last left an active state (to Stopped, or to Idle in standby).
    const std::string& reason() const { return reason_; }
    // True after a target-loss drop (the main loop then asks PX4 for Hold, if configured).
    bool dropped_for_target_loss() const { return reason_.rfind("target lost", 0) == 0; }
    // Idle and ready: PX4 has been seen out of Offboard since the last drop.
    bool ready_to_engage() const { return state_ == State::Idle && !wait_for_offboard_off_; }
    int engagements() const { return engagements_; }

private:
    void drop(const std::string& why, bool px4_still_offboard);

    SafetyParams p_;
    State state_ = State::Idle;
    bool wait_for_offboard_off_ = false;
    double lost_since_ = 0.0;
    bool seen_yet_ = false;  // since the last engagement
    int engagements_ = 0;
    std::string reason_;
};
