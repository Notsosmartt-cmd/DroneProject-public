#include "link/px4_link.hpp"

#include <limits>

#include <chrono>
#include <cmath>
#include <iostream>
#include <sstream>
#include <thread>

using namespace mavsdk;

namespace {
void sleep_s(double s) { std::this_thread::sleep_for(std::chrono::duration<double>(s)); }
} // namespace

bool Px4Link::connect(const std::string& url, const std::string& component, double timeout_s)
{
    const auto type = component == "groundstation" ? ComponentType::GroundStation : ComponentType::CompanionComputer;
    mavsdk_ = std::make_unique<Mavsdk>(Mavsdk::Configuration{type});
    const auto result = mavsdk_->add_any_connection(url);
    if (result != ConnectionResult::Success) {
        std::cerr << "connection " << url << " failed: " << result << "\n";
        return false;
    }
    auto sys = mavsdk_->first_autopilot(timeout_s);
    if (!sys) {
        std::cerr << "no autopilot on " << url << " within " << timeout_s << " s\n";
        return false;
    }
    system_ = *sys;
    action_ = std::make_unique<Action>(system_);
    offboard_ = std::make_unique<Offboard>(system_);
    telemetry_ = std::make_unique<Telemetry>(system_);
    mocap_ = std::make_unique<mavsdk::Mocap>(system_);
    tune_ = std::make_unique<mavsdk::Tune>(system_);
    messages_ = std::make_unique<mavsdk::ServerUtility>(system_);
    telemetry_->set_rate_position(10.0);
    // Heading and position for the turn correction and slow follow, sampled by the node's 20 Hz loop.
    telemetry_->set_rate_attitude_euler(50.0);
    telemetry_->set_rate_position_velocity_ned(30.0);
    telemetry_->set_rate_battery(1.0);                     // the flight video's volts (P11); a refusal changes nothing else
    return true;
}

bool Px4Link::pose(double& north_m, double& east_m, double& down_m, double& yaw_deg, double& pitch_deg,
                   double* roll_deg) const
{
    if (!telemetry_) {
        return false;
    }
    const auto att = telemetry_->attitude_euler();
    const auto pv = telemetry_->position_velocity_ned();
    if (std::isnan(att.yaw_deg) || std::isnan(att.pitch_deg) || std::isnan(pv.position.north_m) ||
        std::isnan(pv.position.east_m)) {
        return false;
    }
    north_m = pv.position.north_m;
    east_m = pv.position.east_m;
    down_m = pv.position.down_m;
    yaw_deg = att.yaw_deg;
    pitch_deg = att.pitch_deg;
    if (roll_deg) {
        *roll_deg = att.roll_deg;
    }
    return true;
}

bool Px4Link::send_vision_velocity(double forward_m_s, double right_m_s, double down_m_s, double variance)
{
    if (!mocap_) {
        return false;
    }
    if (!std::isfinite(forward_m_s) || !std::isfinite(right_m_s) || !std::isfinite(down_m_s)) {
        return false;
    }
    const float nan = std::numeric_limits<float>::quiet_NaN();
    mavsdk::Mocap::Odometry o{};
    o.time_usec = 0;
    o.frame_id = mavsdk::Mocap::Odometry::MavFrame::LocalFrd;
    o.position_body = {nan, nan, nan};
    o.q = {nan, nan, nan, nan};
    o.speed_body = {static_cast<float>(forward_m_s), static_cast<float>(right_m_s), static_cast<float>(down_m_s)};
    o.angular_velocity_body = {nan, nan, nan};
    o.pose_covariance.covariance_matrix = {nan};
    std::vector<float> vc(21, nan);
    for (int i : {0, 6, 11}) {
        vc[i] = static_cast<float>(variance);
    }
    for (int i : {1, 2, 7}) {
        vc[i] = 0.0f;
    }
    o.velocity_covariance.covariance_matrix = vc;
    o.estimator_type = mavsdk::Mocap::Odometry::MavEstimatorType::Vio;
    return mocap_->set_odometry(o) == mavsdk::Mocap::Result::Success;
}

void Px4Link::announce(const std::string& text, bool wearer)
{
    using E = mavsdk::Tune::SongElement;
    if (!tune_ || !messages_) {
        return;
    }
    messages_->send_status_text(mavsdk::ServerUtility::StatusTextType::Info, text);
    mavsdk::Tune::TuneDescription d;
    d.tempo = 160;
    d.song_elements = wearer ? std::vector<E>{E::Duration8, E::NoteC, E::NoteE, E::NoteG} : std::vector<E>{E::Duration4, E::NoteC, E::NoteC};
    tune_->play_tune_async(d, [](mavsdk::Tune::Result) {});  // without a buzzer nothing is heard, the message still goes out
}

bool Px4Link::link_ok() const { return system_ && system_->is_connected(); }
bool Px4Link::offboard_active() const { return telemetry_ && telemetry_->flight_mode() == Telemetry::FlightMode::Offboard; }
bool Px4Link::armed() const { return telemetry_ && telemetry_->armed(); }
double Px4Link::ground_speed_m_s() const
{
    if (!telemetry_) {
        return std::numeric_limits<double>::quiet_NaN();
    }
    const auto pv = telemetry_->position_velocity_ned();
    return std::hypot(pv.velocity.north_m_s, pv.velocity.east_m_s);
}
double Px4Link::battery_v() const
{
    if (!telemetry_) {
        return std::numeric_limits<double>::quiet_NaN();
    }
    const double v = telemetry_->battery().voltage_v;
    return v > 1.0 && v < 60.0 ? v : std::numeric_limits<double>::quiet_NaN();   // 65.5: no battery plugged in
}
bool Px4Link::in_air() const { return telemetry_ && telemetry_->in_air(); }
double Px4Link::relative_alt_m() const { return telemetry_ ? telemetry_->position().relative_altitude_m : 0.0; }

std::string Px4Link::flight_mode() const
{
    if (!telemetry_) {
        return "unknown";
    }
    std::ostringstream os;
    os << telemetry_->flight_mode();
    return os.str();
}

bool Px4Link::wait_ready(double timeout_s)
{
    for (double t = 0; t < timeout_s; t += 0.5) {
        if (telemetry_->health_all_ok()) {
            return true;
        }
        sleep_s(0.5);
    }
    return false;
}

bool Px4Link::arm_and_takeoff(double alt_m, double timeout_s)
{
    action_->set_takeoff_altitude(static_cast<float>(alt_m));
    // PX4 counts a ground station as connected only after a few of its heartbeats, so a node acting as the ground
    // station is refused at first ("No connection to the GCS"); retry for up to 10 s (simulation only).
    auto arm = action_->arm();
    for (int i = 0; i < 10 && arm == Action::Result::CommandDenied; ++i) {
        sleep_s(1.0);
        arm = action_->arm();
    }
    if (arm != Action::Result::Success) {
        std::cerr << "arm failed: " << arm << "\n";
        return false;
    }
    const auto takeoff = action_->takeoff();
    if (takeoff != Action::Result::Success) {
        std::cerr << "takeoff failed: " << takeoff << "\n";
        return false;
    }
    for (double t = 0; t < timeout_s; t += 0.5) {
        if (in_air() && relative_alt_m() > 0.9 * alt_m) {
            return true;
        }
        sleep_s(0.5);
    }
    std::cerr << "takeoff did not reach " << alt_m << " m within " << timeout_s << " s\n";
    return false;
}

bool Px4Link::goto_home(double alt_m, double yaw_deg, double timeout_s)
{
    const auto home = telemetry_->home();
    if (std::isnan(home.latitude_deg) || std::isnan(home.absolute_altitude_m)) {
        std::cerr << "no home position\n";
        return false;
    }
    const auto r = action_->goto_location(home.latitude_deg, home.longitude_deg,
                                          static_cast<float>(home.absolute_altitude_m + alt_m),
                                          static_cast<float>(yaw_deg));
    if (r != Action::Result::Success) {
        std::cerr << "goto home failed: " << r << "\n";
        return false;
    }
    for (double t = 0; t < timeout_s; t += 0.25) {
        double n, e, d, y, p;
        if (pose(n, e, d, y, p) && std::hypot(n, e) < 0.5 && std::fabs(std::remainder(y - yaw_deg, 360.0)) < 5.0 &&
            std::fabs(-d - alt_m) < 0.5) {
            return true;
        }
        sleep_s(0.25);
    }
    std::cerr << "did not reach home within " << timeout_s << " s\n";
    return false;
}

bool Px4Link::start_offboard()
{
    // PX4 only accepts Offboard once setpoints are already arriving.
    for (int i = 0; i < 10; ++i) {
        send_velocity(0.0, 0.0);
        sleep_s(0.05);
    }
    const auto r = offboard_->start();
    if (r != Offboard::Result::Success) {
        std::cerr << "offboard start failed: " << r << "\n";
        return false;
    }
    return true;
}

bool Px4Link::send_velocity(double forward_m_s, double yaw_rate_deg_s, double down_m_s, double right_m_s)
{
    if (!offboard_) {
        return false;  // released: never send again in this run
    }
    Offboard::VelocityBodyYawspeed v{};
    v.forward_m_s = static_cast<float>(forward_m_s);
    v.right_m_s = static_cast<float>(right_m_s);
    v.down_m_s = static_cast<float>(down_m_s);
    v.yawspeed_deg_s = static_cast<float>(yaw_rate_deg_s);
    return offboard_->set_velocity_body(v) == Offboard::Result::Success;
}

bool Px4Link::send_position(double north_m, double east_m, double down_m, double yaw_deg, double vn_m_s, double ve_m_s)
{
    if (!offboard_) {
        return false;  // released: never send again in this run
    }
    Offboard::PositionNedYaw p{};
    p.north_m = static_cast<float>(north_m);
    p.east_m = static_cast<float>(east_m);
    p.down_m = static_cast<float>(down_m);
    p.yaw_deg = static_cast<float>(yaw_deg);
    Offboard::VelocityNedYaw v{};
    v.north_m_s = static_cast<float>(vn_m_s);
    v.east_m_s = static_cast<float>(ve_m_s);
    v.down_m_s = 0.0f;
    v.yaw_deg = static_cast<float>(yaw_deg);
    return offboard_->set_position_velocity_ned(p, v) == Offboard::Result::Success;
}

void Px4Link::stop_offboard()
{
    if (offboard_) {
        offboard_->stop();
    }
    release();
}

void Px4Link::release()
{
    offboard_.reset();
}

void Px4Link::resume()
{
    if (!offboard_ && system_) {
        offboard_ = std::make_unique<Offboard>(system_);
    }
}
