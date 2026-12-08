#include "link/px4_link.hpp"

#include <chrono>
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
    telemetry_->set_rate_position(10.0);
    return true;
}

bool Px4Link::link_ok() const { return system_ && system_->is_connected(); }
bool Px4Link::offboard_active() const { return telemetry_ && telemetry_->flight_mode() == Telemetry::FlightMode::Offboard; }
bool Px4Link::armed() const { return telemetry_ && telemetry_->armed(); }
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

bool Px4Link::send_velocity(double forward_m_s, double yaw_rate_deg_s, double down_m_s)
{
    if (!offboard_) {
        return false;  // released: never send again in this run
    }
    Offboard::VelocityBodyYawspeed v{};
    v.forward_m_s = static_cast<float>(forward_m_s);
    v.right_m_s = 0.0f;
    v.down_m_s = static_cast<float>(down_m_s);
    v.yawspeed_deg_s = static_cast<float>(yaw_rate_deg_s);
    return offboard_->set_velocity_body(v) == Offboard::Result::Success;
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
