// Fits drone.hpp to recorded flights: the speed asked for goes in, the believed speed, height and heading must come out.
//   fit FLIGHT.drone ...     (binary: int32 rows, then float rows as extract.DRONE names them, 50 a second)
#include "drone.hpp"

#include <cstdint>
#include <cstdio>
#include <fstream>
#include <functional>
#include <vector>
using namespace fast;
constexpr int C = 19;      // t n e d vn ve vd tn te td yaw pitch roll tyaw sn se sd syaw offboard

struct Flight { std::vector<float> r; int n = 0, a = 0, b = 0; std::vector<double> want[4]; };

int main(int argc, char** argv)
{
    std::vector<Flight> F;
    for (int k = 1; k < argc; ++k) {
        std::ifstream in(argv[k], std::ios::binary);
        std::int32_t n = 0;
        in.read(reinterpret_cast<char*>(&n), 4);
        Flight f;
        f.n = n;
        f.r.resize(size_t(n) * C);
        in.read(reinterpret_cast<char*>(f.r.data()), f.r.size() * 4);
        auto at = [&](int i, int c) { return double(f.r[size_t(i) * C + c]); };
        while (f.a < n && !(at(f.a, 18) > 0 && std::isfinite(at(f.a, 14)))) ++f.a;
        f.a += 100;        // 2 s in: the integrators have the wind and the trim
        f.b = f.a;
        while (f.b < n && at(f.b, 18) > 0 && std::isfinite(at(f.b, 14)) && std::isfinite(at(f.b, 17))) ++f.b;
        if (f.b - f.a < 1000) continue;
        // the log keeps five of the twenty commands a second: straight lines between them, not steps, or they would seem late
        for (int c = 0; c < 4; ++c) {
            auto& w = f.want[c];
            w.resize(n);
            int from = f.a;
            for (int i = f.a + 1; i <= f.b; ++i) {
                if (i == f.b || at(i, 14) != at(from, 14) || at(i, 15) != at(from, 15) || at(i, 17) != at(from, 17) || i - from >= 10) {
                    const int to = std::min(i, f.b - 1);
                    for (int j = from; j < i; ++j) w[j] = at(from, 14 + c) + (at(to, 14 + c) - at(from, 14 + c)) * (j - from) / std::max(1, i - from);
                    from = i;
                }
            }
        }
        F.push_back(std::move(f));
    }
    auto run = [&](const DroneFit& p, double e[4]) {
        double s[4] = {0, 0, 0, 0}, m = 0;
        for (auto& f : F) {
            auto at = [&](int i, int c) { return double(f.r[size_t(i) * C + c]); };
            Drone d;
            for (int i = f.a; i < f.b; ++i) {
                if ((i - f.a) % 250 == 0) {       // anew every 5 s: the errors are of the answer, not of the sum of them
                    for (int c = 0; c < 3; ++c) d.x[c] = at(i, 1 + c), d.v[c] = at(i, 4 + c), d.a[c] = i > f.a ? (at(i + 1, 4 + c) - at(i - 1, 4 + c)) / 0.04 : 0.0;
                    d.b[0] = d.a[0], d.b[1] = d.a[1];
                    if (i == f.a) d.sum[0] = d.sum[1] = d.sum[2] = 0;
                    d.yaw = at(i, 10);
                    d.yaw_rate = (at(i + 1, 10) - at(i - 1, 10)) / 0.04;
                }
                s[0] += std::pow(d.v[0] - at(i, 4), 2) + std::pow(d.v[1] - at(i, 5), 2);
                s[1] += std::pow(d.v[2] - at(i, 6), 2);
                s[2] += std::pow(d.yaw - at(i, 10), 2);
                s[3] += std::pow(d.x[0] - at(i, 1), 2) + std::pow(d.x[1] - at(i, 2), 2);
                m += 1;
                const double w[3] = {f.want[0][i], f.want[1][i], f.want[2][i]};
                for (int q = 0; q < 5; ++q) d.step(p, 0.004, w, f.want[3][i]);
            }
        }
        for (int c = 0; c < 4; ++c) e[c] = std::sqrt(s[c] / m);
    };
    DroneFit p;
    double e[4];
    run(p, e);
    std::printf("%zu flights; first guess: speed off %.3f m/s, climb %.3f, heading %.2f deg, place after up to 5 s %.3f m\n", F.size(), e[0], e[1], e[2], e[3]);
    const std::vector<std::pair<double DroneFit::*, int>> free{{&DroneFit::tau_tilt, 0}, {&DroneFit::tau_rate, 0}, {&DroneFit::drag, 0}, {&DroneFit::tau_lift, 1}, {&DroneFit::tau_yaw, 2}};
    for (int round = 0; round < 4; ++round) {
        for (auto [m, what] : free) {
            double best = p.*m, least = 1e9;
            for (double k : {0.5, 0.7, 0.85, 0.95, 1.0, 1.05, 1.15, 1.4, 1.8}) {
                DroneFit q = p;
                q.*m = std::max(0.005, p.*m * k);
                run(q, e);
                if (e[what] < least) least = e[what], best = q.*m;
            }
            p.*m = best;
        }
    }
    run(p, e);
    std::printf("tau_tilt %.3f tau_rate %.3f drag %.3f tau_lift %.3f tau_yaw %.3f: speed off %.3f m/s, climb %.3f, heading %.2f deg, place %.3f m\n", p.tau_tilt, p.tau_rate, p.drag, p.tau_lift, p.tau_yaw, e[0], e[1], e[2], e[3]);
    // the pitch and roll the camera sees, from the acceleration and speed ahead and to the right
    double A[2][3][4] = {};
    for (auto& f : F) {
        for (int i = f.a + 5; i + 5 < f.b; i += 5) {
            auto at = [&](int j, int c) { return double(f.r[size_t(j) * C + c]); };
            const double y = at(i, 10) * M_PI / 180, an = (at(i + 3, 4) - at(i - 3, 4)) / 0.12, ae = (at(i + 3, 5) - at(i - 3, 5)) / 0.12;
            const double q[2][3] = {{1, an * std::cos(y) + ae * std::sin(y), at(i, 4) * std::cos(y) + at(i, 5) * std::sin(y)}, {1, ae * std::cos(y) - an * std::sin(y), at(i, 5) * std::cos(y) - at(i, 4) * std::sin(y)}};
            for (int w = 0; w < 2; ++w) for (int r = 0; r < 3; ++r) { for (int c = 0; c < 3; ++c) A[w][r][c] += q[w][r] * q[w][c]; A[w][r][3] += q[w][r] * at(i, 11 + w); }
        }
    }
    for (int w = 0; w < 2; ++w) {
        for (int i = 0; i < 3; ++i) for (int r = 0; r < 3; ++r) if (r != i) { const double k = A[w][r][i] / A[w][i][i]; for (int c = 0; c < 4; ++c) A[w][r][c] -= k * A[w][i][c]; }
        std::printf("%s = %.2f %+.2f * acceleration %+.2f * speed (deg)\n", w ? "roll" : "pitch", A[w][0][3] / A[w][0][0], A[w][1][3] / A[w][1][1], A[w][2][3] / A[w][2][2]);
    }
}
