// The fast simulator's world: who stands where, the drone, and what the camera's models answer (wiki problem S36).
#pragma once

#include <cstdio>
#include <random>
#include <string>
#include <vector>

#include "drone.hpp"
#include "geometry.hpp"

namespace fast {
struct Answer { bool seen = false; double x1 = 0, y1 = 0, x2 = 0, y2 = 0, sure = 0, p_t = 0, p_n = 0, p_c = 1; bool valid = false; View v; };

class World {
public:
    static World& get();
    void load();                                  // FAST_CASE, FAST_LIB, FAST_SEED, FAST_TRACE
    double sim_time() const;                      // the simulator's clock; the node's starts at start_
    // PX4's side
    struct Pose { double n, e, d, yaw, pitch, roll; };
    Pose pose();
    bool offboard();
    bool in_air();
    void command(double forward, double right, double down, double yaw_rate);
    void let_go();                                // the node gave the drone back
    // the camera's side
    void take_picture();
    const Answer* answers() const { return answer_; }
    struct Shoulders { bool ok = false; double u1 = 0, v1 = 0, u2 = 0, v2 = 0, sure = 0, wide = 0; };
    Shoulders look(int who);
    void check_end();                             // prints the result and ends the program when the flight is over

private:
    struct Track { std::vector<float> r; int n = 0; };       // the recorded flight the start and the autopilot's errors are from
    double rec(double t, int c) const;
    double off(double t, int c) const;            // the autopilot's error at that time: place 0 to 2, speed 3 to 5
    std::vector<float> off_;
    bool no_gps_ = false;                         // FAST_NOGPS: the speed comes from the camera, see load()
    double lost_[2] = {0, 0};                     // and how far the believed place is off by now, m
    Person person(int who, double t) const;
    void advance();
    Lens lens() const;
    void finish(bool following);
    template <class Row> int draw(const std::vector<Row>& rows, const std::vector<std::vector<int>>& by_bin, int& at, const View& v);

    Track rec_;
    double start_ = 25, off_at_ = -1, follow_s_ = 95, t_ = 0, gone_at_ = -1, px_lag_ = 0.010;
    double walk_at_ = -1.0;           // a timed walk: the walk's second at Follow on (S46); below 0: the walk runs on the simulator's clock
    std::vector<double> path_[2];     // n e head down, 0.1 s apart, one lap
    double lap_[2] = {0, 0};
    Wall wall_;
    DroneFit fit_;
    Drone d_;
    bool flying_ = false, perfect_ = false;        // FAST_PERFECT: boxes and shoulders without an error, to see the drone alone
    double want_[4] = {0, 0, 0, 0}, want_t_ = -9;
    Pose past_[8] = {};
    std::vector<Seen> seen_[2];
    std::vector<Look> look_;
    std::vector<std::vector<int>> seen_by_[2], look_by_;
    int at_[2] = {-1, -1}, at_look_ = -1;
    Answer answer_[2];
    double real_not_ = -1.0, real_draw_ = -1.0, real_rest_ = 0.0, real_stay_ = 1.0, real_flicker_ = 0.0;     // FAST_REAL: the shirt's answers as on the real photos
    int tries_ = 80;                  // rows looked at for a new stretch
    unsigned again_ = 90;             // a new stretch at the latest after about this many pictures
    std::mt19937 rng_{1};
    std::FILE* trace_ = nullptr;
    std::vector<float> score_;        // t, distance to the wearer, height, distance to the other; 50 a second
};
} // namespace fast
