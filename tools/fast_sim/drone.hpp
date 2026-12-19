// The fast simulator's drone: PX4's speed control (its own saved gains) and a tilt that follows late, fitted to the Gazebo flights' logs (fit.cpp).
// North, east, down. The speed is the autopilot's belief; the place is where it truly is when step() is told that belief's error.
#pragma once

#include <algorithm>
#include <cmath>

namespace fast {
struct DroneFit {
    double tau_tilt = 0.196, tau_rate = 0.096;     // s: the tilt behind the wanted one, the turning behind that
    double tau_lift = 0.080;
    double drag = 0.118;                           // 1/s
    double tau_yaw = 0.095;
    double pitch0 = -0.18, pitch_a = -5.51, pitch_v = -0.59, roll_a = 5.5;   // degrees; a per m/s2, v per m/s
    double p = 1.8, i = 0.4, d = 0.2, pz = 4.0, iz = 2.0;      // MPC_XY_VEL_*_ACC, MPC_Z_VEL_*_ACC of the drone's settings file
};

struct Drone {
    double x[3] = {0, 0, 0}, v[3] = {0, 0, 0}, a[3] = {0, 0, 0}, b[2] = {0, 0}, sum[3] = {0, 0, 0};
    double yaw = 0, yaw_rate = 0;
    // off: how much the autopilot's own speed is wrong; it flies by that one, so the drone truly moves at v less off
    void step(const DroneFit& f, double dt, const double want[3], double want_yaw_rate, const double* off = nullptr)
    {
        double w[2];
        for (int k = 0; k < 2; ++k) {
            const double e = want[k] - v[k];
            w[k] = f.p * e + sum[k] - f.d * a[k];
            sum[k] = std::clamp(sum[k] + f.i * e * dt, -3.0, 3.0);
        }
        const double m = std::hypot(w[0], w[1]);
        for (int k = 0; k < 2; ++k) {
            w[k] *= m > 9.8 ? 9.8 / m : 1.0;       // 45 degrees
            b[k] += (w[k] - b[k]) * std::min(1.0, dt / f.tau_rate);
            a[k] += (b[k] - a[k]) * std::min(1.0, dt / f.tau_tilt);
            v[k] += (a[k] - f.drag * v[k]) * dt;
            x[k] += (v[k] - (off ? off[k] : 0.0)) * dt;
        }
        const double e = std::clamp(want[2], -3.0, 1.5) - v[2], up = std::clamp(f.pz * e + sum[2], -6.0, 6.0);
        sum[2] = std::clamp(sum[2] + f.iz * e * dt, -3.0, 3.0);
        a[2] += (up - a[2]) * std::min(1.0, dt / f.tau_lift);
        v[2] += a[2] * dt;
        x[2] += (v[2] - (off ? off[2] : 0.0)) * dt;
        yaw_rate += (want_yaw_rate - yaw_rate) * std::min(1.0, dt / f.tau_yaw);
        yaw += yaw_rate * dt;
    }
};
} // namespace fast
