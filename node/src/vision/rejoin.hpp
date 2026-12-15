// Taking the locked person back after a crossing (problem L15). When somebody crosses in front, the tracker can give the
// person behind a new number; far off the shirt checks then answer "can't tell" for seconds on end and the lock waits on the
// old, empty number until it runs out, with the person in plain view.
//
// The new number is the old person when all of this holds:
//   - the locked number has had no box for at least a moment and at most window_s;
//   - the new number appeared after that, nearly where the old one was last (or was going), and at its size;
//   - everybody else who was about when the old one was lost is still in view and has been found not to be the target. Nobody
//     is unaccounted for, so the new number cannot be the one who crossed;
//   - it is the only such one, and nothing has spoken against it for settle_s.
#pragma once

#include <algorithm>
#include <cmath>
#include <iterator>
#include <map>
#include <vector>

#include "vision/types.hpp"

struct RejoinParams {
    double window_s = 0.0;       // 0 = off
    double settle_s = 0.4;
    double near_heights = 0.5;   // centres apart, in heights of the lost box
    double height_ratio = 0.75;  // the smaller height over the larger, at least
    double rejected = -3.0;      // evidence at or below this: not the target
    double about_s = 1.0;        // others seen this long before the loss count as about
};

struct RejoinTrack {
    int id = -1;
    Box box;                     // this frame's box
    Box going;                   // where the tracker expects it (for one without a box)
    bool matched = false;
    double evidence = 0.0;
};

class Rejoin {
public:
    explicit Rejoin(const RejoinParams& p = RejoinParams{}) : p_(p) {}

    // Once a frame. The number the lock should pass to, or -1.
    int update(double t, int locked_id, const std::vector<RejoinTrack>& tracks)
    {
        if (p_.window_s <= 0.0) {
            return -1;
        }
        const RejoinTrack* lost = nullptr;
        for (const auto& tr : tracks) {
            if (tr.matched) {
                auto& s = seen_[tr.id];
                if (s.first < 0.0) {
                    s.first = t;
                }
                s.last = t;
                s.box = tr.box;
            }
            if (tr.id == locked_id && !tr.matched) {
                lost = &tr;
            }
        }
        for (auto it = seen_.begin(); it != seen_.end();) {
            it = t - it->second.last > p_.window_s + p_.about_s + 1.0 ? seen_.erase(it) : std::next(it);
        }
        const auto was = seen_.find(locked_id);
        if (locked_id < 0 || !lost || was == seen_.end() || t - was->second.last > p_.window_s) {
            return -1;
        }
        const double lost_at = was->second.last;
        const Box& old = was->second.box;
        int found = -1;
        for (const auto& [id, s] : seen_) {
            if (id == locked_id || s.first > lost_at) {
                continue;
            }
            if (lost_at - s.last <= p_.about_s) {            // about when the person was lost: where are they now?
                const RejoinTrack* now = nullptr;
                for (const auto& tr : tracks) {
                    if (tr.id == id && tr.matched) {
                        now = &tr;
                    }
                }
                if (!now || now->evidence > p_.rejected) {
                    return -1;
                }
            }
        }
        for (const auto& tr : tracks) {
            if (!tr.matched || tr.id == locked_id || tr.evidence <= p_.rejected) {
                continue;
            }
            const auto& s = seen_[tr.id];
            const double h = old.h(), ratio = std::min(tr.box.h(), h) / std::max(1.0, std::max(tr.box.h(), h));
            const double d = std::min(std::hypot(tr.box.cx() - old.cx(), tr.box.cy() - old.cy()),
                                      std::hypot(tr.box.cx() - lost->going.cx(), tr.box.cy() - lost->going.cy()));
            if (s.first <= lost_at || ratio < p_.height_ratio || d > p_.near_heights * h || tr.evidence < -0.5) {
                return -1;                                   // somebody in view is neither the lost person nor ruled out
            }
            if (found >= 0) {
                return -1;
            }
            found = t - s.first >= p_.settle_s ? tr.id : -2;
        }
        return found == -2 ? -1 : found;
    }

private:
    struct Seen {
        double first = -1.0, last = -1.0;
        Box box;
    };
    RejoinParams p_;
    std::map<int, Seen> seen_;
};
