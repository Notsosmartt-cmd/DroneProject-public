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
