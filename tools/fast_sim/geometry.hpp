// Where a person is in the picture, from where everybody stands; used alike to make the library of errors (library.cpp) and to fly (world.cpp).
// Angles in degrees, lengths in metres, pixels of the upright 960 x 1280 picture. Frame: north, east, up.
#pragma once

#include <algorithm>
#include <cmath>

namespace fast {
constexpr double W = 960, H = 1280, FX = 979.8, MOUNT = -11.62, TALL = 1.72, APART = 0.344, SHOULDER_UP = 1.40;
constexpr double RAD = M_PI / 180.0;

struct Lens { double n = 0, e = 0, up = 0, yaw = 0, pitch = 0, roll = 0; };
struct Person { double n = 0, e = 0, head = 0, down = 0; };
struct Wall { bool on = false; double n = 0, e = 0, dir = 0, h = 0; };

struct Px { double u = 0, v = 0, z = 0; };

inline Px project(const Lens& c, double n, double e, double up)
{
    const double y = c.yaw * RAD, p = (c.pitch + MOUNT) * RAD, r = c.roll * RAD;
    const double dn = n - c.n, de = e - c.e;
    const double f = dn * std::cos(y) + de * std::sin(y), right = de * std::cos(y) - dn * std::sin(y), low = c.up - up;
    const double z = std::max(0.05, f * std::cos(p) - low * std::sin(p)), q = f * std::sin(p) + low * std::cos(p);
    return {W / 2 + FX * (right * std::cos(r) + q * std::sin(r)) / z, H / 2 + FX * (q * std::cos(r) - right * std::sin(r)) / z, f * std::cos(p) - low * std::sin(p)};
}

struct View {
    bool there = false;                  // any of them in the picture
    double u = 0, top = 0, bottom = 0;   // the middle column, the rows of the head and of the lowest part in sight
    double scale = 0;                    // px a metre, at them
    double turned = 0;                   // 0 facing the lens, 180 their back to it
    double hidden = 0;                   // share of their height behind the wall
    double cut = 0;                      // share of what is in sight that is below the picture's edge
    int bin = 0;
    double su1 = 0, sv1 = 0, su2 = 0, sv2 = 0;   // left and right shoulder
};

constexpr int FACINGS = 5, DISTANCES = 5, STATES = 12, BINS = FACINGS * DISTANCES * STATES;
inline int bin_of(int facing, int distance, int state) { return (state * DISTANCES + distance) * FACINGS + facing; }

inline View view(const Lens& c, const Person& p, const Wall& w)
{
    View o;
    const double tall = TALL - p.down, dn = p.n - c.n, de = p.e - c.e, dist = std::hypot(dn, de);
    double hid = 0.0;                    // hidden up to this height
    if (w.on && dist > 0.1) {
        // the wall faces dir; the ray's share s where it meets the wall's plane
        const double a = std::cos(w.dir * RAD), b = std::sin(w.dir * RAD), across = dn * a + de * b;
        const double s = std::fabs(across) > 1e-6 ? ((w.n - c.n) * a + (w.e - c.e) * b) / across : -1.0;
        if (s > 0.0 && s < 1.0 && std::fabs(-(c.n + s * dn - w.n) * b + (c.e + s * de - w.e) * a) < 1.5) {
            hid = std::clamp(c.up - (c.up - w.h) / s, 0.0, TALL);
        }
    }
    o.hidden = std::min(1.0, hid / tall);
    const Px feet = project(c, p.n, p.e, hid), head = project(c, p.n, p.e, tall), chest = project(c, p.n, p.e, std::max(hid, 0.6 * tall));
    if (head.z < 0.3 || o.hidden > 0.92) {
        return o;
    }
    o.scale = FX / chest.z;
    o.u = chest.u;
    o.top = head.v;
    o.bottom = feet.z > 0.15 ? feet.v : 3 * H;
    const double half = 0.25 * o.scale, high = std::max(1.0, o.bottom - o.top);
    o.there = o.u + half > 8 && o.u - half < W - 8 && o.top < H - 20 && o.bottom > 20;
    o.cut = std::clamp((o.bottom - H) / high, 0.0, 1.0);
    const double back = std::atan2(-de, -dn) / RAD;          // from them to the lens
    o.turned = std::fabs(std::remainder(p.head - back, 360.0));
    const double ch = std::cos(p.head * RAD), sh = std::sin(p.head * RAD);       // ahead of them; their left is (sh, -ch)
    const Px l = project(c, p.n + sh * APART / 2, p.e - ch * APART / 2, SHOULDER_UP - p.down), r = project(c, p.n - sh * APART / 2, p.e + ch * APART / 2, SHOULDER_UP - p.down);
    o.su1 = l.u, o.sv1 = l.v, o.su2 = r.u, o.sv2 = r.v;
    const int facing = o.turned < 30 ? 0 : o.turned < 60 ? 1 : o.turned < 120 ? 2 : o.turned < 150 ? 3 : 4;
    const int far = chest.z < 1.6 ? 0 : chest.z < 2.4 ? 1 : chest.z < 3.4 ? 2 : chest.z < 5.5 ? 3 : 4;
    const bool side = o.u - half < 4 || o.u + half > W - 4, over = o.top < 4, squat = p.down > 0.15;
    int s = 0;
    if (side) {
        s = 9;
    } else if (over) {
        s = 10;
    } else if (squat) {
        s = o.hidden > 0.02 ? 7 : o.cut > 0.02 ? 8 : 6;
    } else if (o.hidden > 0.02) {
        s = o.hidden < 0.3 ? 3 : o.hidden < 0.5 ? 4 : 5;
        if (s == 5 && o.hidden > 0.7) {
            s = 11;
        }
    } else if (o.cut > 0.01) {
        s = o.cut < 0.35 ? 1 : 2;
    }
    o.bin = bin_of(facing, far, s);
    return o;
}

// A row of the library: one person in one picture. Lengths are in metres at their distance, so that a row fits any distance near its own.
// How it was when the row was recorded, to find rows like the moment now.
struct Like {
    float turned = 0, far = 0, hidden = 0, cut = 0;      // degrees; log of the metres; shares
};
inline Like like_of(const View& v) { return {float(v.turned), float(std::log(FX / std::max(1.0, v.scale))), float(v.hidden), float(v.cut)}; }
inline float unlike(const Like& a, const Like& b)
{
    const auto q = [](float d, float by) { return d * d / (by * by); };
    return q(a.turned - b.turned, 10) + q(a.far - b.far, 0.1f) + q(a.hidden - b.hidden, 0.06f) + q(a.cut - b.cut, 0.06f);
}
struct Seen {
    int bin;                             // -1: a break, never drawn and never gone on to
    float seen;
    float top, bottom, middle, width;    // the box's rows and middle against the expected ones, its width; NaN where the edge cut it off
    float sure, valid, p_t, p_n, p_c;
    float edge;                          // 1: the feet should be below the picture's edge, and bottom counts from that edge
    Like at;
};
struct Look {
    int bin;
    float found, u1, v1, u2, v2, sure, wide;
    Like at;
};
} // namespace fast
