#include "control/route.hpp"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <sstream>

namespace {
constexpr double kPi = 3.14159265358979323846;

// Position of the value after "key": in a JSON text, or npos.
std::size_t value_at(const std::string& t, const std::string& key)
{
    const std::size_t k = t.find("\"" + key + "\"");
    if (k == std::string::npos) {
        return std::string::npos;
    }
    const std::size_t colon = t.find(':', k + key.size() + 2);
    return colon == std::string::npos ? colon : colon + 1;
}
} // namespace

std::string Route::load(const std::string& path, Route& out)
{
    std::ifstream f(path);
    if (!f) {
        return "cannot read route file " + path;
    }
    std::stringstream ss;
    ss << f.rdbuf();
    return parse(ss.str(), out);
}

std::string Route::parse(const std::string& t, Route& out)
{
    // A small reader for the one shape of file the planners write; not a general JSON parser.
    std::size_t i = value_at(t, "points");
    if (i == std::string::npos) {
        return "route file has no \"points\"";
    }
    i = t.find('[', i);
    if (i == std::string::npos) {
        return "route \"points\" is not a list";
    }
    std::vector<RoutePoint> pts;
    std::vector<double> pair;
    int depth = 0;
    for (; i < t.size(); ++i) {
        const char c = t[i];
        if (c == '[') {
            ++depth;
            pair.clear();
        } else if (c == ']') {
            if (depth == 2) {
                if (pair.size() < 2) {
                    return "a route point needs x and y";
                }
                RoutePoint p;
                p.north_m = pair[1];  // file: x east, y north
                p.east_m = pair[0];
                pts.push_back(p);
            }
            if (--depth == 0) {
                break;
            }
        } else if (depth == 2 && (c == '-' || c == '+' || c == '.' || (c >= '0' && c <= '9'))) {
            char* end = nullptr;
            pair.push_back(std::strtod(t.c_str() + i, &end));
            i = static_cast<std::size_t>(end - t.c_str()) - 1;
        }
    }
    if (depth != 0) {
        return "route \"points\" list is not closed";
    }
    bool closed = false;
    const std::size_t c = value_at(t, "closed");
    if (c != std::string::npos) {
        const std::size_t v = t.find_first_not_of(" \t\r\n", c);
        closed = v != std::string::npos && t.compare(v, 4, "true") == 0;
    }
    out.set_points(pts, closed);
    if (out.size() < 2) {
        return "a route needs at least two different points";
    }
    const std::size_t h = value_at(t, "height_m");
    if (h != std::string::npos) {
        out.height_m_ = std::strtod(t.c_str() + h, nullptr);
    }
    return "";
}

void Route::set_points(const std::vector<RoutePoint>& pts, bool closed)
{
    pts_.clear();
    for (const auto& p : pts) {
        if (pts_.empty() || std::hypot(p.north_m - pts_.back().north_m, p.east_m - pts_.back().east_m) > 1e-6) {
            pts_.push_back(p);
        }
    }
    if (closed && pts_.size() > 1 &&
        std::hypot(pts_.front().north_m - pts_.back().north_m, pts_.front().east_m - pts_.back().east_m) > 1e-6) {
        pts_.push_back(pts_.front());
    }
    cum_.assign(pts_.size(), 0.0);
    for (std::size_t k = 1; k < pts_.size(); ++k) {
        cum_[k] = cum_[k - 1] + std::hypot(pts_[k].north_m - pts_[k - 1].north_m, pts_[k].east_m - pts_[k - 1].east_m);
    }
    s_ = 0.0;
    engaged_ = false;
}

namespace {
std::size_t leg_index(const std::vector<double>& cum, double s)
{
    // largest k with cum[k] <= s, at most the last leg
    const auto it = std::upper_bound(cum.begin(), cum.end(), s);
    const std::size_t k = it == cum.begin() ? 0 : static_cast<std::size_t>(it - cum.begin()) - 1;
    return std::min(k, cum.size() - 2);
}
} // namespace

RoutePoint Route::at(double s) const
{
    if (pts_.empty()) {
        return {};
    }
    if (pts_.size() == 1) {
        return pts_[0];
    }
    s = std::clamp(s, 0.0, length());
    const std::size_t k = leg_index(cum_, s);
    const double L = cum_[k + 1] - cum_[k];
    const double f = L > 0 ? (s - cum_[k]) / L : 0.0;
    RoutePoint p;
    p.north_m = pts_[k].north_m + f * (pts_[k + 1].north_m - pts_[k].north_m);
    p.east_m = pts_[k].east_m + f * (pts_[k + 1].east_m - pts_[k].east_m);
    return p;
}

double Route::leg_heading_deg(double s) const
{
    if (pts_.size() < 2) {
        return 0.0;
    }
    const std::size_t k = leg_index(cum_, std::clamp(s, 0.0, length()));
    return std::atan2(pts_[k + 1].east_m - pts_[k].east_m, pts_[k + 1].north_m - pts_[k].north_m) * 180.0 / kPi;
}

double Route::project(double north_m, double east_m, double s_from, double s_to, double& dist) const
{
    dist = 1e18;
    double best = s_from;
    if (pts_.size() < 2) {
        return best;
    }
    for (std::size_t k = 0; k + 1 < pts_.size(); ++k) {
        const double a = std::max(cum_[k], s_from), b = std::min(cum_[k + 1], s_to);
        if (a > b) {
            continue;
        }
        const double L = cum_[k + 1] - cum_[k];
        const double dn = L > 0 ? (pts_[k + 1].north_m - pts_[k].north_m) / L : 0.0;
        const double de = L > 0 ? (pts_[k + 1].east_m - pts_[k].east_m) / L : 0.0;
        const double along = cum_[k] + (north_m - pts_[k].north_m) * dn + (east_m - pts_[k].east_m) * de;
        const double s = std::clamp(along, a, b);
        const RoutePoint p = at(s);
        const double d = std::hypot(north_m - p.north_m, east_m - p.east_m);
        if (d < dist) {
            dist = d;
            best = s;
        }
    }
    return best;
}

void Route::engage(double north_m, double east_m, double yaw_deg)
{
    double d = 0.0;
    s_ = project(north_m, east_m, s_, std::min(s_ + p_.resume_window_m, length()), d);
    yaw_cmd_ = yaw_deg;
    engaged_ = true;
}

RouteSetpoint Route::update(double dt, double north_m, double east_m)
{
    RouteSetpoint r;
    if (pts_.size() < 2) {
        r.done = true;
        return r;
    }
    const double L = length();
    // Turn the commanded heading towards the leg the carrot is on, no faster than the yaw cap.
    const double target = leg_heading_deg(s_);
    const double step = p_.max_yaw_rate_deg_s * std::max(dt, 0.0);
    yaw_cmd_ += std::clamp(std::remainder(target - yaw_cmd_, 360.0), -step, step);
    const double yaw_err = std::fabs(std::remainder(target - yaw_cmd_, 360.0));

    RoutePoint c = at(s_);
    const double lead = std::hypot(c.north_m - north_m, c.east_m - east_m);
    double v = std::min(p_.speed_m_s, p_.max_speed_m_s);
    if (yaw_err > p_.turn_slow_deg || lead >= p_.lead_max_m || s_ >= L) {
        v = 0.0;
    }
    const std::size_t k = leg_index(cum_, s_);
    double ds = v * std::max(dt, 0.0);
    if (s_ < cum_[k + 1] && s_ + ds > cum_[k + 1]) {
        ds = cum_[k + 1] - s_;  // stop at the corner; the next steps turn to the next leg first
    }
    s_ = std::min(s_ + ds, L);
    c = at(s_);
    const double h = std::atan2(pts_[k + 1].east_m - pts_[k].east_m, pts_[k + 1].north_m - pts_[k].north_m);
    const double ff = v * std::max(0.0, 1.0 - lead / p_.lead_max_m);  // less push the further the drone lags
    // Never hand PX4 a point more than lead_max_m from the drone: off the route (engaged away from it), the setpoint
    // is on the line to the carrot at that distance, so PX4 rejoins at a walking pace rather than its own top speed.
    const double gap = std::hypot(c.north_m - north_m, c.east_m - east_m);
    const double leash = gap > p_.lead_max_m ? p_.lead_max_m / gap : 1.0;
    r.north_m = north_m + (c.north_m - north_m) * leash;
    r.east_m = east_m + (c.east_m - east_m) * leash;
    r.yaw_deg = std::remainder(yaw_cmd_, 360.0);
    r.vn_m_s = ff * std::cos(h);
    r.ve_m_s = ff * std::sin(h);
    r.speed_m_s = v;
    r.progress_m = s_;
    project(north_m, east_m, 0.0, L, r.cross_track_m);
    const RoutePoint end = pts_.back();
    r.done = s_ >= L - 1e-9 && std::hypot(end.north_m - north_m, end.east_m - east_m) <= p_.arrive_m;
    return r;
}
