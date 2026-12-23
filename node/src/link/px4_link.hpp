// The MAVSDK side: connection, PX4 state, Offboard start and velocity setpoints.
// The connection string comes from the config file, so the same code talks to SITL over UDP,
// or to the Pixhawk over the Pi's serial port, by changing one line.
#pragma once

#include <memory>
#include <string>

#include <mavsdk/mavsdk.hpp>
#include <mavsdk/plugins/action/action.hpp>
#include <mavsdk/plugins/mocap/mocap.hpp>
#include <mavsdk/plugins/offboard/offboard.hpp>
#include <mavsdk/plugins/server_utility/server_utility.hpp>
#include <mavsdk/plugins/telemetry/telemetry.hpp>
#include <mavsdk/plugins/tune/tune.hpp>

class Px4Link {
public:
    // component: "companion" or "groundstation" (how the node introduces itself to PX4).
    bool connect(const std::string& url, const std::string& component, double timeout_s);

    bool link_ok() const;                  // PX4 heartbeats arriving
    bool offboard_active() const;          // PX4 reports Offboard mode
    bool armed() const;
    bool in_air() const;
    // A message for QGroundControl and a sound from the Pixhawk's buzzer, if it has one (two notes: ready; three rising: wearer seen).
    void announce(const std::string& text, bool wearer);
    double relative_alt_m() const;
    std::string flight_mode() const;
    // For the flight video only (problem P11): speed over the ground from PX4's estimate, and the battery's voltage; NaN while unknown.
    double ground_speed_m_s() const;
    double battery_v() const;
    // Latest local position (NED, m), heading and pitch (deg). False until PX4 has sent both.
    bool pose(double& north_m, double& east_m, double& down_m, double& yaw_deg, double& pitch_deg,
              double* roll_deg = nullptr) const;
    // Ground-flow velocity to PX4 as MAVLink ODOMETRY (velocity only, body forward-right-down, m/s; problem F9). PX4
    // fuses it with EKF2_EV_CTRL bit 2.
    bool send_vision_velocity(double forward_m_s, double right_m_s, double down_m_s, double variance);

    bool wait_ready(double timeout_s);     // PX4 health checks pass (position estimate and so on)
    bool arm_and_takeoff(double alt_m, double timeout_s);  // simulation only (config auto_takeoff)
    // Simulation only (config start_at_home): fly back over the take-off point at alt_m, facing yaw_deg, so every
    // test run starts from the same place. Waits until within 0.5 m and 5 degrees, or timeout_s.
    bool goto_home(double alt_m, double yaw_deg, double timeout_s);
    bool start_offboard();                 // streams zero setpoints first, as PX4 requires
    bool send_velocity(double forward_m_s, double yaw_rate_deg_s, double down_m_s = 0.0, double right_m_s = 0.0);
    // Route mode: a local NED position and heading, with a horizontal velocity feed-forward (m/s, north and east).
    bool send_position(double north_m, double east_m, double down_m, double yaw_deg, double vn_m_s, double ve_m_s);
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
    std::unique_ptr<mavsdk::Mocap> mocap_;
    std::unique_ptr<mavsdk::Tune> tune_;
    std::unique_ptr<mavsdk::ServerUtility> messages_;
};
