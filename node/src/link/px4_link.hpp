// The MAVSDK side: connection, PX4 state, Offboard start and velocity setpoints.
// The connection string comes from the config file, so the same code talks to SITL over UDP,
// or to the Pixhawk over the Pi's serial port, by changing one line.
#pragma once

#include <memory>
#include <string>

#include <mavsdk/mavsdk.hpp>
#include <mavsdk/plugins/action/action.hpp>
#include <mavsdk/plugins/offboard/offboard.hpp>
#include <mavsdk/plugins/telemetry/telemetry.hpp>

class Px4Link {
public:
    // component: "companion" or "groundstation" (how the node introduces itself to PX4).
    bool connect(const std::string& url, const std::string& component, double timeout_s);

    bool link_ok() const;                  // PX4 heartbeats arriving
    bool offboard_active() const;          // PX4 reports Offboard mode
    bool armed() const;
    bool in_air() const;
    double relative_alt_m() const;
    std::string flight_mode() const;

    bool wait_ready(double timeout_s);     // PX4 health checks pass (position estimate and so on)
    bool arm_and_takeoff(double alt_m, double timeout_s);  // simulation only (config auto_takeoff)
    bool start_offboard();                 // streams zero setpoints first, as PX4 requires
    bool send_velocity(double forward_m_s, double yaw_rate_deg_s, double down_m_s = 0.0);
    void stop_offboard();                  // asks PX4 for Hold, then release()
    // Stop all setpoint traffic without asking PX4 for any mode. MAVSDK's Offboard plugin re-sends the last
    // setpoint by itself until stopped (found in phase 4), so not calling send_velocity() is not enough:
    // the plugin is destroyed here. Used when the pilot has taken over, so their mode choice stands.
    void release();
    // Standby only: make a fresh Offboard plugin after release(), so zero setpoints can stream again and the pilot
    // can select Offboard. Call it only once PX4 is out of Offboard.
    void resume();

private:
    std::unique_ptr<mavsdk::Mavsdk> mavsdk_;
    std::shared_ptr<mavsdk::System> system_;
    std::unique_ptr<mavsdk::Action> action_;
    std::unique_ptr<mavsdk::Offboard> offboard_;
    std::unique_ptr<mavsdk::Telemetry> telemetry_;
};
