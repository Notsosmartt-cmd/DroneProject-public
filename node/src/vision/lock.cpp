#include "vision/lock.hpp"

#include <algorithm>
#include <cmath>

double LockManager::frame_evidence(const IdScores& s, double clip)
{
    return frame_evidence(s, clip, clip);
}

double LockManager::frame_evidence(const IdScores& s, double clip, double clip_neg)
{
    const double eps = 1e-6;
    const double llr = std::log(std::max(s.p_target, eps) / std::max(s.p_not, eps));
    return (1.0 - s.p_cant) * std::clamp(llr, -clip_neg, clip);
}

void LockManager::add_evidence(int track_id, const IdScores& s, double t, double against)
{
    if (!s.valid) {
        return;
    }
    Entry& en = scores_[track_id];
    if (en.t >= 0) {
        const double dt = std::max(0.0, t - en.t);
        en.e *= std::pow(0.5, dt / p_.half_life_s);
    }
    double weight;
    if (p_.per_second) {
        // seconds since the last answer x rate; a track's first answer counts as one frame at the camera rate
        weight = (en.t >= 0 ? std::max(0.0, t - en.t) : 1.0 / p_.ref_rate_hz) * p_.rate_hz;
    } else {
        weight = en.t >= 0 ? std::clamp((t - en.t) * p_.ref_rate_hz, 1.0, p_.max_weight) : 1.0;
    }
    if (en.doubt_pending) {
        en.doubt_until = t + p_.doubt_window_s;
        en.doubt_pending = false;
    }
    const double pos = (p_.doubt_clip_pos > 0.0 && t < en.doubt_until) ? p_.doubt_clip_pos : p_.clip;
    const double said = frame_evidence(s, pos, p_.clip_neg);
    en.e = std::clamp(en.e + weight * (said < 0.0 ? said * against : said), -p_.cap, p_.cap);
    if (p_.drop_floor && dropped_.count(track_id)) {
        en.e = std::max(en.e, p_.drop_at);
    }
    en.t = t;
}

double LockManager::evidence(int track_id) const
{
    const auto it = scores_.find(track_id);
    return it == scores_.end() ? 0.0 : it->second.e;
}

void LockManager::tracks_removed(const std::vector<int>& ids, double)
{
    for (int id : ids) {
        if (id == locked_id_) {
            event_ = "drop " + std::to_string(id) + " track lost";
            lost_trust_ = evidence(id);
            locked_id_ = -1;
        }
        if (id == last_dropped_) {
            last_dropped_ = -1;
        }
        scores_.erase(id);
        dropped_.erase(id);
        was_wearer_.erase(id);
    }
}

void LockManager::decide(const std::vector<int>& alive, double t, const std::vector<int>* matched)
{
    int replacing = -1;  // a locked track with no box now, which another track may replace
    if (locked_id_ >= 0) {
        if (std::find(alive.begin(), alive.end(), locked_id_) == alive.end()) {
            event_ = "drop " + std::to_string(locked_id_) + " track lost";
            locked_id_ = -1;
        } else if (evidence(locked_id_) <= p_.drop_at) {
            event_ = "drop " + std::to_string(locked_id_) + " not target";
            dropped_[locked_id_] = true;
            last_dropped_ = locked_id_;
            locked_id_ = -1;
            lost_trust_ = 0.0;
        } else if (matched && std::find(matched->begin(), matched->end(), locked_id_) == matched->end()) {
            if (empty_since_ < 0.0) {
                empty_since_ = t;
            }
            if (t - empty_since_ >= p_.takeover_min_empty_s) {
                replacing = locked_id_;
            }
        } else {
            empty_since_ = -1.0;
        }
        if (locked_id_ >= 0 && replacing < 0) {
            return;
        }
    }
    int best = -1;
    double best_e = -1e9, second = -1e9;
    for (int id : alive) {
        if (id == replacing) {
            continue;  // the empty track does not count as a rival, nor as a candidate
        }
        if (replacing >= 0 && p_.takeover_seen_only && std::find(matched->begin(), matched->end(), id) == matched->end()) {
            continue;
        }
        const double e = evidence(id);
        if (e > best_e) {
            second = best_e;
            best_e = e;
            best = id;
        } else if (e > second) {
            second = e;
        }
    }
    if (best >= 0 && best_e >= p_.lock_on && second <= p_.rival_max) {
        locked_id_ = best;
        empty_since_ = -1.0;
        last_dropped_ = -1;
        lost_trust_ = 0.0;
        ++locks_;
        event_ = (event_.empty() ? "" : event_ + "; ") + "lock " + std::to_string(best) +
                 (replacing >= 0 ? " (replaces empty " + std::to_string(replacing) + ")" : "");
    }
}

void LockManager::pass_to(int track_id)
{
    if (locked_id_ < 0 || track_id == locked_id_) {
        return;
    }
    Entry& e = scores_[track_id];
    e.e = std::max(e.e, std::min(p_.lock_on, evidence(locked_id_)));
    event_ = (event_.empty() ? "" : event_ + "; ") + "rejoin " + std::to_string(track_id) + " for " + std::to_string(locked_id_);
    was_wearer_[locked_id_] = true;
    was_wearer_.erase(track_id);
    locked_id_ = track_id;
    empty_since_ = -1.0;
}

void LockManager::adopt(int track_id)
{
    if (track_id == locked_id_) {
        return;
    }
    const double trust = locked_id_ >= 0 ? evidence(locked_id_) : lost_trust_;   // before the new track's entry: it may move the others
    Entry& e = scores_[track_id];
    e.e = std::max(e.e, std::clamp(trust, 0.0, std::max(0.0, p_.adopt_trust_max)));
    lost_trust_ = 0.0;
    event_ = (event_.empty() ? "" : event_ + "; ") + "lock " + std::to_string(track_id) + " by place";
    if (locked_id_ >= 0) {
        was_wearer_[locked_id_] = true;
    }
    was_wearer_.erase(track_id);
    locked_id_ = track_id;
    empty_since_ = -1.0;
    last_dropped_ = -1;
    ++locks_;
}

std::string LockManager::take_event()
{
    std::string e;
    e.swap(event_);
    return e;
}

void LockManager::doubt(int track_id)
{
    auto it = scores_.find(track_id);
    // Per-second evidence drops slowly, so a doubt there goes halfway to the drop level: about half a second of
    // clear "not target" answers then drops the lock. Per-frame evidence keeps the earlier behaviour (to 0).
    const double floor = p_.per_second ? 0.5 * p_.drop_at : 0.0;
    if (it != scores_.end() && it->second.e > floor) {
        it->second.e = floor;
        it->second.doubt_pending = true;
        event_ = (event_.empty() ? "" : event_ + "; ") + "doubt " + std::to_string(track_id) + " range jump";
    }
}

void LockManager::crossing(int locked_track, int other_track)
{
    const double floor = p_.per_second ? 0.5 * p_.drop_at : 0.0;
    std::string what;
    auto mine = scores_.find(locked_track);
    if (mine != scores_.end() && mine->second.e > floor) {
        mine->second.e = floor;
        mine->second.doubt_pending = true;
        what = "doubt " + std::to_string(locked_track);
    }
    auto other = scores_.find(other_track);
    if (other != scores_.end() && other->second.e < floor) {
        other->second.e = floor;
        what += (what.empty() ? "" : " and ") + std::string("lift ") + std::to_string(other_track);
    }
    if (!what.empty()) {
        event_ = (event_.empty() ? "" : event_ + "; ") + what + " crossing";
    }
}
