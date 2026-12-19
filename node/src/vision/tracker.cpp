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

double overlap_area(const Box& a, const Box& b)
{
    const double w = std::min(a.x2, b.x2) - std::max(a.x1, b.x1);
    const double h = std::min(a.y2, b.y2) - std::max(a.y1, b.y1);
    return w > 0 && h > 0 ? w * h : 0.0;
}
} // namespace

bool Tracker::cut_alike(const Track& tr, const Box& b) const
{
    if (p_.image_h <= 0.0 || tr.cut_top == tr.cut_bottom) {
        return false;
    }
    const bool same = tr.cut_top ? b.y1 <= 4.0 && b.y2 < p_.image_h - 4.0 : b.y2 >= p_.image_h - 4.0 && b.y1 > 4.0;
    const double r = b.w() / std::max(1.0, tr.last_box.w());
    return same && r <= p_.max_height_ratio && r >= 1.0 / p_.max_height_ratio;
}

bool Tracker::head_alike(const Track& tr, const Box& b) const
{
    return same_top(tr.predicted(), b, tr.last_box.w());
}

bool Tracker::same_top(const Box& p, const Box& b, double width)
{
    const double w = std::max(1.0, width), r = b.w() / w;
    // the head's row to 12% of the taller of the two, the middle to a third of the width, the width to a third
    return std::fabs(b.y1 - p.y1) <= 0.12 * std::max(b.h(), p.h()) && std::fabs(b.cx() - p.cx()) <= 0.35 * w && r <= 1.35 && r >= 1.0 / 1.35;
}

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

void Tracker::set_box(Track& tr, const Box& b)
{
    const double h = std::max(1.0, b.h());
    const double pv = (2 * kStdPos * h) * (2 * kStdPos * h);
    const double vv = (10 * kStdVel * h * p_.frame_rate_hz) * (10 * kStdVel * h * p_.frame_rate_hz);
    tr.kx.init(b.cx(), pv, vv);
    tr.ky.init(b.cy(), pv, vv);
    tr.kw.init(b.w(), pv, vv);
    tr.kh.init(b.h(), pv, vv);
}

void Tracker::start_track(const Detection& d, double t)
{
    Track tr;
    tr.id = next_id_++;
    set_box(tr, d.box);
    tr.first_t = tr.last_seen_t = t;
    tr.hits = 1;
    tr.matched = true;
    tr.score = d.score;
    tr.last_box = d.box;
    tr.full_h = d.box.h();
    note_cut(tr, d.box);
    tracks_.push_back(tr);
}

void Tracker::note_cut(Track& tr, const Box& b) const
{
    tr.cut_top = p_.image_h > 0.0 && b.y1 <= 4.0;
    tr.cut_bottom = p_.image_h > 0.0 && b.y2 >= p_.image_h - 4.0;
    if (!tr.cut_top && !tr.cut_bottom) {
        tr.whole_h = b.h();
    }
}

void Tracker::correct(Track& tr, const Detection& d, double t)
{
    note_cut(tr, d.box);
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

    // Cover guard: which tracks have a nearer track's box over theirs, and for how long.
    std::vector<bool> guarded(tracks_.size(), false);
    for (std::size_t i = 0; i < tracks_.size(); ++i) {
        Track& tr = tracks_[i];
        const Box bi = tr.predicted();
        bool cov = false;
        for (std::size_t j = 0; j < tracks_.size() && !cov; ++j) {
            const Track& other = tracks_[j];
            if (j == i || (other.lost && t - other.last_seen_t > 0.5)) {
                continue;  // a track that has had no box for a while covers nobody
            }
            const Box bj = other.predicted();
            cov = bj.y2 > bi.y2 && overlap_area(bi, bj) >= p_.cover_share * std::max(1.0, bi.w() * bi.h());
        }
        if (cov) {
            if (!tr.covered) {
                tr.cover_t0 = t;
            }
        } else {
            tr.cover_t0 = -1;
            tr.full_h = tr.kh.x;
        }
        tr.covered = cov;
        guarded[i] = cov && p_.cover_guard_s > 0 && t - tr.cover_t0 <= p_.cover_guard_s;
    }
    // A box that is only the part of a covered person still showing: much shorter than the track was, and mostly
    // inside the track's box.
    std::vector<bool> det_part(dets.size(), false);
    const auto is_part = [&](int ti, int di) {
        if (!guarded[ti] || dets[di].box.h() >= p_.cover_min_height * tracks_[ti].full_h) {
            return false;
        }
        const Box& d = dets[di].box;
        if (overlap_area(tracks_[ti].predicted(), d) >= 0.5 * std::max(1.0, d.w() * d.h())) {
            det_part[di] = true;
        }
        return true;
    };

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
            if (is_part(ti, di)) {
                continue;
            }
            // A lost track may also take a box where it was last seen (it may have stopped behind something).
            const double v = std::max(iou(pb, dets[di].box), tr.lost ? iou(tr.last_box, dets[di].box) : 0.0);
            // Both cut by the same edge of the picture: how much of them shows says nothing, their widths do.
            const double hs = cut_alike(tr, dets[di].box) ? 1.0 : height_similarity(dets[di].box.h(), pb.h());
            if (v >= p_.match_iou && hs >= min_hs) {
                pairs.emplace_back(v * hs, ti, di);
            } else if (tr.lost) {
                const double since = t - tr.last_seen_t;
                // Last seen cut by one edge of the picture: the whole height from before, and the edge that still showed.
                const bool cut = tr.whole_h > 0.0 && tr.cut_top != tr.cut_bottom;
                const double ph = cut ? std::max(tr.whole_h, pb.h()) : pb.h();
                const Box& db = dets[di].box;
                const double dy = !cut ? db.cy() - pb.cy() : tr.cut_top ? db.y2 - pb.y2 : db.y1 - pb.y1;
                const double gate = (p_.regain_gate_h + p_.regain_gate_h_per_s * since) * ph;
                const double d = std::hypot(db.cx() - pb.cx(), dy);
                const double ratio = cut_alike(tr, db) ? 1.0 : db.h() / std::max(1.0, ph);
                if (d < gate && ratio < p_.max_height_ratio && ratio > 1.0 / p_.max_height_ratio) {
                    pairs.emplace_back(0.01 * (1.0 - d / gate), ti, di);
                }
            }
        }
    }
    if (p_.same_head) {
        // a box of their height that begins elsewhere, and one with their head: the latter (pass 1c takes it, when it is the only one)
        std::vector<std::pair<int, int>> heads;
        for (int ti = 0; ti < static_cast<int>(tracks_.size()); ++ti) {
            for (int di : high) {
                if (!tracks_[ti].covered && t - tracks_[ti].last_seen_t <= p_.same_head_s && head_alike(tracks_[ti], dets[di].box)) {
                    heads.emplace_back(ti, di);
                }
            }
        }
        const auto headed = [&](int ti, int di) { return std::find(heads.begin(), heads.end(), std::make_pair(ti, di)) != heads.end(); };
        pairs.erase(std::remove_if(pairs.begin(), pairs.end(),
                                   [&](const auto& q) {
                                       const int ti = std::get<1>(q), di = std::get<2>(q);
                                       int mine = 0, rivals = 0, its = -1;
                                       for (const auto& [a, b] : heads) {
                                           if (a == ti) {
                                               ++mine;
                                               its = b;
                                           }
                                       }
                                       for (const auto& [a, b] : heads) {
                                           rivals += b == its && a != ti;
                                       }
                                       return mine == 1 && rivals == 0 && !headed(ti, di);
                                   }),
                    pairs.end());
    }
    std::sort(pairs.begin(), pairs.end(), [](const auto& a, const auto& b) { return std::get<0>(a) > std::get<0>(b); });
    for (const auto& [s, ti, di] : pairs) {
        if (trk_used[ti] || det_used[di]) {
            continue;
        }
        trk_used[ti] = det_used[di] = true;
        correct(tracks_[ti], dets[di], t);
    }

    // Pass 1b: a track that had a box until now and overlaps none, and a free box close by: the same person, if there is
    // one such box for the track and one such track for the box (two people side by side are left to start afresh).
    if (p_.first_miss_gate_h > 0.0) {
        std::vector<std::pair<int, int>> near;
        for (int ti = 0; ti < static_cast<int>(tracks_.size()); ++ti) {
            if (trk_used[ti] || tracks_[ti].lost) {
                continue;
            }
            const Box pb = tracks_[ti].predicted();
            for (int di : high) {
                if (det_used[di] || is_part(ti, di)) {
                    continue;
                }
                const Box& d = dets[di].box;
                const Track& tr = tracks_[ti];
                const bool alike = cut_alike(tr, d);
                const double ph = alike ? std::max(pb.h(), tr.whole_h) : pb.h();
                const double dy = !alike ? d.cy() - pb.cy() : tr.cut_top ? d.y2 - pb.y2 : d.y1 - pb.y1;
                const double ratio = alike ? 1.0 : d.h() / std::max(1.0, ph);
                if (std::hypot(d.cx() - pb.cx(), dy) <= p_.first_miss_gate_h * ph &&
                    ratio <= p_.first_miss_height_ratio && ratio >= 1.0 / p_.first_miss_height_ratio) {
                    near.emplace_back(ti, di);
                }
            }
        }
        for (const auto& [ti, di] : near) {
            const auto same = [&, a = ti, b = di](const auto& q) { return q.first == a || q.second == b; };
            if (std::count_if(near.begin(), near.end(), same) == 1) {
                trk_used[ti] = det_used[di] = true;
                correct(tracks_[ti], dets[di], t);
            }
        }
    }

    // Pass 1c (same_head): the head where it was, the legs gone behind something or come out from behind it. Only when nobody else could be
    // meant: one such box for the track, one such track for the box, and no nearer person over them.
    if (p_.same_head) {
        std::vector<std::pair<int, int>> near;
        for (int ti = 0; ti < static_cast<int>(tracks_.size()); ++ti) {
            if (trk_used[ti] || tracks_[ti].covered || t - tracks_[ti].last_seen_t > p_.same_head_s) {
                continue;
            }
            for (int di : high) {
                if (!det_used[di] && head_alike(tracks_[ti], dets[di].box)) {
                    near.emplace_back(ti, di);
                }
            }
        }
        for (const auto& [ti, di] : near) {
            const auto same = [&, a = ti, b = di](const auto& q) { return q.first == a || q.second == b; };
            if (std::count_if(near.begin(), near.end(), same) == 1) {
                trk_used[ti] = det_used[di] = true;
                correct(tracks_[ti], dets[di], t);
                set_box(tracks_[ti], dets[di].box);      // afresh: the jump of the box's middle is no movement of theirs
            }
        }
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
            if (is_part(ti, di)) {
                continue;
            }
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

    // New tracks from confident detections left over, unless they sit on top of a matched track (a duplicate box) or
    // are the showing part of a covered person (cover guard).
    for (int di : high) {
        if (det_used[di] || det_part[di] || dets[di].score < p_.new_track_score) {
            continue;
        }
        bool dup = false;
        for (const auto& tr : tracks_) {
            if (tr.matched && (iou(tr.last_box, dets[di].box) > 0.7 || (p_.same_head && same_top(tr.last_box, dets[di].box, tr.last_box.w())))) {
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
