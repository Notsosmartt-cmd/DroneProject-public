#include "control/ground_flow_geom.hpp"

#include <algorithm>
#include <cmath>

namespace {

constexpr double kDeg = 3.14159265358979323846 / 180.0;

Mat3 mul(const Mat3& a, const Mat3& b)
{
    Mat3 r{};
    for (int i = 0; i < 3; ++i) {
        for (int j = 0; j < 3; ++j) {
            for (int k = 0; k < 3; ++k) {
                r[i][j] += a[i][k] * b[k][j];
            }
        }
    }
    return r;
}

Vec3 mulv(const Mat3& a, const Vec3& v)
{
    return {a[0][0] * v[0] + a[0][1] * v[1] + a[0][2] * v[2], a[1][0] * v[0] + a[1][1] * v[1] + a[1][2] * v[2],
            a[2][0] * v[0] + a[2][1] * v[1] + a[2][2] * v[2]};
}

Vec3 mulvt(const Mat3& a, const Vec3& v)  // a transposed times v
{
    return {a[0][0] * v[0] + a[1][0] * v[1] + a[2][0] * v[2], a[0][1] * v[0] + a[1][1] * v[1] + a[2][1] * v[2],
            a[0][2] * v[0] + a[1][2] * v[1] + a[2][2] * v[2]};
}

Mat3 body_to_world(const GfAttitude& a)  // Z-Y-X (yaw, pitch, roll), NED / FRD
{
    const double cy = std::cos(a.yaw_deg * kDeg), sy = std::sin(a.yaw_deg * kDeg);
    const double cp = std::cos(a.pitch_deg * kDeg), sp = std::sin(a.pitch_deg * kDeg);
    const double cr = std::cos(a.roll_deg * kDeg), sr = std::sin(a.roll_deg * kDeg);
    return {{{cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr},
             {sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr},
             {-sp, cp * sr, cp * cr}}};
}

bool project(const Vec3& p_world, const Vec3& c_world, const Mat3& r_cw, const GfCamera& cam, double& u, double& v)
{
    const Vec3 d{p_world[0] - c_world[0], p_world[1] - c_world[1], p_world[2] - c_world[2]};
    const Vec3 pc = mulvt(r_cw, d);
    if (pc[2] < 0.2) {
        return false;
    }
    u = cam.f_px * pc[0] / pc[2] + cam.cx;
    v = cam.f_px * pc[1] / pc[2] + cam.cy;
    return true;
}

// Solve the 3x3 system m x = b (Cramer); false if singular.
bool solve3(const Mat3& m, const Vec3& b, Vec3& x)
{
    const double det = m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) +
                       m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]);
    if (std::fabs(det) < 1e-12) {
        return false;
    }
    for (int c = 0; c < 3; ++c) {
        Mat3 t = m;
        for (int r = 0; r < 3; ++r) {
            t[r][c] = b[r];
        }
        x[c] = (t[0][0] * (t[1][1] * t[2][2] - t[1][2] * t[2][1]) - t[0][1] * (t[1][0] * t[2][2] - t[1][2] * t[2][0]) +
                t[0][2] * (t[1][0] * t[2][1] - t[1][1] * t[2][0])) / det;
    }
    return true;
}

}  // namespace

Mat3 gf_camera_to_world(const GfAttitude& a, const GfCamera& cam)
{
    const double cp = std::cos(cam.pitch_deg * kDeg), sp = std::sin(cam.pitch_deg * kDeg);
    // the camera's axes in the body (FRD): z forward and down, x right, y = z cross x
    const Mat3 r_bc{{{0.0, -sp, cp}, {1.0, 0.0, 0.0}, {0.0, cp, sp}}};
    return mul(body_to_world(a), r_bc);
}

GfSolve gf_solve_move(const std::vector<std::array<double, 2>>& uv0, const std::vector<std::array<double, 2>>& uv1,
                      const GfAttitude& a0, const GfAttitude& a1, double height_m, const GfCamera& cam, int min_points)
{
    GfSolve out;
    for (const double x : {height_m, a0.yaw_deg, a0.pitch_deg, a0.roll_deg, a1.yaw_deg, a1.pitch_deg, a1.roll_deg}) {
        if (!std::isfinite(x)) {
            return out;  // PX4's altitude is NaN until it has a home position (crash at take-off, 2026-12-11)
        }
    }
    if (height_m <= 0.0) {
        return out;
    }
    const Mat3 r0 = gf_camera_to_world(a0, cam), r1 = gf_camera_to_world(a1, cam);
    std::vector<Vec3> pts;
    std::vector<std::array<double, 2>> obs;
    for (std::size_t i = 0; i < uv0.size() && i < uv1.size(); ++i) {
        const Vec3 ray = mulv(r0, Vec3{(uv0[i][0] - cam.cx) / cam.f_px, (uv0[i][1] - cam.cy) / cam.f_px, 1.0});
        if (ray[2] < 0.05) {
            continue;  // at or above the horizon
        }
        const double s = height_m / ray[2];
        pts.push_back({s * ray[0], s * ray[1], s * ray[2]});
        obs.push_back(uv1[i]);
    }
    if (static_cast<int>(pts.size()) < min_points) {
        return out;
    }
    std::vector<char> keep(pts.size(), 1);
    Vec3 c{0.0, 0.0, 0.0};
    for (int it = 0; it < 8; ++it) {
        // Gauss-Newton on the camera position: J^T J dc = -J^T r, Jacobian by central differences
        Mat3 jtj{};
        Vec3 jtr{0, 0, 0};
        int used = 0;
        double sse = 0.0;
        std::vector<double> res(pts.size(), 1e9);
        for (std::size_t i = 0; i < pts.size(); ++i) {
            double u, v;
            if (!keep[i] || !project(pts[i], c, r1, cam, u, v)) {
                continue;
            }
            const double ru = u - obs[i][0], rv = v - obs[i][1];
            res[i] = std::hypot(ru, rv);
            double ju[3], jv[3];
            bool ok = true;
            for (int k = 0; k < 3 && ok; ++k) {
                Vec3 cp = c, cm = c;
                cp[k] += 1e-4;
                cm[k] -= 1e-4;
                double up, vp, um, vm;
                ok = project(pts[i], cp, r1, cam, up, vp) && project(pts[i], cm, r1, cam, um, vm);
                ju[k] = (up - um) / 2e-4;
                jv[k] = (vp - vm) / 2e-4;
            }
            if (!ok) {
                continue;
            }
            for (int a = 0; a < 3; ++a) {
                for (int b = 0; b < 3; ++b) {
                    jtj[a][b] += ju[a] * ju[b] + jv[a] * jv[b];
                }
                jtr[a] += ju[a] * ru + jv[a] * rv;
            }
            sse += ru * ru + rv * rv;
            ++used;
        }
        if (used < min_points) {
            return out;
        }
        Vec3 dc;
        if (!solve3(jtj, Vec3{-jtr[0], -jtr[1], -jtr[2]}, dc)) {
            return out;
        }
        for (int k = 0; k < 3; ++k) {
            c[k] += dc[k];
        }
        if (!std::isfinite(c[0]) || !std::isfinite(c[1]) || !std::isfinite(c[2])) {
            return out;
        }
        out.points_used = used;
        out.rms_px = std::sqrt(sse / used);
        if (it == 2 || it == 4) {  // throw out points that do not fit (not on the ground, mistracked)
            std::vector<double> r;
            for (std::size_t i = 0; i < pts.size(); ++i) {
                if (keep[i] && res[i] < 1e8) {
                    r.push_back(res[i]);
                }
            }
            if (r.empty()) {
                return out;
            }
            std::nth_element(r.begin(), r.begin() + r.size() / 2, r.end());
            const double cut = std::max(3.0 * r[r.size() / 2], 1.0);
            for (std::size_t i = 0; i < pts.size(); ++i) {
                if (res[i] > cut) {
                    keep[i] = 0;
                }
            }
        }
    }
    out.ok = true;
    out.move_ned = c;
    return out;
}

Vec3 gf_ned_to_body(const Vec3& v_ned, const GfAttitude& a) { return mulvt(body_to_world(a), v_ned); }
