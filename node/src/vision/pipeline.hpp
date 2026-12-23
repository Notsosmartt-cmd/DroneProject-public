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
//                                        classifier_torso_model (empty: off), classifier_torso_size = 128,
//                                        classifier_torso_min_h = 200 px: a box at least this tall is also cut at its
//                                        upper body (rows 0.10-0.58) for the torso classifier; the more certain answer counts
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
//   shoulder_model = (empty: off)        a pose model that finds the followed person's shoulders, on a thread of its own (VisionOut::shoulders;
//                                        control/shoulders.hpp); shoulder_size = 160, shoulder_threads = 1, shoulder_min_h = 120 px
//   shoulder_period_s = 0.13             at most one look per this (with one thread the Pi then loses no picture); shoulder_nice = 10   its thread gives way to the others
#pragma once

#include <array>
#include <map>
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
#include "vision/flight_recorder.hpp"
#include "vision/frame_source.hpp"
#include "vision/ground_flow.hpp"
#include "vision/identity_rules.hpp"
#include "vision/lock.hpp"
#include "vision/rejoin.hpp"
#include "vision/sim_noise.hpp"
#include "vision/box_shift.hpp"
#include "vision/camera_roll.hpp"
#include "vision/tracker.hpp"
#include "vision/truth_source.hpp"

class YoloDetector;
class ShirtClassifier;
class ShoulderFinder;
namespace cv {
class VideoWriter;
}

struct VisionOut {
    Sighting s;
    long seq = -1;
    double capture_s = -1.0;  // node clock: when the frame arrived
    // Nobody followed is in view, and one person is whose top tells nothing (all the others in view are not the wearer): who, where.
    int cand_id = -1;
    int look_id = -1;            // the same, but only just come into view: worth stopping the turn for
    Box cand_box;
    double done_s = -1.0;     // node clock: when the result was ready
    Box box;
    double confidence = -1.0;
    int track_id = -1;
    double evidence = 0.0;
    bool locked = false;
    // L3 (config hold_after_drop_s): not locked, but the track just dropped for "not target" is still there and is
    // turned with (no forward motion) for up to hold_after_drop_s, so a lock that drops at a crossing or a back view
    // can come back on the same person instead of the node stopping 3 s later
    bool held = false;
    // The locked person is out of view and somebody else in it has begun to look like them (evidence over 1, not yet enough
    // to lock): where in the picture. The search turn stops for them instead of sweeping past (problem F17).
    bool maybe = false;
    double maybe_x = 0.0;
    // The wearer is not in view, but somebody is who has not been found to be another: the one most like them, and where in the picture.
    int there_id = -1;
    double there_x = 0.0;
    ShoulderPoints shoulders;     // the newest ones found, of this or an earlier picture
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
    FlightRecorder& recorder() { return recorder_; }     // the two videos of a flight (config flight_videos = a folder)
    // The drone's heading and pitch (deg) at a node-clock time, for the tracker's camera-motion compensation. Called
    // from the vision thread; set it before start().
    using AttitudeFn = std::function<bool(double t, double& yaw_deg, double& pitch_deg)>;
    void set_attitude_source(AttitudeFn f) { attitude_ = std::move(f); }
    // Ground-flow velocity (config ground_flow = true; problem F9): the attitude and the camera's height above the ground
    // at a node-clock time. Set before start(). ground_flow_latest() gives the newest estimate (ok = false while none).
    using GroundFlowSourceFn = std::function<bool(double t, GfAttitude& att, double& height_m)>;
    void set_ground_flow_source(GroundFlowSourceFn f) { gf_source_ = std::move(f); }
    GroundFlowOut ground_flow_latest() const;
    // Frames the ground-flow has worked through, how many gave an estimate, and the time it took in all (ms): for
    // measuring its cost on the Pi.
    struct GfCost {
        long frames = 0, ok = 0;
        double ms = 0.0, ms_max = 0.0;
    };
    GfCost ground_flow_cost() const
    {
        std::lock_guard<std::mutex> lk(gf_m_);
        return gf_cost_;
    }
    bool ground_flow_enabled() const { return static_cast<bool>(gf_); }
    // Ask the lock to doubt a track (LockManager::doubt), applied on the vision thread before its next decision.
    void doubt_lock(int track_id) { doubt_id_ = track_id; }
    // Take this track for the wearer (VisionOut::cand_id; control/find_again.hpp).
    void adopt(int track_id) { adopt_id_ = track_id; }
    std::string describe() const { return describe_; }
    std::string mode() const { return identity_; }
    bool finished() const { return source_ && source_->finished(); }
    bool chip_stats(double& dnn_ms, double& dsp_ms, long& dropped) const { return source_ && source_->chip_stats(dnn_ms, dsp_ms, dropped); }

private:
    void run();
    std::vector<Detection> truth_detections(const std::vector<TruthFigure>& figs);
    IdScores identify(const cv::Mat& bgr, const Track& tr, const std::vector<TruthFigure>& figs);
    // crossing_doubt: watch the locked track's box; when it has overlapped another track's (IoU >= crossing_on_iou)
    // and comes apart again (IoU <= crossing_off_iou), call LockManager::crossing on the two.
    void check_crossing(const std::vector<Track>& tracks);

    NowFn now_;
    std::unique_ptr<FrameSource> source_;
    FlightRecorder recorder_;                            // after source_: it ends first, and it reads from source_
    VideoFrameSource* video_ = nullptr;
    std::unique_ptr<YoloDetector> detector_;
    std::unique_ptr<ShirtClassifier> classifier_;
    std::unique_ptr<ShirtClassifier> torso_classifier_;   // classifier_torso_model (C21): the upper body of a large person
    // shoulder_model: the vision thread leaves the followed person's piece of the newest picture; the shoulder thread takes it when it is free
    std::unique_ptr<ShoulderFinder> shoulder_finder_;
    void look_for_shoulders(const Frame& f, const Track& tr);
    std::thread sh_th_;
    mutable std::mutex sh_m_;
    cv::Mat sh_piece_;
    ShoulderPoints sh_job_, sh_found_;       // the job: the box in the whole picture; its place in the piece: sh_in_piece_
    Box sh_in_piece_;
    bool sh_waiting_ = false;
    long sh_logged_ = -1;
    double sh_min_h_ = 120.0, sh_period_s_ = 0.13, sh_last_rx_ = -1e9;
    int sh_nice_ = 10;
    double shift_tilt_cos_ = 1.0;
    double hold_after_drop_s_ = 0.0, held_since_ = -1.0, last_crossing_t_ = -1e9;
    bool skip_cut_ = false, skip_covered_ = false;
    double skip_edge_px_ = 4.0;
    double part_against_ = 1.0, part_ratio_ = 1.75;   // a box less than this many times as high as wide shows only part of them (whole: 2.0 in mid-step to 3.4)
    double alone_against_ = 1.0;  // identity_alone_against (L20): an answer against the one followed counts this much while nobody else has been in view for 2 s
    double others_seen_s_ = -1e9;
    int held_id_ = -1;
    bool torso_when_unsure_ = true;
    double torso_min_h_ = 200.0, torso_top_ = 0.10, torso_bottom_ = 0.58;
    std::unique_ptr<TruthSource> truth_;
    std::unique_ptr<cv::VideoWriter> writer_;
    std::string record_path_;
    SimNoise noise_;
    Tracker tracker_;
    LockManager lock_;
    Rejoin rejoin_;               // lock_rejoin_s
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
    GroundFlowSourceFn gf_source_;
    std::unique_ptr<GroundFlow> gf_;
    GroundFlowParams gf_params_;
    double gf_pitch_deg_ = 25.0;
    double gf_scale_ = 1.0;
    bool gf_own_thread_ = true;
    bool gf_cam_set_ = false;
    std::vector<Box> gf_people_;
    GfCost gf_cost_;
    std::thread gf_th_;
    CameraRoll roll_;             // camera_roll_deg
    BoxShift box_shift_;          // camera_box_shift (problem D20)
    bool sim_roll_ = false;       // camera_sim_roll: an upright simulated picture turned to what the rolled sensor would give
    void as_the_sensor(Frame& f) const;   // camera_sim_roll
    // The part of the sensor's picture under an upright box, turned upright; box becomes its place in that piece.
    cv::Mat upright_piece(const cv::Mat& raw, Box& box) const;
    std::vector<Detection> detect_on_pi(const cv::Mat& raw);
    int detector_size_ = 320;
    double gf_min_period_s_ = 0.0, gf_last_rx_ = -1.0;
    void run_ground_flow(const Frame& f, const std::vector<Box>& people_full);
    mutable std::mutex gf_m_;
    GroundFlowOut gf_last_;
    bool motion_comp_ = true, have_prev_att_ = false;
    double cam_fx_ = 539.94, cam_fy_ = 539.94, cam_delay_s_ = 0.0, prev_yaw_ = 0.0, prev_pitch_ = 0.0;
    std::atomic<double> track_t0_{-1.0};
    std::atomic<int> doubt_id_{-1};
    bool crossing_doubt_ = false;
    double crossing_on_iou_ = 0.1, crossing_off_iou_ = 0.02;
    // A person whose box is under this share of the locked person's height is far behind them, not crossing in front;
    // their overlap is not a crossing (problem L11, 2026-12-11: a walker 20 m away passing behind the wearer at 9 m set
    // off the doubt and ended two follow runs). 0 = every overlap counts.
    double crossing_min_height_ratio_ = 0.0;
    // The locked track, gone from the picture for at least this long, is matched to a box again (problem L12,
    // 2026-12-11): the box may be someone else, as when the wearer and a look-alike walked out of the picture together
    // and the look-alike came back first and took the track for 7-9 s. Its evidence falls to the doubt level (as
    // doubt()), so a few clear "not target" answers drop it and the wearer's own answers keep it. 0 = off.
    double regain_doubt_s_ = 0.0;
    int regain_track_ = -1;
    double regain_unseen_since_ = -1.0;
    int crossing_locked_ = -1, crossing_partner_ = -1;

    std::ofstream log_;
    std::thread th_;
    std::atomic<bool> stop_{false};
    mutable std::mutex m_;
    mutable VisionOut out_;
    struct Told {
        double cant = 0.0, no = 0.0, since = -1.0, last = -1.0;
        bool tells_nothing = false;        // the latest answer
    };
    std::map<int, Told> told_;             // per track: what the shirt check has answered lately
    std::atomic<int> adopt_id_{-1};
    mutable std::deque<std::pair<double, VisionOut>> held_back_;  // results not yet due (vision_extra_delay_s): when, what
    long recorded_ = 0;
    // kept answers of a recording (vision_answers; vision_replay only)
    void load_answers(const std::string& path);
    void save_answers() const;
    std::string answers_path_;
    std::map<long, std::vector<Detection>> answers_det_;
    std::map<std::array<long, 5>, IdScores> answers_id_;
    bool answers_new_ = false;
};
