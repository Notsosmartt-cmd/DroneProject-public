#include "vision/tracker.hpp"

#include <algorithm>
#include <cmath>
#include <tuple>

void Kalman1D::predict(double dt, double q_pos, double q_vel)
{
    // x' = x + v dt; P' = F P F^T + Q
    x += v * dt;
    const double n00 = p00 + 2 * dt * p01 + dt * dt * p11 + q_pos;
    const double n01 = p01 + dt * p11;
    const double n11 = p11 + q_vel;
    p00 = n00;
    p01 = n01;
    p11 = n11;
}

void Kalman1D::update(double z, double r)
{
    const double s = p00 + r;
    const double k0 = p00 / s, k1 = p01 / s;
    const double y = z - x;
    x += k0 * y;
    v += k1 * y;
    const double n00 = (1 - k0) * p00;
    const double n01 = (1 - k0) * p01;
    const double n11 = p11 - k1 * p01;
    p00 = n00;
    p01 = n01;
    p11 = n11;
}

namespace {
// (smaller / larger)^2 of two heights: 1 when equal.
double height_similarity(double a, double b)
{
    const double lo = std::min(a, b), hi = std::max(a, b);
    return hi > 0 ? (lo / hi) * (lo / hi) : 0.0;
}
// ByteTrack's noise weights (per frame at the camera rate), relative to the box height.
constexpr double kStdPos = 1.0 / 20.0;
constexpr double kStdVel = 1.0 / 160.0;
constexpr double kStdMeas = 1.0 / 20.0;
} // namespace

void Tracker::reset()
{
    tracks_.clear();
    removed_.clear();
    last_t_ = -1;
}

void Tracker::shift(double dx, double dy)
{
    for (auto& tr : tracks_) {
        tr.kx.x += dx;
        tr.ky.x += dy;
        tr.last_box.x1 += dx;
        tr.last_box.x2 += dx;
        tr.last_box.y1 += dy;
        tr.last_box.y2 += dy;
    }
}

const Track* Tracker::find(int id) const
{
    for (const auto& t : tracks_) {
        if (t.id == id) {
            return &t;
        }
    }
    return nullptr;
}

void Tracker::start_track(const Detection& d, double t)
{
    Track tr;
    tr.id = next_id_++;
    const double h = std::max(1.0, d.box.h());
    const double pv = (2 * kStdPos * h) * (2 * kStdPos * h);
    const double vv = (10 * kStdVel * h * p_.frame_rate_hz) * (10 * kStdVel * h * p_.frame_rate_hz);
    tr.kx.init(d.box.cx(), pv, vv);
    tr.ky.init(d.box.cy(), pv, vv);
    tr.kw.init(d.box.w(), pv, vv);
    tr.kh.init(d.box.h(), pv, vv);
    tr.first_t = tr.last_seen_t = t;
    tr.hits = 1;
    tr.matched = true;
    tr.score = d.score;
    tr.last_box = d.box;
    tracks_.push_back(tr);
}

void Tracker::correct(Track& tr, const Detection& d, double t)
{
    const double h = std::max(1.0, tr.kh.x);
    const double r = (kStdMeas * h) * (kStdMeas * h);
    tr.kx.update(d.box.cx(), r);
    tr.ky.update(d.box.cy(), r);
    tr.kw.update(d.box.w(), r);
    tr.kh.update(d.box.h(), r);
    tr.kw.v = tr.kh.v = 0.0;
    tr.lost = false;
    tr.matched = true;
    tr.hits++;
    tr.last_seen_t = t;
    tr.score = d.score;
    tr.last_box = d.box;
}

const std::vector<Track>& Tracker::update(const std::vector<Detection>& dets, double t)
{
    removed_.clear();
    const double dt = last_t_ < 0 ? 0.0 : std::max(0.0, t - last_t_);
    last_t_ = t;
    const double frames = dt * p_.frame_rate_hz;  // process noise grows with the frames elapsed
    for (auto& tr : tracks_) {
        tr.matched = false;
        const double h = std::max(1.0, tr.kh.x);
        const double qp = (kStdPos * h) * (kStdPos * h) * frames;
        const double qv = (kStdVel * h * p_.frame_rate_hz) * (kStdVel * h * p_.frame_rate_hz) * frames;
        tr.kx.predict(dt, qp, qv);
        tr.ky.predict(dt, qp, qv);
        // Box size: a random walk, never extrapolated (one partial box once sent a predicted box shrinking to
        // nothing in simulation, 2026-12-05).
        tr.kw.predict(0.0, qp, 0.0);
        tr.kh.predict(0.0, qp, 0.0);
    }

    std::vector<int> high, low;
    for (int i = 0; i < static_cast<int>(dets.size()); ++i) {
        if (dets[i].score >= p_.high_score) {
            high.push_back(i);
        } else if (dets[i].score >= p_.low_score) {
            low.push_back(i);
        }
    }
    std::vector<bool> det_used(dets.size(), false);
    std::vector<bool> trk_used(tracks_.size(), false);
    // Overlap is weighted by how alike the heights are, and very different heights never match: when a nearer person
    // walks in front of a farther one, the box left is the nearer person's, and it must stay with their track.
    const double min_hs = 1.0 / (p_.max_height_ratio * p_.max_height_ratio);

    // Pass 1: confident detections against every track. IoU matches score 0.2-1; a lost track's regain by position
    // scores below 0.01 so it never beats an overlap match.
    std::vector<std::tuple<double, int, int>> pairs;  // score, track index, detection index
    for (int ti = 0; ti < static_cast<int>(tracks_.size()); ++ti) {
        const Track& tr = tracks_[ti];
        const Box pb = tr.predicted();
        for (int di : high) {
            // A lost track may also take a box where it was last seen (it may have stopped behind something).
            const double v = std::max(iou(pb, dets[di].box), tr.lost ? iou(tr.last_box, dets[di].box) : 0.0);
            const double hs = height_similarity(dets[di].box.h(), pb.h());
            if (v >= p_.match_iou && hs >= min_hs) {
                pairs.emplace_back(v * hs, ti, di);
            } else if (tr.lost) {
                const double since = t - tr.last_seen_t;
                const double gate = (p_.regain_gate_h + p_.regain_gate_h_per_s * since) * pb.h();
                const double d = std::hypot(dets[di].box.cx() - pb.cx(), dets[di].box.cy() - pb.cy());
                const double ratio = dets[di].box.h() / std::max(1.0, pb.h());
                if (d < gate && ratio < p_.max_height_ratio && ratio > 1.0 / p_.max_height_ratio) {
                    pairs.emplace_back(0.01 * (1.0 - d / gate), ti, di);
                }
            }
        }
    }
    std::sort(pairs.begin(), pairs.end(), [](const auto& a, const auto& b) { return std::get<0>(a) > std::get<0>(b); });
    for (const auto& [s, ti, di] : pairs) {
        if (trk_used[ti] || det_used[di]) {
            continue;
        }
        trk_used[ti] = det_used[di] = true;
        correct(tracks_[ti], dets[di], t);
    }

    // Pass 2: weak detections against tracks still without a box: live ones, and ones lost for under
    // weak_regain_s (a person half behind something is often found only weakly as they go behind it and come out;
    // in simulation those weak boxes were there for about 1.5 s of each 2-3.6 s gap behind the hiding box, 2026-12-05).
    pairs.clear();
    for (int ti = 0; ti < static_cast<int>(tracks_.size()); ++ti) {
        const Track& tr = tracks_[ti];
        if (trk_used[ti] || (tr.lost && t - tr.last_seen_t > p_.weak_regain_s)) {
            continue;
        }
        const Box pb = tr.predicted();
        for (int di : low) {
            const double v = std::max(iou(pb, dets[di].box), tr.lost ? iou(tr.last_box, dets[di].box) : 0.0);
            const double hs = height_similarity(dets[di].box.h(), pb.h());
            if (v >= p_.low_match_iou && hs >= min_hs) {
                pairs.emplace_back(v * hs, ti, di);
            }
        }
    }
    std::sort(pairs.begin(), pairs.end(), [](const auto& a, const auto& b) { return std::get<0>(a) > std::get<0>(b); });
    for (const auto& [s, ti, di] : pairs) {
        if (trk_used[ti] || det_used[di]) {
            continue;
        }
        trk_used[ti] = det_used[di] = true;
        correct(tracks_[ti], dets[di], t);
    }

    // Tracks without a box become lost; remove those lost too long. A lost track stops moving after one second,
    // so its search area stays centred near where the person was last going, not far beyond.
    for (std::size_t ti = 0; ti < tracks_.size(); ++ti) {
        if (!trk_used[ti]) {
            Track& tr = tracks_[ti];
            tr.lost = true;
            if (t - tr.last_seen_t > 1.0) {
                tr.kx.v = tr.ky.v = tr.kw.v = tr.kh.v = 0.0;
            }
        }
    }
    tracks_.erase(std::remove_if(tracks_.begin(), tracks_.end(),
                                 [&](const Track& tr) {
                                     const bool gone = tr.lost && t - tr.last_seen_t > p_.keep_lost_s;
                                     if (gone) {
                                         removed_.push_back(tr.id);
                                     }
                                     return gone;
                                 }),
                  tracks_.end());

    // New tracks from confident detections left over, unless they sit on top of a matched track (a duplicate box).
    for (int di : high) {
        if (det_used[di] || dets[di].score < p_.new_track_score) {
            continue;
        }
        bool dup = false;
        for (const auto& tr : tracks_) {
            if (tr.matched && iou(tr.last_box, dets[di].box) > 0.7) {
                dup = true;
                break;
            }
        }
        if (!dup) {
            start_track(dets[di], t);
        }
    }
    return tracks_;
}
