#include "vision/lock.hpp"

#include <algorithm>
#include <cmath>

double LockManager::frame_evidence(const IdScores& s, double clip)
{
    const double eps = 1e-6;
    const double llr = std::log(std::max(s.p_target, eps) / std::max(s.p_not, eps));
    return (1.0 - s.p_cant) * std::clamp(llr, -clip, clip);
}

void LockManager::add_evidence(int track_id, const IdScores& s, double t)
{
    if (!s.valid) {
        return;
    }
    Entry& en = scores_[track_id];
    if (en.t >= 0) {
        const double dt = std::max(0.0, t - en.t);
        en.e *= std::pow(0.5, dt / p_.half_life_s);
    }
    const double weight = en.t >= 0 ? std::clamp((t - en.t) * p_.ref_rate_hz, 1.0, p_.max_weight) : 1.0;
    en.e = std::clamp(en.e + weight * frame_evidence(s, p_.clip), -p_.cap, p_.cap);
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
            locked_id_ = -1;
        }
        scores_.erase(id);
    }
}

void LockManager::decide(const std::vector<int>& alive, double, const std::vector<int>* matched)
{
    int replacing = -1;  // a locked track with no box now, which another track may replace
    if (locked_id_ >= 0) {
        if (std::find(alive.begin(), alive.end(), locked_id_) == alive.end()) {
            event_ = "drop " + std::to_string(locked_id_) + " track lost";
            locked_id_ = -1;
        } else if (evidence(locked_id_) <= p_.drop_at) {
            event_ = "drop " + std::to_string(locked_id_) + " not target";
            locked_id_ = -1;
        } else if (matched && std::find(matched->begin(), matched->end(), locked_id_) == matched->end()) {
            replacing = locked_id_;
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
        ++locks_;
        event_ = (event_.empty() ? "" : event_ + "; ") + "lock " + std::to_string(best) +
                 (replacing >= 0 ? " (replaces empty " + std::to_string(replacing) + ")" : "");
    }
}

std::string LockManager::take_event()
{
    std::string e;
    e.swap(event_);
    return e;
}
