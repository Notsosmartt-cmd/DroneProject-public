// Two videos of every flight, from the moment the motors are armed (whoever armed them) until they have been off for a few seconds:
//   clear.ts    every picture of the camera, upright, full size
//   detect.ts   the pictures the detector answered for, half size, with the boxes, the shirt's answers and what the drone is doing
// Encoded by the Pi's own H.264 chip through ffmpeg (MPEG-TS: a file cut off by a pulled battery plays up to the cut), each in a
// thread and a process of its own at low priority. Nothing here can hold up the detector or the follow: when the encoder is
// late, pictures are left out of the video. flight_videos/NNN_date/; the number counts up, because the Pi's clock is wrong without a network.
#pragma once

#include <atomic>
#include <mutex>
#include <string>
#include <sys/types.h>
#include <thread>
#include <vector>

#include <opencv2/core.hpp>

#include "config.hpp"
#include "vision/frame_source.hpp"
#include "vision/types.hpp"

struct MarkedBox {
    Box box;             // upright picture, px
    bool followed = false;
    char answer = '?';   // t target, n not target, c can't tell, ? not asked
    float sure = 0.0F;
    float shirt = -1.0F; // how sure the shirt check is that this is the wearer's shirt, 0 to 1; -1 not asked (the video, P11)
    int id = 0;
};

class FlightRecorder {
public:
    ~FlightRecorder();
    std::string setup(const Config& cfg, FrameSource* source, int roll_deg);     // an error, or empty
    bool on() const { return !dir_.empty(); }
    void armed(bool armed, double t, const std::string& caption);                 // from the main loop, every turn
    void detected(const Frame& f, std::vector<MarkedBox> boxes);                  // from the vision thread, every answered picture
    std::string take_news();                                                      // "recording ...", "saved ...", once each

private:
    struct Encoder {
        pid_t pid = -1;
        int fd = -1;
        std::string path;
        long frames = 0;
    };
    bool open(Encoder& e, const std::string& path, int w, int h, const std::string& rate) const;
    static bool write(Encoder& e, const cv::Mat& i420);
    static void close(Encoder& e);
    cv::Mat upright(const Frame& f) const;                                        // I420, turned upright
    void run_clear();
    void run_marked();
    void begin();
    void end();

    FrameSource* source_ = nullptr;
    std::string dir_, codec_, rate_clear_, rate_marked_, flight_;
    int roll_ = 0;
    double after_s_ = 5.0, min_free_mb_ = 700.0, off_since_ = -1.0;
    std::atomic<bool> going_{false};
    std::atomic<long> clear_n_{0}, marked_n_{0};
    std::thread clear_, marked_, ending_;
    std::mutex m_;
    Frame job_;
    std::vector<MarkedBox> job_boxes_;
    bool waiting_ = false;
    std::string caption_, news_;
};
