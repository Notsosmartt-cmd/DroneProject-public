// The vision pipeline (SIM_PLAN phase 6): frame -> detector -> tracker -> identity check -> lock and remember ->
// the locked person's box as a Sighting for the controller. Runs in its own thread; the 20 Hz control loop reads the
// newest result with latest().
//
// Config keys (node/config/*.conf), with defaults:
//   frame_source = gazebo | network | video
//                                        camera_topic (default from world =); network: frame_port = 15560 (the PC's
//                                        frame_sender connects, phase 8); video_path, video_realtime = true
//   detector = yolo | truth              detector_model, detector_size = 320, detector_threads = 4,
//                                        detector_min_score = 0.1; truth: truth boxes as detections (when the stock
//                                        detector misses Gazebo's figures), truth_det_noise_px = 0, truth_det_miss = 0
//   identity = truth | colour | classifier
//                                        truth: id_front_deg = 60, id_back_deg = 110, id_flip_prob = 0, id_miss_prob = 0
//                                        colour: colour_hue_deg = 225 (royal blue), colour_hue_tol_deg = 25
//                                        classifier: classifier_model, classifier_classes = cant_tell,not_target,target,
//                                        classifier_size = 128
//   truth_port = 15551 (0 = off)         every figure's true box from tools/truth_bridge.py, simulation only;
//                                        truth_bind = 127.0.0.1 (0.0.0.0 when the bridge is on another machine)
//   tracker_high_score = 0.5, tracker_low_score = 0.1, tracker_new_score = 0.6   detector scores the tracker works with
//   lock_on = 4, lock_rival_max = 2, lock_drop_at = -3, evidence_half_life_s = 20, evidence_cap = 8,
//   evidence_ref_hz = 30, evidence_max_weight = 2   (a frame gap longer than 1/ref_hz counts more, up to max_weight)
//   vision_min_period_s = 0              process at most one frame per this (the Pi's frame rate, phase 7)
//   vision_extra_delay_s = 0             hold each result this long before the controller sees it (the Pi's latency)
//   vision_max_age_s = 0.5               an older result counts as "not seen"
//   blind = start:length,...             seconds after tracking starts: frames treated as empty (target out of view)
//   record_video = path.avi              the processed frames, raw (boxes are drawn afterwards: tools/overlay_run.py)
#pragma once

#include <atomic>
#include <fstream>
#include <memory>
#include <mutex>
#include <random>
#include <string>
#include <thread>
#include <vector>

#include "config.hpp"
#include "target/sweep_source.hpp"  // Sighting
#include "vision/frame_source.hpp"
#include "vision/identity_rules.hpp"
#include "vision/lock.hpp"
#include "vision/tracker.hpp"
#include "vision/truth_source.hpp"

class YoloDetector;
class ShirtClassifier;
namespace cv {
class VideoWriter;
}

struct VisionOut {
    Sighting s;
    long seq = -1;
    double capture_s = -1.0;  // node clock: when the frame arrived
    double done_s = -1.0;     // node clock: when the result was ready
    Box box;
    double confidence = -1.0;
    int track_id = -1;
    double evidence = 0.0;
    bool locked = false;
    double true_u = -1.0, true_v = -1.0;  // simulation: the target's true box centre in this frame
};

class VisionPipeline {
public:
    VisionPipeline();
    ~VisionPipeline();
    // Reads the config, loads the models, opens the frame source and the log (<node log>_vision.csv).
    // Returns an empty string on success, else what went wrong.
    std::string setup(const Config& cfg, NowFn now, const std::string& node_log_path, double lost_stop_s);
    void start();
    void stop();
    VisionOut latest(double now) const;
    void set_track_start(double t) { track_t0_ = t; }
    std::string describe() const { return describe_; }
    std::string mode() const { return identity_; }
    bool finished() const { return source_ && source_->finished(); }

private:
    void run();
    std::vector<Detection> truth_detections(const std::vector<TruthFigure>& figs);
    IdScores identify(const cv::Mat& bgr, const Track& tr, const std::vector<TruthFigure>& figs);

    NowFn now_;
    std::unique_ptr<FrameSource> source_;
    VideoFrameSource* video_ = nullptr;
    std::unique_ptr<YoloDetector> detector_;
    std::unique_ptr<ShirtClassifier> classifier_;
    std::unique_ptr<TruthSource> truth_;
    std::unique_ptr<cv::VideoWriter> writer_;
    std::string record_path_;
    Tracker tracker_;
    LockManager lock_;
    TruthIdParams truth_id_;
    ColourIdParams colour_id_;
    std::mt19937 rng_{12345};
    std::string detector_kind_, identity_, describe_;
    double min_score_ = 0.1, det_noise_px_ = 0, det_miss_ = 0;
    double hue_deg_ = 225, hue_tol_deg_ = 25;
    double min_period_s_ = 0, extra_delay_s_ = 0, max_age_s_ = 0.5;
    double img_w_ = 1280, img_h_ = 960, box_frac_ = 0.35;
    std::vector<std::pair<double, double>> blind_;
    std::atomic<double> track_t0_{-1.0};

    std::ofstream log_;
    std::thread th_;
    std::atomic<bool> stop_{false};
    mutable std::mutex m_;
    VisionOut out_;
    long recorded_ = 0;
};
