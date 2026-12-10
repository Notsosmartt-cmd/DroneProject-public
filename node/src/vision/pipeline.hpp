// The vision pipeline (SIM_PLAN phase 6): frame -> detector -> tracker -> identity check -> lock and remember ->
// the locked person's box as a Sighting for the controller. Runs in its own thread; the 20 Hz control loop reads the
// newest result with latest().
//
// Config keys (node/config/*.conf), with defaults:
//   frame_source = gazebo | network | video | camera
//                                        camera_topic (default from world =); network: frame_port = 15560 (the PC's
//                                        frame_sender connects, phase 8); video_path, video_realtime = true;
//                                        camera: the Pi camera through libcamera, keys in vision/camera_source.hpp
//   detector = yolo | truth | camera     detector_model, detector_size = 320, detector_threads = 4,
//                                        detector_min_score = 0.1, detector_resize = letterbox | squeeze (squeeze: the
//                                        whole picture stretched into the square, as the AI Camera's whole-sensor
//                                        window does); truth: truth boxes as detections (when the stock
//                                        detector misses Gazebo's figures), truth_det_noise_px = 0, truth_det_miss = 0;
//                                        camera: the AI Camera's own detections (frame_source = camera with
//                                        imx500_network); frames without a new result are skipped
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
//   evidence_clip = 3, evidence_clip_neg = evidence_clip   a frame's log-odds clipped to +clip / -clip_neg
//   evidence_mode = frame | per_second, evidence_rate_hz = 4   per_second: weight = seconds since the track's last
//                                        answer x rate (proposed 2026-12-08 with cap 20, clip_neg 1.5, drop -6)
//   crossing_doubt = false, crossing_on_iou = 0.1, crossing_off_iou = 0.02   when the locked box has overlapped
//                                        another track's and comes apart, both scores go to the doubt level
//                                        (LockManager::crossing; proposed 2026-12-08, audit finding 52)
//   vision_min_period_s = 0              process at most one frame per this (the Pi's frame rate, phase 7)
//   vision_extra_delay_s = 0             hold each result this long before the controller sees it (the Pi's latency)
//   vision_max_age_s = 0.5               an older result counts as "not seen"
//   blind = start:length,...             seconds after tracking starts: frames treated as empty (target out of view)
//   motion_comp = true                   shift the tracks by the camera's own turn and tilt since the last frame
//                                        (needs set_attitude_source; camera_fx, camera_fy, camera_delay_s as the node)
//   record_video = path.avi              the processed frames, raw (boxes are drawn afterwards: tools/overlay_run.py)
//   sim_noise_sd = 0, sim_noise_seed = 1 simulation only: Gaussian camera noise, levels of 255, added to each processed
//                                        frame before the detector (vision/sim_noise.hpp)
#pragma once

#include <atomic>
#include <fstream>
#include <functional>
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
#include "vision/sim_noise.hpp"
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
    // The drone's heading and pitch (deg) at a node-clock time, for the tracker's camera-motion compensation. Called
    // from the vision thread; set it before start().
    using AttitudeFn = std::function<bool(double t, double& yaw_deg, double& pitch_deg)>;
    void set_attitude_source(AttitudeFn f) { attitude_ = std::move(f); }
    // Ask the lock to doubt a track (LockManager::doubt), applied on the vision thread before its next decision.
    void doubt_lock(int track_id) { doubt_id_ = track_id; }
    std::string describe() const { return describe_; }
    std::string mode() const { return identity_; }
    bool finished() const { return source_ && source_->finished(); }

private:
    void run();
    std::vector<Detection> truth_detections(const std::vector<TruthFigure>& figs);
    IdScores identify(const cv::Mat& bgr, const Track& tr, const std::vector<TruthFigure>& figs);
    // crossing_doubt: watch the locked track's box; when it has overlapped another track's (IoU >= crossing_on_iou)
    // and comes apart again (IoU <= crossing_off_iou), call LockManager::crossing on the two.
    void check_crossing(const std::vector<Track>& tracks);

    NowFn now_;
    std::unique_ptr<FrameSource> source_;
    VideoFrameSource* video_ = nullptr;
    std::unique_ptr<YoloDetector> detector_;
    std::unique_ptr<ShirtClassifier> classifier_;
    std::unique_ptr<TruthSource> truth_;
    std::unique_ptr<cv::VideoWriter> writer_;
    std::string record_path_;
    SimNoise noise_;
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
    AttitudeFn attitude_;
    bool motion_comp_ = true, have_prev_att_ = false;
    double cam_fx_ = 539.94, cam_fy_ = 539.94, cam_delay_s_ = 0.0, prev_yaw_ = 0.0, prev_pitch_ = 0.0;
    std::atomic<double> track_t0_{-1.0};
    std::atomic<int> doubt_id_{-1};
    bool crossing_doubt_ = false;
    double crossing_on_iou_ = 0.1, crossing_off_iou_ = 0.02;
    int crossing_locked_ = -1, crossing_partner_ = -1;

    std::ofstream log_;
    std::thread th_;
    std::atomic<bool> stop_{false};
    mutable std::mutex m_;
    VisionOut out_;
    long recorded_ = 0;
};
