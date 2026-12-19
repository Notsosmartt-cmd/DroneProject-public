// Lock and remember (SIM_PLAN phase 6 step 6, decided 2026-12-04). The tracker keeps *who*; a per-track evidence
// score keeps *how sure*:
//   E = E * d + w * (1 - p_cant) * clip(ln(p_target / p_not), -clip_neg, +clip),   d = 0.5^(dt / half_life)
// w is a per-frame weight (default) or, with per_second, the seconds since the track's last answer x rate_hz.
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
    // Per-second evidence (config evidence_mode = per_second; proposed 2026-12-08, not the default): a frame's evidence
    // is weighted by the seconds since the track's last answer times rate_hz, so the score moves at the same speed in
    // seconds at any frame rate, and a frame's log-odds is clipped to +clip / -clip_neg. Chosen by replaying 26 saved
    // video-test runs (tools/audit/lock_search.py): rate 4, cap 20, clip +3 / -1.5, drop at -6 held the lock through
    // every back view of 15 v3.1 model runs with no wrong lock, where the per-frame rule failed all 15. Cost: a lock
    // needs about 4.3 s of steady clear "not target" to drop (per-frame: about 0.1-0.4 s).
    bool per_second = false;
    double rate_hz = 4.0;
    double clip_neg = 3.0;  // used in both modes; the per-frame default keeps it equal to clip
    // L2 (2026-12-10, config evidence_drop_floor): a track dropped for "not target" keeps its evidence at drop_at at the
    // lowest, so its first clear "target" answers lock it again (it sank to -10 to -12 and took 1.5-2.1 s, finding 79)
    bool drop_floor = false;
    // A locked track without a box may be replaced by another track only once it has had no box for this long (problem
    // L13, 2026-12-11): a look-alike crossing close in front hid the wearer for a moment and, misread as the target for
    // a second, took the lock at once. A walk-in re-detection under a new track number still takes over after this
    // wait. 0 = at once (the old behaviour).
    double takeover_min_empty_s = 0.0;
    // The track that replaces an empty one must have a box itself in this picture (problem L17, 2026-12-16): two tracks that
    // had both lost their person handed the lock back and forth in every picture.
    bool takeover_seen_only = false;
    // adopt(): so much of the old track's evidence goes with the wearer to the new one. 0: none, and a few seconds of "can't tell" from
    // behind a wall dropped them in plain view (low12 flights 7 and 8). In 835 flights all 216 taken by place were the wearer; a clear
    // stranger taken at 12 is let go after 3 s instead of 1 (finding 245). Config find_by_place_trust.
    double adopt_trust_max = 0.0;
    // After a doubt (a crossing, a range jump, a track regained after a gap), "target" answers count at most this much
    // a second for doubt_window_s, instead of clip (problem L13, 2026-12-11: a doubted track on the print look-alike,
    // answered "target" on some frames among the "not target" ones, hovered above the drop for 7 s). The wearer's own
    // steady "target" answers still lift it back, more slowly. 0 = clip throughout.
    double doubt_clip_pos = 0.0;
    double doubt_window_s = 3.0;
};

class LockManager {
public:
    explicit LockManager(const LockParams& p = LockParams{}) : p_(p) {}

    // Add one identity answer for a track at time t (seconds). Invalid answers are ignored.
    void add_evidence(int track_id, const IdScores& s, double t, double against = 1.0);   // against: what an answer against them counts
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
    // The track last dropped for "not target", while it lives (-1: none); cleared by a new lock.
    int last_dropped() const { return last_dropped_; }
    int locks() const { return locks_; }
    // Something outside the identity check says this track is probably no longer the target (slow follow: its range
    // jumped further than a walking person can move, as when the track slid onto someone passing behind): its evidence
    // falls to 0 at most, so the next clear "not target" answers drop it. The lock itself stays until then.
    void doubt(int track_id);
    // The locked track's box overlapped another person's and has now come apart (config crossing_doubt, proposed
    // 2026-12-08, off by default): the tracker may have swapped the two, so neither keeps its earned score. The locked
    // track falls to the doubt level at most (as doubt()), the other rises to it at least, so a few clear answers
    // decide again which one is the target. Found in Gazebo: with per-second evidence at its cap a swap at a crossing
    // took 5-6 s of "not target" answers to drop (audit finding 52).
    void crossing(int locked_track, int other_track);

    // The locked person has been found again under another number by where they are (rejoin.hpp, problem L15). Their score
    // comes with them, up to the lock-on level only, so their own answers soon decide.
    void pass_to(int track_id);
    // Nobody is locked, or the locked track has no box, and this one is taken for the wearer by place (control/find_again.hpp). It starts
    // with little credit: about a second of clear "not target" lets go again.
    void adopt(int track_id);
    // This track was the wearer until they went on under another number: with no box it is their own ghost, not a person near them.
    bool was_wearer(int track_id) const { return was_wearer_.count(track_id) > 0; }

    // Exposed for the unit tests.
    static double frame_evidence(const IdScores& s, double clip);
    static double frame_evidence(const IdScores& s, double clip, double clip_neg);

private:
    struct Entry {
        double e = 0.0;
        double t = -1.0;  // time of the last update
        bool doubt_pending = false;   // doubted since the last answer: its doubt window starts with the next answer
        double doubt_until = -1.0;
    };
    LockParams p_;
    std::map<int, Entry> scores_;
    std::map<int, bool> dropped_;   // tracks dropped for "not target" (drop_floor)
    int locked_id_ = -1;
    double empty_since_ = -1.0;  // when the locked track last lost its box (takeover_min_empty_s)
    int locks_ = 0;
    int last_dropped_ = -1;
    std::map<int, bool> was_wearer_;
    double lost_trust_ = 0.0;   // of a locked track that ended, until the next lock; 0 after one dropped for "not target"
    std::string event_;
};
