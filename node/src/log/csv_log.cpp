#include "log/csv_log.hpp"

#include <cstdio>
#include <ctime>
#include <filesystem>

namespace {
std::string cell(double v)
{
    if (v == -1.0) {  // -1 marks "none" in LogRow
        return "";
    }
    char buf[32];
    std::snprintf(buf, sizeof(buf), "%.4f", v);
    return buf;
}
std::string cell(long v) { return v < 0 ? "" : std::to_string(v); }
} // namespace

bool CsvLog::open(const std::string& dir)
{
    std::error_code ec;
    std::filesystem::create_directories(dir, ec);
    char stamp[32];
    const std::time_t now = std::time(nullptr);
    std::strftime(stamp, sizeof(stamp), "%Y%m%d_%H%M%S", std::localtime(&now));
    path_ = dir + "/run_" + stamp + ".csv";
    out_.open(path_);
    if (!out_) {
        return false;
    }
    out_ << "t_s,frame_id,capture_s,detect_done_s,command_sent_s,box_cx,box_cy,box_h,confidence,track_id,"
            "identity_score,identity_mode,error_x,error_h,yaw_rate_cmd_deg_s,forward_cmd_m_s,state,sent,"
            "true_px,true_py,error_x_used,range_m,range_source,ground_range_m,height_range_m,follow_range_m,"
            "target_along_m_s,north_m,east_m,yaw_deg,alt_m,pitch_deg,alt_seen_m,alt_bias_est_m,cam_height_pic_m,"
            "person_width_m\n";
    return true;
}

void CsvLog::write(const LogRow& r)
{
    if (!out_) {
        return;
    }
    out_ << cell(r.t_s) << ',' << cell(r.frame_id) << ',' << cell(r.capture_s) << ',' << cell(r.detect_done_s) << ','
         << cell(r.command_sent_s) << ',' << cell(r.box_cx) << ',' << cell(r.box_cy) << ',' << cell(r.box_h) << ','
         << cell(r.confidence) << ',' << cell(r.track_id) << ',' << cell(r.identity_score) << ',' << r.identity_mode
         << ',' << r.error_x << ',' << r.error_h << ',' << r.yaw_rate_cmd << ',' << r.forward_cmd << ',' << r.state
         << ',' << (r.sent ? 1 : 0) << ',' << cell(r.true_px) << ',' << cell(r.true_py) << ',' << r.error_x_used << ','
         << cell(r.range_m) << ',' << r.range_source << ',' << cell(r.ground_range_m) << ',' << cell(r.height_range_m)
         << ',' << cell(r.follow_range_m) << ',' << r.target_along_m_s << ',';
    if (r.has_pose) {
        out_ << r.north_m << ',' << r.east_m << ',' << r.yaw_deg;
    } else {
        out_ << ",,";
    }
    out_ << ',' << cell(r.alt_m) << ',' << r.pitch_deg << ',' << cell(r.alt_seen_m) << ',' << r.alt_bias_est_m << ','
         << cell(r.cam_height_pic_m) << ',' << cell(r.person_width_m);
    out_ << '\n';
    out_.flush();  // a killed node still leaves its log up to the last step
}
