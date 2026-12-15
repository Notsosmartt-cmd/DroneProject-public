#include "vision/ground_flow.hpp"

#include <algorithm>
#include <cmath>

#include <opencv2/imgproc.hpp>
#include <opencv2/video/tracking.hpp>

GroundFlowOut GroundFlow::update(const cv::Mat& gray, double t, const GfAttitude& att, double height_m,
                                 const std::vector<Box>& people)
{
    GroundFlowOut out;
    const long no = frame_no_++;
    frames_.push_back({no, t, att, height_m});
    while (frames_.size() > 2 && frames_.front().t < t - 3.0 * p_.span_s - 0.5) {
        frames_.pop_front();
    }
    // 1. track every point from the previous frame, forward and back
    if (!prev_.empty() && !pts_.empty()) {
        std::vector<cv::Point2f> a, b, back;
        a.reserve(pts_.size());
        for (const auto& pt : pts_) {
            a.push_back(pt.seen.back().second);
        }
        std::vector<uchar> st, st2;
        std::vector<float> err;
        cv::calcOpticalFlowPyrLK(prev_, gray, a, b, st, err, cv::Size(21, 21), 3);
        cv::calcOpticalFlowPyrLK(gray, prev_, b, back, st2, err, cv::Size(21, 21), 3);
        std::vector<Point> kept;
        kept.reserve(pts_.size());
        for (std::size_t i = 0; i < pts_.size(); ++i) {
            if (st[i] && st2[i] && cv::norm(back[i] - a[i]) < p_.back_check_px && b[i].x >= 0 && b[i].y >= 0 &&
                b[i].x < gray.cols && b[i].y < gray.rows) {
                Point q = std::move(pts_[i]);
                q.seen.emplace_back(no, b[i]);
                while (q.seen.size() > 2 && !frames_.empty() && q.seen.front().first < frames_.front().no) {
                    q.seen.pop_front();
                }
                kept.push_back(std::move(q));
            }
        }
        pts_ = std::move(kept);
    }
    // 2. top up with new corners on the ground part of the picture, away from people and from the points kept
    if (static_cast<int>(pts_.size()) < p_.max_points * 3 / 4) {
        cv::Mat mask(gray.size(), CV_8U, cv::Scalar(0));
        const double horizon = cam_.cy - cam_.f_px * std::tan(cam_.pitch_deg * 3.14159265358979323846 / 180.0);
        const int top = std::clamp(static_cast<int>(horizon + p_.horizon_margin_px), 0, gray.rows - 1);
        mask.rowRange(top, gray.rows).setTo(255);
        for (const auto& bx : people) {
            cv::rectangle(mask, cv::Point(static_cast<int>(bx.x1 - p_.box_margin_px), static_cast<int>(bx.y1 - p_.box_margin_px)),
                          cv::Point(static_cast<int>(bx.x2 + p_.box_margin_px), static_cast<int>(bx.y2 + p_.box_margin_px)),
                          cv::Scalar(0), cv::FILLED);
        }
        for (const auto& pt : pts_) {
            cv::circle(mask, pt.seen.back().second, static_cast<int>(p_.min_distance_px), cv::Scalar(0), cv::FILLED);
        }
        std::vector<cv::Point2f> fresh;
        cv::goodFeaturesToTrack(gray, fresh, p_.max_points - static_cast<int>(pts_.size()), 0.01, p_.min_distance_px, mask);
        for (const auto& f : fresh) {
            Point q;
            q.seen.emplace_back(no, f);
            pts_.push_back(std::move(q));
        }
    }
    prev_ = gray.clone();
    // 3. the reference frame: the newest one at least span_s old
    const Frame* ref = nullptr;
    for (auto it = frames_.rbegin(); it != frames_.rend(); ++it) {
        if (it->t <= t - p_.span_s + 1e-6) {
            ref = &*it;
            break;
        }
    }
    if (!ref || t - ref->t < 0.5 * p_.span_s) {
        return out;
    }
    std::vector<std::array<double, 2>> uv0, uv1;
    for (const auto& pt : pts_) {
        const auto it = std::find_if(pt.seen.begin(), pt.seen.end(), [&](const auto& s) { return s.first == ref->no; });
        if (it == pt.seen.end()) {
            continue;
        }
        uv0.push_back({it->second.x, it->second.y});
        uv1.push_back({pt.seen.back().second.x, pt.seen.back().second.y});
    }
    const GfSolve s = gf_solve_move(uv0, uv1, ref->att, att, ref->height, cam_, p_.min_points);
    if (!s.ok) {
        return out;
    }
    const double dt = t - ref->t;
    out.ok = true;
    out.t = t;
    out.vn = s.move_ned[0] / dt;
    out.ve = s.move_ned[1] / dt;
    out.vd = s.move_ned[2] / dt;
    out.span_s = dt;
    out.points = s.points_used;
    out.rms_px = s.rms_px;
    out.height_m = height_m;
    return out;
}
