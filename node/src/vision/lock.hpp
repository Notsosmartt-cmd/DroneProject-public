// Lock and remember (SIM_PLAN phase 6 step 6, decided 2026-12-04). The tracker keeps *who*; a per-track evidence
// score keeps *how sure*:
//   E = E * d + (1 - p_cant) * clip(ln(p_target / p_not), -clip, +clip),   d = 0.5^(dt / half_life)
// "Can't tell" frames leave E almost unchanged; the clip stops one frame from deciding alone; E is kept within
// +-cap so the same few clear frames decide at any frame rate.
//   Lock on:   not locked, a track's E reaches lock_on and no other track is above rival_max.
//   Keep:      the locked track is followed whatever its score while it is alive (long stretches of "can't tell",
//              such as the target's plain back, included).
//   Drop:      E falls to drop_at (repeated clear "not target") or the tracker removes the track (lost too long).
// After a drop, re-locking needs the lock-on rule again; a new track starts at 0.
#pragma once

#include <map>
#include <string>
#include <vector>

#include "vision/types.hpp"

struct LockParams {
    double half_life_s = 20.0;
    double clip = 3.0;
    double lock_on = 4.0;
    double rival_max = 2.0;
    double drop_at = -3.0;
    // A frame's evidence counts more when frames are far apart, so lock-on and drop take about the same time at any
    // frame rate (found 2026-12-06: at 7.7 frames a second a wrong lock took about 1 s to drop, against 0.2 s at 30):
    // weight = frame gap x ref_rate_hz, kept between 1 and max_weight (1 at 30 frames a second and above).
    double ref_rate_hz = 30.0;
    double max_weight = 2.0;
    double cap = 8.0;  // E stays within +-cap: at 30 frames a second it would otherwise grow to hundreds (found in
                       // simulation 2026-12-05) and a lock that picked up the wrong person would take seconds to drop
};

class LockManager {
public:
    explicit LockManager(const LockParams& p = LockParams{}) : p_(p) {}

    // Add one identity answer for a track at time t (seconds). Invalid answers are ignored.
    void add_evidence(int track_id, const IdScores& s, double t);
    // Forget tracks the tracker removed; drop the lock if its track is among them.
    void tracks_removed(const std::vector<int>& ids, double t);
    // Decide lock-on and drops after the frame's evidence. alive: ids of the tracks that still exist.
    // matched (optional): ids of the tracks that got a box this frame. With it, a lock on a track that has no box now
    // passes to another track that has earned the lock-on score on its own (a person the tracker lost and found again
    // under a new number must not leave the node waiting on the old, empty track until it times out).
    void decide(const std::vector<int>& alive, double t, const std::vector<int>* matched = nullptr);

    bool locked() const { return locked_id_ >= 0; }
    int locked_id() const { return locked_id_; }
    double evidence(int track_id) const;
    // The latest lock event ("lock 3", "drop 3 not target", "drop 3 track lost"), cleared by take_event().
    std::string take_event();
    int locks() const { return locks_; }

    // Exposed for the unit tests.
    static double frame_evidence(const IdScores& s, double clip);

private:
    struct Entry {
        double e = 0.0;
        double t = -1.0;  // time of the last update
    };
    LockParams p_;
    std::map<int, Entry> scores_;
    int locked_id_ = -1;
    int locks_ = 0;
    std::string event_;
};
