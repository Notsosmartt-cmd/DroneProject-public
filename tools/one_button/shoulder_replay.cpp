// Distance and height from the shoulders (node/src/control/shoulders.hpp) replayed over recorded flights beside the rules flown until now
// (wiki problem F21). Open loop: the path is as flown. Rows from shoulder_rows.py. Build in WSL, from the repo:
//   S=node/src; g++ -O2 -std=c++17 -I$S tools/one_button/shoulder_replay.cpp $S/control/{altitude_hold,target_geometry,controller}.cpp -o /tmp/sr
//   /tmp/sr MODE NOISE FILES     MODE 0 no rule, 1 the upright watch (first34), 2 shoulders, the upright watch when side-on, 3 shoulders,
//                                and side-on the whole box's height only near the one believed, for 5 s after the last shoulders
// TAU=0.5: the smoothing of the height from the shoulders, s. APART=0.19: the share fixed.
// TR=1: a line every half second. NOISE: spread of each shoulder point, as a share of the distance between them (0: exact). FACE=30: used up to this many degrees off.
// low, high: the worst while the wearer has been in the picture for 2 s without a break of 0.7; blind: the same in all the other time.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <fstream>
#include <random>
#include <string>
#include <vector>

#include "control/altitude_hold.hpp"
#include "control/shoulders.hpp"
#include "control/target_geometry.hpp"
#include "control/upright.hpp"

static double pct(std::vector<double> v, double p)
{
    if (v.empty()) return 0.0;
    std::sort(v.begin(), v.end());
    return v[std::min(v.size() - 1, static_cast<size_t>(p * v.size()))];
}

int main(int c, char** a)
{
    const int mode = std::atoi(a[1]);
    const double noise = std::atof(a[2]), face = getenv("FACE") ? std::atof(getenv("FACE")) : 30.0;
    for (int f = 3; f < c; ++f) {
        std::mt19937 rng(7 + f);
        std::normal_distribution<double> g(0.0, 1.0);
        CameraModel cam;
        cam.width = 960; cam.height = 1280; cam.fx = cam.fy = 979.8; cam.cx = 480; cam.cy = 640; cam.mount_pitch_deg = -11.62;
        RangeParams rp; rp.person_height_m = 1.72; rp.feet_offset_m = 0.3;
        VisualHeightParams hp; hp.person_height_m = 1.72; hp.tau_s = 1.0;
        VisualHeight sh(hp);
        UprightParams up; up.on = mode > 0;
        UprightWatch w(up);
        ShoulderParams sp; sp.on = mode >= 2;
        if (getenv("APART")) sp.apart_frac = std::atof(getenv("APART"));
        const auto env = [](const char* n, double& v) { if (getenv(n)) v = std::atof(getenv(n)); };
        env("WANDER", sp.wander); env("SSD", sp.stand_sd); env("FSD", sp.feet_sd); env("JUMP", sp.jump_rate); env("HIDE", sp.hide_rate); env("LEAN", sp.lean); env("COUNT", sp.count); env("CARRY", sp.carry); env("LEAVE", sp.leave_again_s); env("HIDDEN", sp.hidden_after_s); env("STAY", sp.stay_s); env("HJUMP", sp.hidden_jump_m); env("SLACK", sp.leave_slack_m); env("AWAY", sp.leave_m_s); env("SLIP", sp.unseen_slip); env("CARRYS", sp.carry_s); env("HMIN", sp.hidden_min);
        const double tau_box = hp.tau_s, tau_sh = getenv("TAU") ? std::atof(getenv("TAU")) : hp.tau_s;
        ShoulderHeight mid(sp);
        ShoulderDistance gate(sp);
        double gn = 0, ge = 0, gd = -1;
        int near_far = 0, near_all = 0;
        double near_worst = 0;
        std::ifstream in(a[f]);
        double t, hgt, tr, p, cx, cy, bw, bh, n, e, yaw, wk, u1, v1, u2, v2, turned, dist, down;
        std::deque<double> ws;
        double since = -1, blo = 0, bhi = 0, lt = -9, last_fix = -1e9, off = 0, lo = 9, hi = -9, t0 = -1, tlast = 0;
        std::vector<double> err, far_now, range_ok, cut_err;
        int used = 0, all = 0, jumped = 0;
        while (in >> t >> hgt >> tr >> p >> cx >> cy >> bw >> bh >> n >> e >> yaw >> wk >> u1 >> v1 >> u2 >> v2 >> turned >> dist >> down) {
            if (t0 < 0) t0 = t;
            ++all;
            const double x1 = cx - bw / 2, x2 = cx + bw / 2, y1 = cy - bh / 2, y2 = cy + bh / 2;
            const double edge = 3.0, ch = hgt - sh.bias_m();
            const auto r = estimate_range(x1, y1, x2, y2, ch, p, cam, rp);
            const bool whole = y1 > edge && y2 < cam.height - edge && x1 > edge && x2 < cam.width - edge;
            const double s = noise * std::hypot(u2 - u1, v2 - v1) / std::sqrt(2.0);   // so the distance between them spreads by about NOISE
            const double a1 = u1 + s * g(rng), b1 = v1 + s * g(rng), a2 = u2 + s * g(rng), b2 = v2 + s * g(rng);
            const auto inside = [&](double u, double v) { return u > edge && u < cam.width - edge && v > edge && v < cam.height - edge; };
            const bool seen = sp.on && turned <= face && inside(u1, v1) && inside(u2, v2);
            ShoulderFix fix = seen ? shoulder_fix(a1, b1, a2, b2, p, cam, rp.person_height_m, sp) : ShoulderFix{};
            double range = -1.0, chosen = -1.0;
            bool height_too = true;
            if (fix.ok && sh.settled()) {
                const double at = (yaw + bearing_deg((0.5 * (u1 + u2) - 480) / 480, cam, 0.5 * (v1 + v2), p)) * M_PI / 180;
                const double ed = y2 >= cam.height - edge ? ground_range_m(cam.height, ch, p, cam) : -1.0;
                gd = gate.take(t, fix.dist_m, ed > 0 ? ed + rp.feet_offset_m : -1.0, (n - gn) * cos(at) + (e - ge) * sin(at));
                gn = n; ge = e; height_too = gate.as_measured();
            }
            const char* way = "nothing";
            if (fix.ok && sh.settled()) {
                ++used;
                const double h = !height_too ? -1.0 : mid.update(t, shoulder_heights(fix, y2 < cam.height - edge ? y2 : -1.0, p, cam, rp.person_height_m, sp), hgt, ch);
                sh.set_tau(tau_sh);
                if (h > 0) sh.update(t, hgt, h, true, true);
                sh.set_tau(tau_box);
                chosen = h;
                way = h <= 0 ? "too few" : mid.way() == ShoulderHeight::Way::Stand ? "standing" : mid.way() == ShoulderHeight::Way::Feet ? "feet" : "kept";
                range = gd;
                last_fix = t;
            } else if (whole && mode == 3 && sh.settled() && t - last_fix < 5.0) {
                const double pic = VisualHeight::camera_height_m(y1, y2, rp.person_height_m, p, cam);
                if (believable_standing(pic, ch, sp)) sh.update(t, hgt, pic, true, true);
                chosen = pic;
                way = believable_standing(pic, ch, sp) ? "box" : "box refused";
            } else if (whole) {
                const double pic = VisualHeight::camera_height_m(y1, y2, rp.person_height_m, p, cam);
                if (pic > 0) {
                    const double tall = height_range_m(y1, y2, rp.person_height_m, p, cam);
                    const double wide = rp.person_width_m > 0 ? width_range_m(bw, rp.person_width_m, pic, p, cam, 0.55 * 1.72) : -1;
                    if (up.on && r.ground_m > 0) {
                        const double at = (yaw + bearing_deg((cx - 480) / 480, cam, y2, p)) * M_PI / 180;
                        const double byw = rp.person_width_m > 0 ? width_range_m(bw, rp.person_width_m, ch, p, cam, 0.55 * 1.72) : -1;
                        const double near_m = byw > 0 ? std::min(r.ground_m, byw) : r.ground_m;
                        w.update(t, hgt, pic, sh.bias_m(), n + r.ground_m * cos(at), e + r.ground_m * sin(at), n + near_m * cos(at), e + near_m * sin(at),
                                 tall > 0 && wide > 0 ? wide / tall : 0, bh / std::max(1.0, bw));
                        if (w.just_lost()) sh.not_below(w.bias_floor());
                        if (w.lower_m() > 0) sh.not_below(sh.bias_m() + w.lower_m());
                    }
                    sh.update(t, hgt, pic, tall > 0 && wide > 0 && std::fabs(wide - tall) <= 0.2 * tall, w.upright());
                    chosen = pic;
                    way = w.upright() ? "watch, up" : "watch, not";
                }
            }
            if (range < 0 && whole && r.ground_m > 0) {       // as main.cpp takes it
                const double by_feet = r.ground_m + rp.feet_offset_m;
                const double byw = rp.person_width_m > 0 ? width_range_m(bw, rp.person_width_m, ch, p, cam, 0.55 * 1.72) : -1;
                range = r.range_m;
                if (up.on) {
                    const double d = !w.upright() ? distance_not_upright(by_feet, r.height_m, byw, r.source != "disagree")
                                     : far_nearer_by_width(by_feet, byw, up.at_once) ? byw : -1;
                    if (d > 0) range = d;
                }
                if (sp.on && gd > 0 && y2 < cam.height - edge) {
                    const double at = (yaw + bearing_deg((cx - 480) / 480, cam, cy, p)) * M_PI / 180;
                    range = without_shoulders(t - last_fix, mid.way() == ShoulderHeight::Way::Kept,
                                              gd - (n - gn) * cos(at) - (e - ge) * sin(at), byw, range, sp);
                }
            }
            if (w.upright() && r.source == "ground") {
                ws.push_back(width_from_range_m(bw, r.ground_m + 0.3, ch, p, cam, 0.55 * 1.72));
                if (ws.size() > 90) ws.pop_front();
                if (ws.size() >= 20) { std::vector<double> q(ws.begin(), ws.end()); std::nth_element(q.begin(), q.begin() + q.size() / 2, q.end()); rp.person_width_m = q[q.size() / 2]; }
            }
            if (since < 0 || t - tlast > 0.7) since = t;
            const double dt = std::min(t - (tlast ? tlast : t), 0.5);
            tlast = t;
            if (!sh.settled()) continue;
            const double er = hgt - sh.bias_m() - tr;
            if (getenv("TR") && t - lt >= 0.5) {
                lt = t;
                const ShoulderHeights q = shoulder_heights(fix, y2 < cam.height - edge ? y2 : -1.0, p, cam, rp.person_height_m, sp);
                printf("%6.1f down %.2f turned %2.0f dist %5.2f true %5.2f | in use %+5.2f | autopilot %+5.2f | feet %+5.2f standing %+5.2f | chosen %+5.2f %s\n", t, down, turned, dist, tr, er, hgt - tr,
                       q.by_feet_m > 0 ? q.by_feet_m - tr : 0.0, q.standing_m > 0 ? q.standing_m - tr : 0.0, chosen > 0 ? chosen - tr : 0.0, way);
            }
            if (tr > 1.2) err.push_back(std::fabs(er));
            off += std::clamp(0.8 * (er - off), -0.5, 0.5) * dt;
            if (t - t0 > 10 && tr > 1.2) {     // 1.2: not the landing
                const bool seen2 = t - since >= 2.0;
                double &l = seen2 ? lo : blo, &k = seen2 ? hi : bhi;
                l = std::min(l, -off); k = std::max(k, -off);
            }
            if (range > 0 && dist < 3) { ++near_all; near_far += range - dist > 0.5; near_worst = std::max(near_worst, range - dist); }
            if (range > 0 && dist < 8) {
                (whole ? range_ok : cut_err).push_back(std::fabs(range - dist));
                if (whole && dist < 4) { far_now.push_back(range - dist); jumped += range - dist > 1.0; }
            }
        }
        if (err.empty()) continue;
        std::string s = a[f];
        s = s.substr(s.rfind('/') + 1);
        printf("%s height_med %.3f height_p95 %.3f low %.2f high %.2f range_med %.3f range_p95 %.3f far_worst %.2f far_pictures %d cut_med %.3f cut_p95 %.3f used %.2f blind_low %.2f blind_high %.2f near_far %d near_worst %.2f near_all %d\n", s.substr(0, s.size() - 4).c_str(),
               pct(err, .5), pct(err, .95), lo, hi, pct(range_ok, .5), pct(range_ok, .95), far_now.empty() ? 0.0 : *std::max_element(far_now.begin(), far_now.end()), jumped,
               pct(cut_err, .5), pct(cut_err, .95), double(used) / all, blo, bhi, near_far, near_worst, near_all);
    }
}
