// One CSV file per run with the columns from SIM_PLAN ("Node CSV columns"). Empty cells for what a given
// setup does not have yet (phase 4 has no detector, so the box and identity columns stay empty).
#pragma once

#include <fstream>
#include <string>

struct LogRow {
    double t_s = 0.0;                // seconds since the node started
    long frame_id = -1;
    double capture_s = -1.0;         // when the frame was captured, node clock; -1 = none
    double detect_done_s = -1.0;
    double command_sent_s = -1.0;
    double box_cx = -1.0, box_cy = -1.0, box_h = -1.0;  // pixels; -1 = no box
    double confidence = -1.0;
    long track_id = -1;
    double identity_score = -1.0;
    std::string identity_mode;
    double error_x = 0.0, error_h = 0.0;
    double yaw_rate_cmd = 0.0, forward_cmd = 0.0;
    std::string state;
    bool sent = false;               // a setpoint went to PX4 this step
    double true_px = -1.0, true_py = -1.0;  // simulation only: true target pixel
    // Turn correction and slow follow (columns added 2026-12-08, after the original ones)
    double error_x_used = 0.0;       // error_x after the turn correction: what the yaw loop used
    double range_m = -1.0;           // last frame's range estimate and where it came from (control/target_geometry)
    std::string range_source;
    double ground_range_m = -1.0, height_range_m = -1.0;
    double follow_range_m = -1.0;    // slow follow: predicted distance now
    double target_along_m_s = 0.0;   // slow follow: target's estimated speed along the view
    bool has_pose = false;           // PX4 local position and heading this step
    double north_m = 0.0, east_m = 0.0, yaw_deg = 0.0;
    // Height and close-follow columns (added 2026-12-09, after the earlier ones; -1 = none)
    double alt_m = -1.0;             // PX4's height above home
    double pitch_deg = 0.0;
    double alt_seen_m = -1.0;        // the height the node works with (PX4's plus any simulated error, less the correction)
    double alt_bias_est_m = 0.0;     // height from the picture: the estimated difference
    double cam_height_pic_m = -1.0;  // the camera's height over the feet read from the last whole box
    double person_width_m = -1.0;    // the learned box width of the person
};

class CsvLog {
public:
    // Opens <dir>/run_<YYYYmmdd_HHMMSS>.csv. Returns false if the file cannot be opened.
    bool open(const std::string& dir);
    void write(const LogRow& r);
    const std::string& path() const { return path_; }

private:
    std::ofstream out_;
    std::string path_;
};
