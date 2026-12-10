// vision_replay: the vision pipeline alone on a video file, without PX4 (offline checks, and the Pi bench).
//
//   vision_replay <config file> video_path=<file> [key=value ...]
//   vision_replay <config file> frame_source=camera [imx500_network=<file.rpk> detector=camera] [duration_s=30]
//
// Writes the same <log>_vision.csv as the node (the per-frame tracks, scores and lock events) and prints a summary.
// Every frame is processed unless video_realtime = true (then frames the pipeline is too slow for are skipped, as with
// a live camera). With frame_source = camera it runs on the Pi camera for duration_s seconds (record_video = path.avi
// keeps the frames it processed, for tools/overlay_run.py).
#include <chrono>
#include <cstdio>
#include <iostream>
#include <thread>

#include "config.hpp"
#include "log/csv_log.hpp"
#include "vision/pipeline.hpp"

int main(int argc, char** argv)
{
    if (argc < 2) {
        std::cerr << "usage: vision_replay <config file> video_path=<file> [key=value ...]\n";
        return 2;
    }
    Config cfg;
    try {
        cfg = Config::load(argv[1]);
        for (int i = 2; i < argc; ++i) {
            const std::string a = argv[i];
            const auto eq = a.find('=');
            if (eq == std::string::npos) {
                throw std::runtime_error("expected key=value, got " + a);
            }
            cfg.set(a.substr(0, eq), a.substr(eq + 1));
        }
    } catch (const std::exception& e) {
        std::cerr << e.what() << "\n";
        return 2;
    }
    const bool camera = cfg.str("frame_source", "") == "camera";
    if (!camera) {
        cfg.set("frame_source", "video");
    }
    if (!cfg.has("video_realtime")) {
        cfg.set("video_realtime", "false");
    }
    using Clock = std::chrono::steady_clock;
    const auto t0 = Clock::now();
    auto now = [t0] { return std::chrono::duration<double>(Clock::now() - t0).count(); };

    CsvLog log;  // only for the file name the vision log is placed next to
    if (!log.open(cfg.str("log_dir", "/tmp/node_logs"))) {
        std::cerr << "cannot open the log directory\n";
        return 1;
    }
    VisionPipeline vision;
    const std::string err = vision.setup(cfg, now, log.path(), cfg.num("lost_stop_s", 3.0));
    if (!err.empty()) {
        std::cerr << "vision: " << err << "\n";
        return 1;
    }
    std::printf("vision: %s\n", vision.describe().c_str());
    vision.set_track_start(0.0);
    vision.start();
    const double duration = cfg.num("duration_s", 30.0);
    while (camera ? now() < duration : !vision.finished()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    vision.stop();
    std::printf("done in %.1f s\n", now());
    return 0;
}
