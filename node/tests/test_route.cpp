// Unit tests for the route mode (control/route.hpp). Kept apart from test_main.cpp so the two can change separately.
// Run: ctest, or ./route_tests
#include <cmath>
#include <cstdio>
#include <functional>
#include <string>
#include <vector>

#include "control/route.hpp"

namespace {
int g_failures = 0;
int g_checks = 0;
std::vector<std::pair<std::string, std::function<void()>>>& registry()
{
    static std::vector<std::pair<std::string, std::function<void()>>> r;
    return r;
}
struct Register {
    Register(const char* name, std::function<void()> f) { registry().emplace_back(name, std::move(f)); }
};
void check(bool ok, const char* expr, const char* file, int line)
{
    ++g_checks;
    if (!ok) {
        ++g_failures;
        std::printf("  FAIL %s:%d: %s\n", file, line, expr);
    }
}
bool near(double a, double b, double tol = 1e-6) { return std::fabs(a - b) <= tol; }

// A drone that reaches each setpoint a fraction of the way per step, as a stand-in for PX4's position loop.
struct Sim {
    double n = 0, e = 0;
    double max_speed = 0;
    void step(const RouteSetpoint& sp, double dt, double gain = 2.0)
    {
        double vn = sp.vn_m_s + gain * (sp.north_m - n), ve = sp.ve_m_s + gain * (sp.east_m - e);
        const double v = std::hypot(vn, ve);
        max_speed = std::max(max_speed, v);
        n += vn * dt;
        e += ve * dt;
    }
};
} // namespace

#define CHECK(expr) check((expr), #expr, __FILE__, __LINE__)
#define TEST(name) \
    static void name(); \
    static Register reg_##name(#name, name); \
    static void name()

TEST(parse_reads_points_height_and_closed_in_the_gazebo_frame)
{
    Route r;
    const std::string err = Route::parse(
        "{\"made\": \"x\", \"height_m\": 3.5, \"closed\": false,\n \"points\": [[1.0, 2.0], [-3.5e0, 4], [10, 2]]}", r);
    CHECK(err.empty());
    CHECK(r.size() == 3);
    CHECK(near(r.points()[0].north_m, 2.0) && near(r.points()[0].east_m, 1.0));  // x east, y north
    CHECK(near(r.points()[1].east_m, -3.5));
    CHECK(near(r.height_m(), 3.5));
    CHECK(near(r.length(), std::hypot(4.5, 2.0) + std::hypot(13.5, 2.0)));
}

TEST(parse_closed_route_returns_to_the_start_and_rejects_bad_files)
{
    Route r;
    CHECK(Route::parse("{\"points\": [[0, 0], [10, 0], [10, 10]], \"closed\": true}", r).empty());
    CHECK(r.size() == 4);
    CHECK(near(r.length(), 10 + 10 + std::hypot(10.0, 10.0)));
    CHECK(!Route::parse("{\"height_m\": 2}", r).empty());
    CHECK(!Route::parse("{\"points\": [[0, 0]]}", r).empty());
    CHECK(!Route::parse("{\"points\": [[0, 0], [1]]}", r).empty());
    CHECK(!Route::parse("{\"points\": [[0, 0], [1, 1]", r).empty());
}

TEST(headings_follow_the_legs_and_turn_at_corners)
{
    Route r;
    r.set_points({{0, 0}, {10, 0}, {10, 10}}, false);  // north 10 m, then east 10 m
    CHECK(near(r.leg_heading_deg(0.0), 0.0));
    CHECK(near(r.leg_heading_deg(9.9), 0.0));
    CHECK(near(r.leg_heading_deg(10.0), 90.0));        // at the corner: the next leg
    CHECK(near(r.leg_heading_deg(20.0), 90.0));
    CHECK(near(r.at(15.0).north_m, 10.0) && near(r.at(15.0).east_m, 5.0));
    double d = 0;
    CHECK(near(r.project(5.0, 3.0, 0.0, r.length(), d), 5.0) && near(d, 3.0));
}

TEST(carrot_moves_at_the_route_speed_and_never_above_the_cap)
{
    Route r;
    r.set_points({{0, 0}, {30, 0}}, false);
    RouteParams p;
    p.speed_m_s = 5.0;                                  // asked for more than the cap
    p.max_speed_m_s = 1.5;
    r.set_params(p);
    r.engage(0, 0, 0);
    Sim s;
    double last = 0;
    for (int k = 0; k < 100; ++k) {
        const RouteSetpoint sp = r.update(0.05, s.n, s.e);
        CHECK(sp.progress_m - last <= 1.5 * 0.05 + 1e-9);
        CHECK(sp.speed_m_s <= 1.5 + 1e-9);
        CHECK(std::hypot(sp.vn_m_s, sp.ve_m_s) <= 1.5 + 1e-9);
        last = sp.progress_m;
        s.step(sp, 0.05);
    }
    CHECK(last > 5.0);
}

TEST(carrot_waits_for_a_drone_that_lags)
{
    Route r;
    r.set_points({{0, 0}, {30, 0}}, false);
    r.engage(0, 0, 0);
    double prog = 0;
    for (int k = 0; k < 200; ++k) {
        prog = r.update(0.05, 0.0, 0.0).progress_m;  // the drone never moves
    }
    CHECK(prog <= r.params().lead_max_m + 0.1);
    CHECK(prog >= r.params().lead_max_m - 0.1);
}

TEST(turns_to_face_the_route_before_moving_and_at_each_corner)
{
    Route r;
    r.set_points({{0, 0}, {0, 10}, {10, 10}}, false);  // east 10 m, then north 10 m
    r.engage(0, 0, 0);                                  // facing north: 90 degrees off the first leg
    RouteSetpoint sp;
    int steps = 0;
    while ((sp = r.update(0.05, 0, 0)).progress_m == 0.0 && steps < 1000) {
        ++steps;
    }
    // 90 - 15 degrees of turn at 30 deg/s = 2.5 s = 50 steps before the carrot moves
    CHECK(steps >= 48 && steps <= 52);
    // fly it with the stand-in drone; the commanded heading never changes faster than the cap
    Sim s;
    double prev_yaw = sp.yaw_deg;
    bool stopped_at_corner = false;
    for (int k = 0; k < 2000 && !sp.done; ++k) {
        sp = r.update(0.05, s.n, s.e);
        CHECK(std::fabs(std::remainder(sp.yaw_deg - prev_yaw, 360.0)) <= 30.0 * 0.05 + 1e-9);
        prev_yaw = sp.yaw_deg;
        if (near(sp.progress_m, 10.0) && sp.speed_m_s == 0.0) {
            stopped_at_corner = true;
        }
        s.step(sp, 0.05);
    }
    CHECK(stopped_at_corner);
    CHECK(sp.done);
    CHECK(near(sp.yaw_deg, 0.0, 1e-6));                 // facing along the last leg (north)
    CHECK(std::hypot(s.n - 10.0, s.e - 10.0) <= r.params().arrive_m);
    CHECK(s.max_speed <= 1.5 + 0.2);                    // stand-in loop: the cap holds near enough
}

TEST(resume_continues_from_the_nearest_point_ahead_never_back)
{
    Route r;
    r.set_points({{0, 0}, {20, 0}, {20, 20}, {0, 20}}, true);  // closed: ends where it starts
    r.engage(0, 0, 0);
    CHECK(near(r.progress(), 0.0));                     // not the end of the lap, though it is the same place
    Sim s;
    for (int k = 0; k < 300; ++k) {
        s.step(r.update(0.05, s.n, s.e), 0.05);
    }
    const double made = r.progress();
    CHECK(made > 5.0);
    // the pilot takes over and drifts the drone sideways; on engaging again the carrot goes to the nearest point
    // ahead of the progress made, not back to the start
    r.engage(s.n + 1.0, s.e + 3.0, 0.0);
    CHECK(r.progress() >= made - 1e-9);
    CHECK(r.progress() <= made + r.params().resume_window_m);
}

TEST(setpoint_is_never_far_from_the_drone)
{
    Route r;
    r.set_points({{0, 0}, {0, 30}}, false);
    r.engage(8.0, 5.0, 90.0);                           // 8 m off the route, already facing along it
    const RouteSetpoint sp = r.update(0.05, 8.0, 5.0);
    CHECK(near(std::hypot(sp.north_m - 8.0, sp.east_m - 5.0), r.params().lead_max_m));
    CHECK(sp.speed_m_s == 0.0);                         // the carrot waits for the drone
    CHECK(near(sp.cross_track_m, 8.0));
}

TEST(done_only_at_the_end_with_the_drone_there)
{
    Route r;
    r.set_points({{0, 0}, {2, 0}}, false);
    r.engage(0, 0, 0);
    RouteSetpoint sp;
    for (int k = 0; k < 200; ++k) {
        sp = r.update(0.05, 0.0, 0.0);                  // drone stays put, 2 m short
    }
    CHECK(!sp.done);
    CHECK(r.progress() < 2.0);
    for (int k = 0; k < 40 && !sp.done; ++k) {
        sp = r.update(0.05, 1.8, 0.0);                  // drone 0.2 m short: the carrot runs on to the end
    }
    CHECK(sp.done);
    CHECK(near(sp.progress_m, 2.0));
}

int main()
{
    for (const auto& t : registry()) {
        const int before = g_failures;
        t.second();
        std::printf("%s %s\n", g_failures == before ? "ok  " : "FAIL", t.first.c_str());
    }
    std::printf("%d checks, %d failures\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}
