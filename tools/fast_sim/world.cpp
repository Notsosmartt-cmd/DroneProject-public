#define FAST_SIM_ITSELF
#include "prelude.hpp"
#include "world.hpp"

#include <unistd.h>

#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>

namespace fast {
namespace {
constexpr int C = 19;      // extract.DRONE: t n e d vn ve vd tn te td yaw pitch roll tyaw sn se sd syaw offboard
const char* env(const char* k, const char* other = "")
{
    const char* v = std::getenv(k);
    return v ? v : other;
}
double median(std::vector<float> x)
{
    if (x.empty()) {
        return NAN;
    }
    std::nth_element(x.begin(), x.begin() + x.size() / 2, x.end());
    return x[x.size() / 2];
}
} // namespace

World& World::get()
{
    static World w;
    return w;
}

void World::load()
{
    std::ifstream in(env("FAST_CASE"));
    std::string line, key;
    while (std::getline(in, line)) {
        std::istringstream s(line);
        s >> key;
        if (key == "start") {                       // FILE.drone and the node's second 0 on the simulator's clock
            std::string f;
            s >> f >> start_;
            std::ifstream r(f, std::ios::binary);
            std::int32_t n = 0;
            r.read(reinterpret_cast<char*>(&n), 4);
            rec_.n = n;
            rec_.r.resize(std::size_t(n) * C);
            r.read(reinterpret_cast<char*>(rec_.r.data()), rec_.r.size() * 4);
            if (!r || n < 100) {
                std::cerr << "fast simulator: cannot read " << f << "\n";
                _exit(3);
            }
        } else if (key == "walk_at") {          // a timed walk: its second walk_at is when Follow comes on (S46)
            s >> walk_at_;
        } else if (key == "follow_s") {
            s >> follow_s_;
        } else if (key == "wall") {
            wall_.on = true;
            s >> wall_.n >> wall_.e >> wall_.dir >> wall_.h;
        } else if (key == "person0" || key == "person1") {
            auto& p = path_[key.back() - '0'];
            s >> lap_[key.back() - '0'];
            for (double v; s >> v;) {
                p.push_back(v);
            }
        }
    }
    // The autopilot's errors, from the recorded flight: of place (what the node is told less where the drone is) and of speed. They are not one
    // the derivative of the other: most of the error of place is the autopilot moving its map to fit the satellites, and nothing moves then.
    // The speed's is what truly carries the drone off.
    off_.assign(std::size_t(rec_.n) * 6, 0.0f);
    const int w = std::max(1, int(50 * std::atof(env("FAST_SMOOTH_S", "0.5"))));
    for (int c = 0; c < 3; ++c) {
        for (int i = 0; i < rec_.n; ++i) {
            const int lo = std::max(0, i - w), hi = std::min(rec_.n - 1, i + w);
            const auto at = [&](int j, int k) { return double(rec_.r[std::size_t(j) * C + k]); };
            double v = 0;
            for (int j = lo; j < hi; ++j) {
                v += at(j, 4 + c);
            }
            off_[std::size_t(i) * 6 + c] = float(at(i, 1 + c) - at(i, 7 + c));
            off_[std::size_t(i) * 6 + 3 + c] = float(v / (hi - lo) - (at(hi, 7 + c) - at(lo, 7 + c)) / ((hi - lo) * 0.02));
        }
    }
    // Without GPS (FAST_NOGPS=1; problem F9) the autopilot's speed comes from the camera in the drone's own axes and is turned into north and
    // east by its own heading. A wrong heading then turns the whole way flown; it is no drift over the ground, as a recorded difference would
    // be when replayed for a drone that flies another way. So only what is left without the turn is kept here, in the drone's true axes,
    // and the believed place is the sum of the believed speed: nothing pulls it back.
    no_gps_ = std::atoi(env("FAST_NOGPS", "0")) != 0;
    for (int i = 0; no_gps_ && i < rec_.n; ++i) {
        const auto at = [&](int j, int k) { return double(rec_.r[std::size_t(j) * C + k]); };
        const int lo = std::max(0, i - w), hi = std::min(rec_.n - 1, i + w);
        const double wrong = std::remainder(at(i, 10) - at(i, 13), 360.0) * RAD, yaw = at(i, 13) * RAD;
        double b[2] = {0, 0}, g[2];
        for (int c = 0; c < 2; ++c) {
            for (int j = lo; j < hi; ++j) {
                b[c] += at(j, 4 + c) / (hi - lo);
            }
            g[c] = (at(hi, 7 + c) - at(lo, 7 + c)) / ((hi - lo) * 0.02);
        }
        const double left[2] = {b[0] * std::cos(wrong) + b[1] * std::sin(wrong) - g[0], b[1] * std::cos(wrong) - b[0] * std::sin(wrong) - g[1]};
        off_[std::size_t(i) * 6 + 3] = float(left[0] * std::cos(yaw) + left[1] * std::sin(yaw));    // ahead
        off_[std::size_t(i) * 6 + 4] = float(left[1] * std::cos(yaw) - left[0] * std::sin(yaw));    // to the right
    }
    perfect_ = *env("FAST_PERFECT") != 0;
    real_not_ = *env("FAST_REAL") ? std::atof(env("FAST_REAL")) : -1.0;
    real_stay_ = std::atof(env("FAST_STAY", "1"));
    real_flicker_ = std::atof(env("FAST_FLICKER", "0"));
    for (int i = 0; i < rec_.n && off_at_ < 0; ++i) {
        if (rec_.r[std::size_t(i) * C + 18] > 0) {
            off_at_ = rec_.r[std::size_t(i) * C];
        }
    }
    std::ifstream lib(env("FAST_LIB"), std::ios::binary);
    std::int32_t n[3] = {0, 0, 0};
    lib.read(reinterpret_cast<char*>(n), 12);
    for (int w = 0; w < 2; ++w) {
        seen_[w].resize(n[w]);
        lib.read(reinterpret_cast<char*>(seen_[w].data()), n[w] * sizeof(Seen));
        seen_by_[w].resize(BINS);
        for (int i = 0; i < n[w]; ++i) {
            if (seen_[w][i].bin >= 0) {
                seen_by_[w][seen_[w][i].bin].push_back(i);
            }
        }
    }
    look_.resize(n[2]);
    lib.read(reinterpret_cast<char*>(look_.data()), n[2] * sizeof(Look));
    look_by_.resize(BINS);
    for (int i = 0; i < n[2]; ++i) {
        if (look_[i].bin >= 0) {
            look_by_[look_[i].bin].push_back(i);
        }
    }
    if (!lib || path_[0].empty() || off_at_ < 0) {
        std::cerr << "fast simulator: the library, the case or the recorded start is missing\n";
        _exit(3);
    }
    tries_ = std::atoi(env("FAST_TRIES", "400"));
    again_ = unsigned(std::atoi(env("FAST_AGAIN", "1000")));
    rng_.seed(std::atoi(env("FAST_SEED", "1")) * 7919 + 17);
    if (*env("FAST_TRACE")) {
        trace_ = std::fopen(env("FAST_TRACE"), "w");
        std::fprintf(trace_, "t,distance,height,believed_height,turned,hidden,cut,down,x1,y1,x2,y2,p_t,p_n,p_c,n,e,yaw,pitch,vn,ve,want_f,bearing,want_yaw\n");
    }
    t_ = start_;
}

double World::sim_time() const { return start_ + now_ns() * 1e-9; }

double World::rec(double t, int c) const
{
    const double x = std::clamp((t - rec_.r[0]) * 50.0, 0.0, rec_.n - 1.001);
    const int i = int(x);
    return rec_.r[std::size_t(i) * C + c] + (rec_.r[std::size_t(i + 1) * C + c] - rec_.r[std::size_t(i) * C + c]) * (x - i);
}

double World::off(double t, int c) const
{
    return off_[std::size_t(std::clamp(int((t - rec_.r[0]) * 50.0), 0, rec_.n - 1)) * 6 + c];
}

Person World::person(int who, double t) const
{
    const auto& p = path_[who];
    const int n = int(p.size() / 4);
    if (walk_at_ >= 0.0) {
        t = std::max(0.0, t - off_at_ + walk_at_);
    }
    const double x = std::fmod(t, lap_[who]) * 10.0;
    const int i = std::min(int(x), n - 1), j = std::min(i + 1, n - 1);
    const double f = std::min(1.0, x - i);
    const auto at = [&](int c) { return p[i * 4 + c] + (p[j * 4 + c] - p[i * 4 + c]) * f; };
    return {at(0), at(1), at(2), at(3)};
}

// the drone up to now: until Follow comes on it does what the recorded one did
void World::advance()
{
    const double now = sim_time();
    while (t_ + 0.004 <= now) {
        if (!flying_ && t_ >= off_at_) {
            flying_ = true;
            for (int c = 0; c < 3; ++c) {
                d_.x[c] = rec(t_, 7 + c);
                d_.v[c] = rec(t_, 4 + c);
                d_.a[c] = (rec(t_ + 0.02, 4 + c) - rec(t_ - 0.02, 4 + c)) / 0.04;
            }
            d_.b[0] = d_.a[0], d_.b[1] = d_.a[1];
            d_.yaw = rec(t_, 10);
            lost_[0] = off(t_, 0), lost_[1] = off(t_, 1);
        }
        t_ += 0.004;
        if (flying_) {
            const double none[3] = {0, 0, 0};
            const bool old = t_ - want_t_ > 0.6;
            double wrong[3] = {off(t_, 3), off(t_, 4), off(t_, 5)};
            if (no_gps_) {
                const double turn = std::remainder(rec(t_, 10) - rec(t_, 13), 360.0) * RAD, yaw = d_.yaw * RAD - turn;
                const double go[2] = {d_.v[0] * std::cos(turn) + d_.v[1] * std::sin(turn) - (wrong[0] * std::cos(yaw) - wrong[1] * std::sin(yaw)),
                                      d_.v[1] * std::cos(turn) - d_.v[0] * std::sin(turn) - (wrong[0] * std::sin(yaw) + wrong[1] * std::cos(yaw))};
                for (int c = 0; c < 2; ++c) {
                    wrong[c] = d_.v[c] - go[c];
                    lost_[c] += wrong[c] * 0.004;
                }
            }
            d_.step(fit_, 0.004, old ? none : want_, old ? 0.0 : want_[3], wrong);
        }
        for (int k = 7; k > 0; --k) {
            past_[k] = past_[k - 1];
        }
        if (flying_) {
            const double y = d_.yaw * RAD, af = d_.a[0] * std::cos(y) + d_.a[1] * std::sin(y), ar = d_.a[1] * std::cos(y) - d_.a[0] * std::sin(y),
                         vf = d_.v[0] * std::cos(y) + d_.v[1] * std::sin(y);
            past_[0] = {d_.x[0] + (no_gps_ ? lost_[0] : off(t_, 0)), d_.x[1] + (no_gps_ ? lost_[1] : off(t_, 1)), d_.x[2] + off(t_, 2), d_.yaw, fit_.pitch0 + fit_.pitch_a * af + fit_.pitch_v * vf, fit_.roll_a * ar};
        } else {
            past_[0] = {rec(t_, 1), rec(t_, 2), rec(t_, 3), rec(t_, 10), rec(t_, 11), rec(t_, 12)};
        }
        if (flying_ && int(t_ * 50) != int((t_ - 0.004) * 50)) {
            const double n = d_.x[0], e = d_.x[1], up = -d_.x[2];
            const Person w = person(0, t_);
            double other = 1e9;
            if (!path_[1].empty()) {
                const Person o = person(1, t_);
                other = std::hypot(o.n - n, o.e - e);
            }
            score_.insert(score_.end(), {float(t_), float(std::hypot(w.n - n, w.e - e)), float(up), float(other)});
        }
    }
}

Lens World::lens() const
{
    const Pose& p = past_[0];
    const double yaw = p.yaw - std::remainder(rec(t_, 10) - rec(t_, 13), 360.0), k = yaw * RAD;
    const double x[3] = {flying_ ? d_.x[0] : rec(t_, 7), flying_ ? d_.x[1] : rec(t_, 8), flying_ ? d_.x[2] : rec(t_, 9)};
    return {x[0] + 0.08 * std::cos(k), x[1] + 0.08 * std::sin(k), -x[2] + 0.045, yaw, p.pitch, p.roll};
}

World::Pose World::pose()
{
    advance();
    Pose p = past_[std::min(7, int(px_lag_ / 0.004 + 0.5))];
    p.yaw = std::remainder(p.yaw, 360.0);
    return p;
}

bool World::offboard()
{
    advance();
    return t_ >= off_at_ && gone_at_ < 0;
}

bool World::in_air()
{
    advance();
    return flying_ || rec(t_, 3) < -0.3;
}

void World::command(double forward, double right, double down, double yaw_rate)
{
    advance();
    const double y = past_[0].yaw * RAD;
    want_[0] = forward * std::cos(y) - right * std::sin(y);
    want_[1] = forward * std::sin(y) + right * std::cos(y);
    want_[2] = down;
    want_[3] = yaw_rate;
    want_t_ = t_;
}

void World::let_go()
{
    advance();
    if (flying_ && gone_at_ < 0) {
        gone_at_ = t_;
    }
}

namespace {
// how far two rows' errors are from each other: a new stretch of recorded errors has to join on to the last one, or the node sees a jump that
// no camera ever showed
float jump(const Seen& a, const Seen& b)
{
    const auto q = [](float x, float y, float by) { return std::isfinite(x) && std::isfinite(y) ? (x - y) * (x - y) / (by * by) : 0.0f; };
    if (a.seen <= 0 || b.seen <= 0) {
        return 0.0f;
    }
    return q(a.top, b.top, 0.015f) + (a.edge == b.edge ? q(a.bottom, b.bottom, 0.03f) : 0.0f) + q(a.middle, b.middle, 0.03f) + q(a.width, b.width, 0.04f) + q(a.p_t, b.p_t, 0.3f) + q(a.p_n, b.p_n, 0.3f);
}
float jump(const Look& a, const Look& b)
{
    const auto q = [](float x, float y) { return (x - y) * (x - y) / (0.015f * 0.015f); };
    return a.found > 0 && b.found > 0 ? q(a.u1, b.u1) + q(a.v1, b.v1) + q(a.u2, b.u2) + q(a.v2, b.v2) : 0.0f;
}
} // namespace

// The next row of the library for somebody in this situation: the one that followed in the recorded flight as long as the situation stays
// alike, so that a wrong answer lasts as long as it did there; now and then, and when the situation has changed, another stretch: of some
// drawn at random the one most like the moment that also joins on to the errors shown last.
template <class Row>
int World::draw(const std::vector<Row>& rows, const std::vector<std::vector<int>>& by, int& at, const View& v)
{
    const int f = v.bin % FACINGS, d = v.bin / FACINGS % DISTANCES, s = v.bin / (FACINGS * DISTANCES);
    const Like now = like_of(v);
    if (at >= 0 && at + 1 < int(rows.size()) && rng_() % again_ != 0) {
        const Row& r = rows[at + 1];
        if (r.bin >= 0 && r.bin / (FACINGS * DISTANCES) == s && std::fabs(r.at.turned - now.turned) < 20 && std::fabs(r.at.far - now.far) < 0.25f && std::fabs(r.at.hidden - now.hidden) < 0.12f &&
            std::fabs(r.at.cut - now.cut) < 0.12f) {
            return ++at;
        }
    }
    // nothing recorded just like it: the nearest distance and facing, then the situation most like it
    static const int like[STATES] = {1, 0, 1, 4, 3, 4, 8, 6, 6, 0, 0, 5};
    for (int hop = 0, st = s; hop < 6; ++hop, st = like[st]) {
        for (int r = 0; r < FACINGS + DISTANCES; ++r) {
            int best = -1;
            for (int ff = 0; ff < FACINGS; ++ff) {
                for (int dd = 0; dd < DISTANCES; ++dd) {
                    const int b = bin_of(ff, dd, st);
                    if (std::abs(ff - f) + std::abs(dd - d) == r && by[b].size() >= 15 && (best < 0 || by[b].size() > by[best].size())) {
                        best = b;
                    }
                }
            }
            if (best >= 0) {
                int pick = -1;
                float least = 1e30f;
                for (int k = 0; k < tries_; ++k) {
                    const int i = by[best][rng_() % by[best].size()];
                    const float c = unlike(rows[i].at, now) + (at >= 0 ? jump(rows[at], rows[i]) : 0.0f);
                    if (c < least) {
                        least = c;
                        pick = i;
                    }
                }
                return at = pick;
            }
        }
    }
    return at = -1;
}

void World::take_picture()
{
    advance();
    const Lens c = lens();
    double far[2] = {1e9, 1e9};
    for (int w = 0; w < 2; ++w) {
        Answer& a = answer_[w];
        a = Answer{};
        if (path_[w].empty()) {
            continue;
        }
        const Person p = person(w, t_);
        far[w] = std::hypot(p.n - c.n, p.e - c.e);
        a.v = view(c, p, wall_);
        if (!a.v.there) {
            at_[w] = -1;
            continue;
        }
        const int i = draw(seen_[w], seen_by_[w], at_[w], a.v);
        if (i < 0 || seen_[w][i].seen <= 0) {
            continue;
        }
        Seen r = seen_[w][i];
        if (perfect_) {
            r.top = -0.01f, r.bottom = r.edge > 0 ? 0.0f : 0.12f, r.middle = 0.0f, r.width = 0.58f;
        }
        const double k = a.v.scale, mid = a.v.u + (std::isfinite(r.middle) ? r.middle : 0.0) * k, half = 0.5 * k * (std::isfinite(r.width) ? r.width : 0.57);
        a.x1 = std::clamp(mid - half, 0.0, W);
        a.x2 = std::clamp(mid + half, 0.0, W);
        a.y1 = std::clamp(a.v.top + (std::isfinite(r.top) ? r.top : -0.01) * k, 0.0, H);
        a.y2 = std::clamp((r.edge > 0 ? std::min(H, a.v.bottom) : a.v.bottom) + (std::isfinite(r.bottom) ? r.bottom : 0.10) * k, 0.0, H);
        a.seen = a.x2 - a.x1 > 8 && a.y2 - a.y1 > 8;
        a.sure = r.sure > 0 ? r.sure : 0.86;
        a.valid = r.valid > 0;
        a.p_t = r.p_t, a.p_n = r.p_n, a.p_c = r.p_c;
        if (w == 0 && real_not_ >= 0.0 && a.valid) {
            // FAST_REAL: the wearer's shirt answered as on the real photos (finding 262: share called target by view and by size, the drone's
            // pair of classifiers), not as on Gazebo's figure, whose back is target 99 times in 100. An answer stays for about FAST_STAY seconds
            // (1). Of the rest this share is "not target", the others "can't tell"; above 1: as counted for each view and size
            // (2: the crops, tools/audit/results/2026-12-19/real_pair_answers_by_view.txt; 3: every picture of the replayed clips,
            // tools/audit/real_answer_runs.py). FAST_FLICKER: the share of pictures that answer afresh, whatever the lasting answer is.
            // As on the clips: FAST_STAY=7 FAST_FLICKER=0.26
            std::uniform_real_distribution<double> u(0.0, 1.0);
            if (real_draw_ < 0.0 || u(rng_) < 1.0 / (15.0 * real_stay_)) {
                real_draw_ = u(rng_);
                real_rest_ = u(rng_);
            }
            const bool large = a.y2 - a.y1 >= 200.0;
            static const double T[2][6] = {{0.87, 0.77, 0.76, 0.58, 0.47, 0.17}, {0.91, 0.86, 0.82, 0.57, 0.69, 0.22}};
            static const double R[2][6] = {{1.0, 22.0 / 23, 20.0 / 24, 40.0 / 42, 24.0 / 54, 48.0 / 83}, {1.0, 13.0 / 14, 16.0 / 18, 34.0 / 43, 21.0 / 31, 40.0 / 78}};
            const int set = real_not_ > 2.5, bin = (a.v.turned < 60 ? 0 : a.v.turned < 120 ? 2 : 4) + (large ? 0 : 1);
            const double share = T[set][bin], counted = R[set][bin];
            double now = real_draw_, rest = real_rest_;
            if (real_flicker_ > 0.0 && u(rng_) < real_flicker_) {
                now = u(rng_), rest = u(rng_);
            }
            const int says = now < share ? 0 : rest < (real_not_ > 1.0 ? counted : real_not_) ? 1 : 2;
            a.p_t = says == 0 ? 0.92 : 0.03, a.p_n = says == 1 ? 0.85 : 0.04, a.p_c = 1.0 - a.p_t - a.p_n;
        }
    }
    // the farther one behind the nearer: gone when most of them is covered
    if (answer_[0].seen && answer_[1].seen) {
        Answer &a = answer_[far[0] > far[1] ? 0 : 1], &b = answer_[far[0] > far[1] ? 1 : 0];
        const double w = std::min(a.x2, b.x2) - std::max(a.x1, b.x1), h = std::min(a.y2, b.y2) - std::max(a.y1, b.y1);
        if (w > 0 && h > 0 && w * h > 0.6 * (a.x2 - a.x1) * (a.y2 - a.y1)) {
            a.seen = false;
        }
    }
    if (trace_ && flying_) {
        const Answer& a = answer_[0];
        const Person p = person(0, t_);
        const double y = past_[0].yaw * RAD;
        std::fprintf(trace_, "%.3f,%.3f,%.3f,%.3f,%.0f,%.2f,%.2f,%.2f,%.0f,%.0f,%.0f,%.0f,%.2f,%.2f,%.2f,%.3f,%.3f,%.1f,%.1f,%.2f,%.2f,%.2f,%.1f,%.1f\n", t_ - start_, far[0], c.up - 0.045, -past_[0].d, a.v.turned, a.v.hidden, a.v.cut, p.down,
                     a.x1, a.y1, a.x2, a.y2, a.p_t, a.p_n, a.p_c, past_[0].n, past_[0].e, past_[0].yaw, past_[0].pitch, d_.v[0], d_.v[1], want_[0] * std::cos(y) + want_[1] * std::sin(y), std::remainder(std::atan2(p.e - c.e, p.n - c.n) / RAD - c.yaw, 360.0), want_[3]);
    }
}

World::Shoulders World::look(int who)
{
    Shoulders s;
    const View& v = answer_[who].v;
    const int i = v.there ? draw(look_, look_by_, at_look_, v) : -1;
    if (i < 0 || look_[i].found <= 0) {
        return s;
    }
    Look r = look_[i];
    if (perfect_) {
        r.u1 = r.v1 = r.u2 = r.v2 = 0.0f;
    }
    return {true, v.su1 + r.u1 * v.scale, v.sv1 + r.v1 * v.scale, v.su2 + r.u2 * v.scale, v.sv2 + r.v2 * v.scale, r.sure, r.wide};
}

void World::check_end()
{
    advance();
    if (gone_at_ >= 0) {
        finish(false);
    } else if (flying_ && t_ >= off_at_ + follow_s_) {
        finish(true);
    }
}

// The numbers of takeoff_case.handover(), worked out the same way; fly.py judges them as judge.py does. When they were first found stands only in
// the node's own words, so the stretches too near and too far go out whole, in seconds since Follow came on, and fly.py counts them from there.
void World::finish(bool following)
{
    const int n = int(score_.size() / 4);
    if (n < 1) {
        std::printf("\nFAST {\"still_following\": false, \"followed_s\": 0}\n");
        std::fflush(stdout);
        _exit(0);
    }
    const double a = score_[0], b = score_[(n - 1) * 4];
    double nearest = 1e9, lowest = 1e9, over = 1e9, near_from = -1, far_from = -1;
    std::string near_list, far_list;
    const auto put = [&](std::string& to, double from, double until) {
        char q[48];
        std::snprintf(q, sizeof q, "%s[%.2f, %.2f]", to.empty() ? "" : ", ", from - a, until - a);
        to += q;
    };
    bool touch = false;
    std::vector<float> z, r, o;
    for (int i = 0; i < n; ++i) {
        const double t = score_[i * 4], d = score_[i * 4 + 1], h = score_[i * 4 + 2], head = h - 1.72;
        nearest = std::min(nearest, d);
        if (d < 1.0) {
            over = std::min(over, head);
        }
        touch = touch || (d < 0.5 && head < 0.3);
        if (t > a + 15) {
            lowest = std::min(lowest, h);
        }
        for (const bool near : {true, false}) {
            double& from = near ? near_from : far_from;
            if (near ? d < 1.8 : d > 3.2) {
                from = from < 0 ? t : from;
            }
            if (from >= 0 && (!(near ? d < 1.8 : d > 3.2) || i == n - 1)) {
                put(near ? near_list : far_list, from, t);
                from = -1;
            }
        }
        if (t > b - 20) {
            z.push_back(float(h));
            r.push_back(float(d));
            o.push_back(score_[i * 4 + 3]);
        }
    }
    std::printf("\nFAST {\"still_following\": %s, \"lowest_m\": %.2f, \"height_m\": %.2f, \"distance_m\": %.2f, \"other_m\": %.2f, \"nearest_m\": %.2f, \"over_head_m\": %s, \"near\": [%s], \"far\": [%s], "
                "\"touch\": %s, \"followed_s\": %.1f}\n", following ? "true" : "false", lowest > 1e8 ? 0.0 : lowest, median(z), median(r), std::min(999.0, median(o)), nearest,
                over > 1e8 ? "null" : std::to_string(over).c_str(), near_list.c_str(), far_list.c_str(), touch ? "true" : "false", b - a);
    std::fflush(stdout);
    if (trace_) {
        std::fclose(trace_);
    }
    _exit(0);
}
} // namespace fast
