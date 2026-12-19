// ByteTrack-style person tracker (SIM_PLAN phase 6 step 4): keeps *who* from frame to frame.
//
// Each track has a constant-velocity Kalman filter on its box (centre x, centre y, width, height). Per frame:
//   1. predict every track to the frame's time;
//   2. match confident detections (score >= high) to all tracks, live and lost, by box overlap; a lost track may
//      also take back a box that appears near where its filter predicts it (within a gate that widens with the time
//      it has been lost, and with a similar height), so a person who walked behind something keeps their number;
//   3. match the weak detections (low..high) to the tracks left over, live or lost under weak_regain_s, by overlap
//      only (ByteTrack's second pass, extended to recently lost tracks);
//   4. live tracks left without a box become lost; lost tracks older than keep_lost_s are removed;
//   5. confident detections left over start new tracks.
// Cover guard (2026-12-10, problem L10): while a nearer person's box (feet lower in the picture) lies over a track's
// box, a box much shorter than the track was before the cover is the part of the person still showing, not the
// person. Such a box is not matched and starts no track: the track waits where it was, at its full size, and takes
// the whole box back when the other person has passed. Without it the track followed the shrinking part, drifted off
// with the speed that gave it, and could not take the full box back (too tall for it), so the person came out of a
// crossing under a new number.
// Pure C++ (no OpenCV), unit-tested in tests/test_main.cpp.
#pragma once

#include <vector>

#include "vision/types.hpp"

struct TrackerParams {
    double high_score = 0.5;      // first-pass detections
    double low_score = 0.1;       // second-pass detections (low..high)
    double new_track_score = 0.6; // a new track needs at least this
    double match_iou = 0.2;       // first pass
    double low_match_iou = 0.4;   // second pass
    double weak_regain_s = 3.0;   // a lost track may take back a weak box this long (second pass)
    double keep_lost_s = 3.0;     // the node's lost_stop_s: a hidden person keeps their track this long
    double regain_gate_h = 0.6;   // lost-track gate, in predicted box heights ...
    double regain_gate_h_per_s = 0.6;  // ... plus this per second lost
    // A track that finds no overlapping box this frame may take the one free box this near it (in predicted box heights)
    // and of about its height, before that box starts a track of its own. Without it one sideways jump of a narrow box,
    // or a wrong turn correction when PX4's heading jumps, gave the wearer a new number at the start of a follow and the
    // lock stayed on the empty one (finding 145). 0 = off.
    double first_miss_gate_h = 0.0;
    double first_miss_height_ratio = 1.35;
    // The same person when the head stays and the rest changes: a wall they step behind takes two thirds of the box from one picture to the
    // next, and gives them back when they come out. Each time the box was too short (too tall) for their track and got a number of its own,
    // and the lock stayed on the empty one (low20 flights 3 and 5, 2026-12-19, problem L19). With this on, a track that has had a box within
    // same_head_s and finds none of its height takes the one free box with its head row, middle and width, whatever its height. false = off.
    // In the very picture the wall comes in the detector may give them twice, whole and the part over the wall, or the part and a box that begins
    // at their chest: the one with their head is theirs, and the second one with the same head is nobody new (low25 and low27 flight 2).
    bool same_head = false;
    double same_head_s = 0.5;
    // The picture's height, px; 0 = off. A person cut by its top or bottom edge has no height to compare: a lost track that
    // was last seen cut is matched by its last whole height and by the edge that was still in the picture. The nose dips as
    // the drone sets off, half of a far person leaves the top, and the whole one coming back was twice the height of the
    // remembered half and got a new number (rounds turnreg and turnreg2, 2026-12-12).
    double image_h = 0.0;
    double max_height_ratio = 1.6;     // regain only a box of similar height (ratio and its inverse)
    double frame_rate_hz = 30.0;  // scales the filter's process noise
    // Cover guard: a track is covered while a nearer track's box overlaps at least cover_share of its own box.
    double cover_share = 0.2;
    double cover_min_height = 0.85;  // while covered, a box under this share of the track's height before the cover is a part
    double cover_guard_s = 2.0;      // the guard holds this long from the start of a cover (0: off); a crossing takes about 1 s
};

struct Kalman1D {
    double x = 0, v = 0;
    double p00 = 1, p01 = 0, p11 = 1;
    void init(double z, double pos_var, double vel_var)
    {
        x = z;
        v = 0;
        p00 = pos_var;
        p01 = 0;
        p11 = vel_var;
    }
    void predict(double dt, double q_pos, double q_vel);
    void update(double z, double r);
};

struct Track {
    int id = 0;
    bool lost = false;            // no box in the latest frame
    bool matched = false;         // got a box in the latest frame
    int hits = 0;
    double first_t = 0, last_seen_t = 0;
    double score = 0;             // detector confidence of the last box
    Box last_box;                 // the last detection matched to it
    bool covered = false;         // a nearer track's box lies over this one's (cover guard)
    double cover_t0 = -1;         // when the cover began
    double full_h = 0;            // the track's height when last uncovered
    double whole_h = 0.0;       // height of the last box not cut by the top or bottom of the picture
    bool cut_top = false, cut_bottom = false;  // the last box was
    Kalman1D kx, ky, kw, kh;
    Box predicted() const { return Box::from_centre(kx.x, ky.x, kw.x, kh.x); }
};

class Tracker {
public:
    explicit Tracker(const TrackerParams& p = TrackerParams{}) : p_(p) {}
    // One frame's detections at time t (seconds, any monotonic clock). Returns the tracks after the update.
    const std::vector<Track>& update(const std::vector<Detection>& dets, double t);
    const std::vector<Track>& tracks() const { return tracks_; }
    // Track ids removed by the latest update (lost too long).
    const std::vector<int>& removed() const { return removed_; }
    const Track* find(int id) const;
    void reset();
    // Move every track by (dx, dy) pixels before the next update: the picture's own motion when the camera turned or
    // tipped since the last frame (the drone's yaw and pitch from PX4). Without it a quad braking or speeding up tips
    // a forward camera enough to throw a small, distant person outside the overlap gate (slow follow, 2026-12-08).
    void shift(double dx, double dy);

private:
    void start_track(const Detection& d, double t);
    void correct(Track& tr, const Detection& d, double t);
    void note_cut(Track& tr, const Box& b) const;
    bool head_alike(const Track& tr, const Box& b) const;
    static bool same_top(const Box& a, const Box& b, double width);
    void set_box(Track& tr, const Box& b);
    // The track was last seen cut by the top (or bottom) of the picture and so is this box, of about the same width.
    bool cut_alike(const Track& tr, const Box& b) const;

    TrackerParams p_;
    std::vector<Track> tracks_;
    std::vector<int> removed_;
    int next_id_ = 1;
    double last_t_ = -1;
};
