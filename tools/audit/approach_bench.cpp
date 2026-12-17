// The Pi's own follow, speed limiter and climb rule against a wearer who stops, turns round and walks back, in a second or two for
// hundreds of tries (problem F20, 2026-12-16). One line, no simulator: the drone answers a speed as it does in Gazebo (0.25 s late,
// then 0.5 s lag, fitted on walk5 and walk8 to 0.06 m/s), the pictures come 15 a second, 0.2 s old, the feet leave the picture as with the
// camera as mounted (11.6 degrees down in the hover, the nose up while braking). It ranks settings; what counts is flown in Gazebo.
//   bash tools/audit/approach_bench.sh [key=value ...]
#include <cstdio>
#include <deque>
#include <map>
#include <random>
#include <string>
#include <vector>

#include "control/approach.hpp"
#include "control/carried_range.hpp"
#include "control/controller.hpp"
#include "control/escape_climb.hpp"
#include "control/follow.hpp"

struct Out { double sd = 0, mean = 0; double near = 9, head = 9, band = 0; bool climb = false; double near_at_climb = 9; };
using Keys = std::map<std::string, double>;

static double get(const Keys& k, const char* n, double d) { auto i = k.find(n); return i == k.end() ? d : i->second; }

// kind 0: walks off, turns in turn_s, walks back under the drone. 1: walks off and stands. 2: a corner: along the view it stops for
// turn_s, then goes off at half speed. 3: walks off all the time. 4: stands, then walks at the drone.
static Out fly(const Keys& k, int kind, double speed, double turn_s, unsigned seed)
{
    std::mt19937 g(seed);
    std::normal_distribution<double> n01;
    FollowParams fp;
    fp.standoff_m = 2.5; fp.gain = get(k, "gain", 0.8); fp.deadband_m = 0.05; fp.max_forward_m_s = 2.5; fp.max_backward_m_s = get(k, "back", 2.0);
    fp.feedforward = 1.0; fp.ff_fade_m = get(k, "fade", 0.5); fp.ff_fade_start_m = get(k, "fade_start", 0.3); fp.brake_floor_m = get(k, "floor", 1.3);
    fp.brake_accel_m_s2 = get(k, "brake_accel", 2.0); fp.brake_react_s = get(k, "react", 0.5); fp.brake_closing = get(k, "brake_closing", 1) > 0;
    fp.closing_from_m_s = get(k, "closing_from", 0.2); fp.closing_to_m_s = get(k, "closing_to", 0.8); fp.integral_gain = 0.3;
    fp.fast_window_s = get(k, "fast", 0.5); fp.window_s = get(k, "window", 1.5); fp.max_age_s = 1.0;
    Follow follow(fp);
    ControllerParams cp;
    cp.forward_enabled = true; cp.max_forward_m_s = 2.5; cp.max_backward_m_s = fp.max_backward_m_s; cp.max_forward_accel_m_s2 = 2.0;
    cp.max_unback_accel_m_s2 = get(k, "unback", 0.0);
    cp.max_brake_accel_m_s2 = get(k, "brake", 4.0); cp.brake_filter_tau_s = 0.0; cp.filter_tau_s = 0.2;
    Controller ctl(cp);
    EscapeClimbParams ep;
    ep.near_m = get(k, "near", 0.7); ep.lead_s = get(k, "lead", 0.6); ep.speed_m_s = 3.0; ep.wide_share = 0.25; ep.unseen_s = 3.0;
    ep.own_brake_m_s2 = get(k, "own_brake", 0.0); ep.own_react_s = get(k, "own_react", 0.25);
    EscapeClimb esc(ep);
    CarriedRangeParams crp;
    crp.mistrust = get(k, "mis", 0.0); crp.head_err_m = get(k, "head", 0.0); crp.slowing_s = get(k, "slowing", 0.0);
    CarriedRange car(crp);
    ApproachParams ap;
    ap.lead = get(k, "lead_k", 0.0); ap.lead_out = get(k, "out", 0.0); ap.back_away = get(k, "quick", 0.0); ap.lead_from_m_s = get(k, "from", 0.0); ap.back_from_m_s = get(k, "quick_from", 0.3);
    const double dt = 0.05, sub = 0.01;
    double x = -2.5, v = 0.0, z = 2.0, vz = 0.0, w = 0.0, bias = 0.1 * n01(g), wbias = 1.0 + 0.05 * n01(g), vprev = 0.0, acc = 0.0, slow = 0.0, low = 0.0, phase = 3.0 * n01(g);
    std::deque<std::pair<double, double>> cmds, ups;                         // (time given, speed)
    struct Pic { double t, x, v, d, pitch, off, w, bulge; };
    std::deque<double> tips;                                                // the pitch of the last 0.1 s
    std::deque<Pic> air;
    bool last_cut = false;
    double cut_since = 0.0;
    double next_pic = 0.0, last_seen = 0.0, cmd_now = 0.0, up_now = 0.0;
    Out o;
    const double t_turn = 8.0;
    int in = 0, all = 0, nv = 0;
    double sv = 0, svv = 0;
    for (double t = 0.0; t < 20.0; t += dt) {
        for (double s = 0; s < dt - 1e-9; s += sub) {
            const double T = t + s;
            double vw = 0.0;
            const double after = T - t_turn;
            if (kind == 4) vw = T < t_turn ? 0.0 : -speed;
            else if (T < t_turn) vw = speed * std::min(1.0, T / 0.7);
            else if (kind == 0) vw = after < 0.3 ? speed * (1 - after / 0.3) : after < turn_s ? 0.0 : -speed * std::min(1.0, (after - turn_s) / 0.3);
            else if (kind == 1) vw = after < 0.3 ? speed * (1 - after / 0.3) : 0.0;
            else if (kind == 2) vw = after < 0.3 ? speed * (1 - after / 0.3) : after < turn_s ? 0.0 : 0.5 * speed;
            else vw = get(k, "pause", 0) > 0 && std::fmod(after, 1.6) < 0.3 ? 0.0 : speed;   // pause: the stop-and-go walker of the sets to walk10
            w += vw * sub;
            double u = 0.0, uz = 0.0;
            for (const auto& c : cmds) if (c.first <= T - 0.25) u = c.second;
            for (const auto& c : ups) if (c.first <= T - 0.25) uz = c.second;
            v += sub / 0.5 * (u - v);
            if (T > 6.0) { ++nv; sv += v; svv += v * v; }
            vz += sub / 0.3 * (uz - vz);
            x += v * sub; z += vz * sub;
            acc += 0.1 * ((v - vprev) / sub - acc); vprev = v;
            const double gap = w - x;
            if (T > 4.0 && !(get(k, "to_climb", 0) > 0 && o.climb)) {
                ++all; in += gap >= 1.8 && gap <= 3.2;
                o.near = std::min(o.near, std::fabs(gap));
                if (std::fabs(gap) < 0.7) o.head = std::min(o.head, z - 1.72);
            }
            const double tip = -acc / 9.81 * 57.3;
            tips.push_back(tip);
            if (tips.size() > 10) tips.pop_front();
            // the pitch the node has for a picture is a little old: 1 degree of it is 0.09 m at 2.5 m
            if (T >= next_pic) { air.push_back({T, x, v, gap, tip, tip - tips[tips.size() - 1 - std::min<std::size_t>(tips.size() - 1, (std::size_t)(get(k, "pitch_late", 0.0) * 100 + 0.5))], std::fabs(vw), 1.0 + (kind <= 2 && after > 0.0 && after < turn_s ? get(k, "bulge", 0.7) * std::sin(3.1416 * after / turn_s) : 0.0)}); next_pic += 1.0 / 15; }
        }
        while (cmds.size() > 60) cmds.pop_front();
        while (ups.size() > 60) ups.pop_front();
        const double now = t + dt;
        bool seen_now = now - last_seen < 0.25;
        while (!air.empty() && air.front().t <= now - 0.2) {
            const Pic p = air.front(); air.pop_front();
            const double lens = z + 0.045, bottom = (11.62 + 33.15 - p.pitch) / 57.3, top = (11.62 - 33.15 - p.pitch) / 57.3;
            if (p.d < 0.3 || std::atan2(lens - 1.72, p.d) > bottom - 0.12 || std::atan2(lens - 1.72, p.d) < top) continue;   // not enough of them in view
            last_seen = now; seen_now = true;
            bias += 0.02 * (0.1 * n01(g) * 7 - bias) ;
            const double edge = lens / std::tan(bottom);
            const bool cut = p.d - 0.15 < edge;
            if (cut && !last_cut) cut_since = p.t;
            last_cut = cut;
            low += 0.04 * (get(k, "sink", 0.15) * std::clamp(-p.v / 2.0, 0.0, 1.0) - low);       // flying backwards the height reads low, and the distance short
            // the nearest foot swings to and fro with the steps (0.77 s each in walk8), and what is left hangs together for some 0.3 s
            slow += -slow * 0.2 + get(k, "slow", 0.035) * n01(g);
            const double meas = p.d * (1.0 - low) - 0.17 + get(k, "offset", 0.0) + bias * 0.5 + slow + 0.02 * n01(g) + get(k, "stride", 0.08) * std::min(1.0, p.w / 0.8) * std::sin(6.2832 * p.t / 0.77 + phase) + get(k, "pitch_sign", 1) * p.off * (p.d * p.d + lens * lens) / lens / 57.3;
            double r = car.update(p.t, cut ? -1.0 : meas, p.d * wbias * (1 + 0.04 * n01(g)) / p.bulge, cut ? edge : -1.0, 0.0, p.x, 0.0, cut ? p.d * std::max(0.2, 1.0 + bias / 0.35) : -1.0, lens - 1.72);
            if (!cut) r = meas;
            if (get(k, "short", 0) > 0 && cut) r = p.d - 0.35;                // as it was: the nearest guess, reading short
            Pose at; at.t = p.t; at.north_m = p.x; at.east_m = 0; at.yaw_deg = 0;
            esc.width(p.t, 300.0 / std::max(0.3, p.d) * p.bulge);
            esc.measure(p.t, r, cut ? "carried" : "ground", p.v);
            follow.measure(p.t, r, 0.0, at);
        }
        Pose pn; pn.t = now; pn.north_m = x; pn.east_m = 0; pn.yaw_deg = 0;
        const bool was = esc.active();
        const bool up = esc.update(now, seen_now, v);
        if (up && !was && now > 4.0) { if (!o.climb) o.near_at_climb = w - x; o.climb = true; }
        double f = 0.0;
        double follow_read = -1, follow_along = 0;
        if (seen_now) { const FollowOut fo = follow.command(now, pn, 0.0, esc.closing()); f = fo.forward_m_s; follow_read = fo.range_now_m; follow_along = fo.target_along_m_s; }
        if (seen_now && get(k, "cue", 0) > 0 && follow_read < 4.0 && car.turning(now, get(k, "cue", 0), get(k, "cue_keep", 0.7))) f = std::min(f, -get(k, "cue_back", 0.0));
        if (seen_now) f = back_away(ap, f, esc.theirs(), follow_read, 2.5, fp.gain);
        Command c = ctl.update(0.0, 0.0, dt, &f);
        double send = c.forward_m_s;
        if (get(k, "feet", 0) > 0 && last_cut && now - cut_since >= get(k, "feet_s", 0.0) && follow_read < get(k, "feet_in", 9.0)) send = std::min(0.0, send);
        if (seen_now) send = lag_lead(ap, send, v, cp.max_backward_m_s);
        if (!seen_now) send = cmd_now * 0.9;
        cmd_now = send;
        up_now = up ? -esc.down_speed(z, 2.0) : std::clamp(0.8 * (2.0 - z), -0.5, 0.5);
        if (get(k, "trace", -1) == kind && now > t_turn - 0.6 && now < t_turn + 4.5 && seed == 7)
            std::printf("    %5.2f gap %5.2f | drone %5.2f asked %5.2f (follow %5.2f) | read %5.2f closing %5.2f along %5.2f | %s %s z %.2f\n", now - t_turn, w - x,
                        v, send, f, follow_read, esc.closing(), follow_along, seen_now ? "seen" : "-", up ? "UP" : "", z);
        cmds.emplace_back(now, send); ups.emplace_back(now, up_now);
    }
    o.mean = sv / nv; o.sd = std::sqrt(std::max(0.0, svv / nv - o.mean * o.mean));
    o.band = 100.0 * in / std::max(1, all);
    return o;
}

int main(int argc, char** argv)
{
    Keys k;
    std::string name;
    for (int i = 1; i < argc; ++i) { std::string a = argv[i]; auto e = a.find('='); k[a.substr(0, e)] = std::stod(a.substr(e + 1)); name += a + " "; }
    const char* what[] = {"turns and walks back", "stops and stands", "a corner", "walks on", "stands, then comes"};
    std::printf("%s\n", name.empty() ? "as it is" : name.c_str());
    for (int kind = 0; kind < 5; ++kind) {
        int n = 0, climbs = 0, low = 0; double head = 9, near = 9, band = 0, sd = 0;
        for (double sp : {0.8, 1.0, 1.2, 1.4}) for (double tu : k.count("turn") ? std::vector<double>{k.at("turn")} : std::vector<double>{0.6, 1.0, 1.5}) for (unsigned s = 0; s < 15; ++s) {
            const Out o = fly(k, kind, sp, tu, 100 * s + 7);
            ++n; climbs += o.climb; low += o.head < 1.0; head = std::min(head, o.head); near = std::min(near, o.near); band += o.band; sd += o.sd;
        }
        std::printf("  %-22s climbs %3d%% | in range %3.0f%% | nearest %.2f m | under 1 m over the head %3d%%, least %.2f | speed sd %.2f\n", what[kind], 100 * climbs / n, band / n, near, 100 * low / n, head, sd / n);
    }
}
