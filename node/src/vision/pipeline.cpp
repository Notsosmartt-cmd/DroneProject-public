#include "vision/pipeline.hpp"

#ifdef __linux__
#include <sys/resource.h>
#include <sys/syscall.h>
#include <unistd.h>
#endif

#include <iterator>
#include <algorithm>
#include <fstream>
#include <iomanip>
#include <opencv2/imgproc.hpp>

#include <chrono>
#include <cmath>
#include <cstdio>
#include <sstream>
#include <stdexcept>

#include <opencv2/videoio.hpp>

#include "vision/camera_source.hpp"
#include "vision/detector.hpp"  // torso_colour() needs only OpenCV; the NCNN classes are built with HAVE_NCNN

namespace {
std::vector<std::pair<double, double>> parse_windows(const std::string& spec)
{
    std::vector<std::pair<double, double>> out;
    std::stringstream ss(spec);
    std::string item;
    while (std::getline(ss, item, ',')) {
        const auto c = item.find(':');
        if (c == std::string::npos) {
            continue;
        }
        out.emplace_back(std::stod(item.substr(0, c)), std::stod(item.substr(c + 1)));
    }
    return out;
}

std::vector<std::string> split(const std::string& s, char sep)
{
    std::vector<std::string> out;
    std::stringstream ss(s);
    std::string item;
    while (std::getline(ss, item, sep)) {
        if (!item.empty()) {
            out.push_back(item);
        }
    }
    return out;
}
} // namespace

VisionPipeline::VisionPipeline() = default;

VisionPipeline::~VisionPipeline()
{
    stop();
}

std::string VisionPipeline::setup(const Config& cfg, NowFn now, const std::string& node_log_path, double lost_stop_s)
{
    now_ = now;
    img_w_ = cfg.num("image_width", img_w_);
    img_h_ = cfg.num("image_height", img_h_);
    box_frac_ = cfg.num("box_height_target", box_frac_);
    // The camera's roll (camera_roll.hpp). image_width and image_height are always the upright picture's.
    roll_.deg = static_cast<int>(cfg.num("camera_roll_deg", 0));
    if (roll_.deg != 0 && roll_.deg != 90 && roll_.deg != 180 && roll_.deg != 270) {
        return "camera_roll_deg is 0, 90, 180 or 270";
    }
    if (const std::string wrong = box_shift_.setup(cfg.str("camera_box_shift", "")); !wrong.empty()) {
        return wrong;
    }
    const bool on_side = roll_.deg == 90 || roll_.deg == 270;
    roll_.raw_w = static_cast<int>(on_side ? img_h_ : img_w_);
    roll_.raw_h = static_cast<int>(on_side ? img_w_ : img_h_);
    sim_roll_ = cfg.flag("camera_sim_roll", false);
    detector_size_ = static_cast<int>(cfg.num("detector_size", 320));
    motion_comp_ = cfg.flag("motion_comp", true);
    cam_fx_ = cfg.num("camera_fx", cam_fx_);
    cam_fy_ = cfg.num("camera_fy", cam_fx_);
    // L8: a lens tilted down moves the centre row sideways by cos(tilt) of a level lens's shift when the drone turns
    hold_after_drop_s_ = cfg.num("hold_after_drop_s", 0.0);
    {
        RejoinParams rj;
        rj.window_s = cfg.num("lock_rejoin_s", rj.window_s);
        rejoin_ = Rejoin(rj);
    }
    skip_cut_ = cfg.flag("identity_skip_cut", false);
    skip_covered_ = cfg.flag("identity_skip_covered", false);
    skip_edge_px_ = cfg.num("identity_skip_edge_px", 4.0);
    part_against_ = cfg.num("identity_part_against", 1.0);
    alone_against_ = cfg.num("identity_alone_against", alone_against_);
    part_ratio_ = cfg.num("identity_part_ratio", 1.75);
    shift_tilt_cos_ = cfg.flag("yaw_tilt", false) ? std::cos(-cfg.num("camera_pitch_deg", 0.0) * 3.14159265358979323846 / 180.0) : 1.0;
    cam_delay_s_ = cfg.num("camera_delay_s", 0.0);
    if (cfg.flag("ground_flow", false)) {
        gf_params_.span_s = cfg.num("gf_span_s", gf_params_.span_s);
        gf_min_period_s_ = cfg.num("gf_min_period_s", 0.0);   // simulation: the ground speed at a slower camera's rate
        gf_params_.max_points = static_cast<int>(cfg.num("gf_max_points", gf_params_.max_points));
        gf_scale_ = cfg.num("gf_scale", 1.0);   // track on the frame shrunk by this (0.5: a quarter of the pixels)
        gf_own_thread_ = cfg.flag("gf_own_thread", true);
        gf_params_.box_margin_px = cfg.num("gf_box_margin_px", gf_params_.box_margin_px);
        gf_pitch_deg_ = -cfg.num("camera_pitch_deg", -25.0);   // the config counts down as negative
        gf_ = std::make_unique<GroundFlow>(gf_params_, GfCamera{});   // the camera's centre is set from the first frame
    }

    // Frames
    const std::string fs = cfg.str("frame_source", "gazebo");
    if (fs == "gazebo") {
        const std::string world = cfg.str("world", "shirt_lawn");
        const std::string topic = cfg.str("camera_topic", "/world/" + world +
                                                              "/model/x500_mono_cam_0/link/camera_link/sensor/camera/image");
        source_ = make_gazebo_source(topic, now);
        if (!source_) {
            return "this build has no Gazebo transport library (frame_source = gazebo)";
        }
    } else if (fs == "network") {
        source_ = std::make_unique<NetworkFrameSource>(static_cast<int>(cfg.num("frame_port", 15560)), now);
    } else if (fs == "video") {
        auto v = std::make_unique<VideoFrameSource>(cfg.str("video_path", ""), now, cfg.flag("video_realtime", true));
        video_ = cfg.flag("video_realtime", true) ? nullptr : v.get();
        source_ = std::move(v);
    } else if (fs == "camera") {
        CameraParams cp;
        cp.width = static_cast<int>(cfg.num("camera_width", cp.width));
        cp.height = static_cast<int>(cfg.num("camera_height", cp.height));
        cp.fps = cfg.num("camera_fps", cp.fps);
        cp.network = cfg.str("imx500_network", "");
        cp.decode.person_class = static_cast<int>(cfg.num("imx500_class", 0));
        cp.decode.bbox_xy = cfg.str("imx500_bbox_order", "xy") != "yx";
        cp.decode.bbox_normalized = cfg.flag("imx500_bbox_normalized", false);
        cp.decode.min_score = cfg.num("detector_min_score", min_score_);
        const std::string roi = cfg.str("imx500_roi", "full");
        if (roi != "full" && roi != "square") {
            return "unknown imx500_roi " + roi + " (full | square)";
        }
        cp.square_roi = roi == "square";
        std::string err;
        source_ = make_camera_source(cp, now, err);
        if (!source_) {
            return err;
        }
    } else {
        return "unknown frame_source " + fs + " (gazebo | network | video | camera)";
    }

    // Truth (simulation)
    const int truth_port = static_cast<int>(cfg.num("truth_port", 15551));
    if (truth_port > 0) {
        truth_ = std::make_unique<TruthSource>(truth_port, 5.0, cfg.str("truth_bind", "127.0.0.1"));
        if (!truth_->open()) {
            return "cannot open the truth port " + std::to_string(truth_port);
        }
    }

    // Detector
    detector_kind_ = cfg.str("detector", "yolo");
    min_score_ = cfg.num("detector_min_score", min_score_);
    if (detector_kind_ == "yolo") {
#ifdef HAVE_NCNN
        detector_ = std::make_unique<YoloDetector>();
        const std::string model = cfg.str("detector_model", "");
        if (!detector_->load(model, static_cast<int>(cfg.num("detector_size", 320)),
                             static_cast<int>(cfg.num("detector_threads", 4)))) {
            return "cannot load the detector from " + model;
        }
        const std::string resize = cfg.str("detector_resize", "letterbox");
        if (resize != "letterbox" && resize != "squeeze") {
            return "unknown detector_resize " + resize + " (letterbox | squeeze)";
        }
        detector_->set_squeeze(resize == "squeeze");
        if (const std::string at = cfg.str("detector_server", ""); !at.empty()) {
            if (const std::string wrong = detector_->use_server(at); !wrong.empty()) {
                return wrong;
            }
        }
#else
        return "this build has no NCNN (detector = yolo); use detector = truth";
#endif
    } else if (detector_kind_ == "truth") {
        if (!truth_) {
            return "detector = truth needs truth_port";
        }
        det_noise_px_ = cfg.num("truth_det_noise_px", 0.0);
        det_miss_ = cfg.num("truth_det_miss", 0.0);
    } else if (detector_kind_ == "camera") {
        // frame_source = network: the PC plays the AI Camera and sends the boxes with each picture (frame_sender detector_model=...)
        if (fs != "network" && (fs != "camera" || cfg.str("imx500_network", "").empty())) {
            return "detector = camera needs frame_source = camera and imx500_network (the AI Camera's .rpk), or frame_source = network";
        }
    } else {
        return "unknown detector " + detector_kind_ + " (yolo | truth | camera)";
    }

    // Identity check
    identity_ = cfg.str("identity", "colour");
    if (identity_ == "truth") {
        if (!truth_) {
            return "identity = truth needs truth_port";
        }
        truth_id_.front_deg = cfg.num("id_front_deg", truth_id_.front_deg);
        truth_id_.back_deg = cfg.num("id_back_deg", truth_id_.back_deg);
        truth_id_.flip_prob = cfg.num("id_flip_prob", 0.0);
        truth_id_.miss_prob = cfg.num("id_miss_prob", 0.0);
    } else if (identity_ == "colour") {
        hue_deg_ = cfg.num("colour_hue_deg", hue_deg_);
        hue_tol_deg_ = cfg.num("colour_hue_tol_deg", hue_tol_deg_);
    } else if (identity_ == "classifier") {
#ifdef HAVE_NCNN
        classifier_ = std::make_unique<ShirtClassifier>();
        const std::string crop_mode = cfg.str("classifier_crop", "padded");
        if (crop_mode != "padded" && crop_mode != "centre") {
            return "unknown classifier_crop " + crop_mode + " (padded | centre)";
        }
        classifier_->set_centre_crop(crop_mode == "centre");
        const std::string model = cfg.str("classifier_model", "");
        if (!classifier_->load(model, static_cast<int>(cfg.num("classifier_size", 128)),
                               static_cast<int>(cfg.num("classifier_threads", 2)),
                               split(cfg.str("classifier_classes", "cant_tell,not_target,target"), ','))) {
            return "cannot load the classifier from " + model;
        }
        const std::string torso_model = cfg.str("classifier_torso_model", "");
        if (!torso_model.empty()) {
            torso_classifier_ = std::make_unique<ShirtClassifier>();
            if (!torso_classifier_->load(torso_model, static_cast<int>(cfg.num("classifier_torso_size", 128)),
                                         static_cast<int>(cfg.num("classifier_threads", 2)),
                                         split(cfg.str("classifier_classes", "cant_tell,not_target,target"), ','))) {
                return "cannot load the torso classifier from " + torso_model;
            }
            torso_min_h_ = cfg.num("classifier_torso_min_h", torso_min_h_);
            const std::string tm = cfg.str("classifier_torso_mode", "when_unsure");
            if (tm != "when_unsure" && tm != "more_certain") {
                return "unknown classifier_torso_mode " + tm + " (when_unsure | more_certain)";
            }
            torso_when_unsure_ = tm == "when_unsure";
            torso_top_ = cfg.num("classifier_torso_top", torso_top_);
            torso_bottom_ = cfg.num("classifier_torso_bottom", torso_bottom_);
        }
#else
        return "this build has no NCNN (identity = classifier)";
#endif
    } else {
        return "unknown identity " + identity_ + " (truth | colour | classifier)";
    }

    if (const std::string pose = cfg.str("shoulder_model", ""); !pose.empty()) {
#ifdef HAVE_NCNN
        shoulder_finder_ = std::make_unique<ShoulderFinder>();
        if (!shoulder_finder_->load(pose, static_cast<int>(cfg.num("shoulder_size", 160)), static_cast<int>(cfg.num("shoulder_threads", 1)))) {
            return "cannot load the shoulder model from " + pose;
        }
        sh_min_h_ = cfg.num("shoulder_min_h", sh_min_h_);
        sh_period_s_ = cfg.num("shoulder_period_s", sh_period_s_);
        sh_nice_ = static_cast<int>(cfg.num("shoulder_nice", sh_nice_));
#else
        return "this build has no NCNN (shoulder_model)";
#endif
    }

    TrackerParams tp;
    tp.keep_lost_s = lost_stop_s;
    tp.high_score = cfg.num("tracker_high_score", tp.high_score);
    tp.low_score = cfg.num("tracker_low_score", tp.low_score);
    tp.new_track_score = cfg.num("tracker_new_score", tp.new_track_score);
    tp.cover_share = cfg.num("tracker_cover_share", tp.cover_share);
    tp.cover_min_height = cfg.num("tracker_cover_min_height", tp.cover_min_height);
    tp.cover_guard_s = cfg.num("tracker_cover_guard_s", tp.cover_guard_s);
    tp.first_miss_gate_h = cfg.num("tracker_first_miss_gate_h", tp.first_miss_gate_h);
    tp.same_head = cfg.flag("tracker_same_head", tp.same_head);
    load_answers(cfg.str("vision_answers", ""));
    tp.image_h = cfg.flag("tracker_cut_regain", false) ? cfg.num("image_height", 960.0) : 0.0;
    tp.frame_rate_hz = cfg.num("camera_hz", 30.0);
    tracker_ = Tracker(tp);
    LockParams lp;
    lp.drop_floor = cfg.flag("evidence_drop_floor", false);
    lp.takeover_min_empty_s = cfg.num("takeover_min_empty_s", lp.takeover_min_empty_s);
    lp.takeover_seen_only = cfg.flag("takeover_seen_only", lp.takeover_seen_only);
    lp.doubt_clip_pos = cfg.num("doubt_clip_pos", lp.doubt_clip_pos);
    lp.doubt_window_s = cfg.num("doubt_window_s", lp.doubt_window_s);
    lp.lock_on = cfg.num("lock_on", lp.lock_on);
    lp.rival_max = cfg.num("lock_rival_max", lp.rival_max);
    lp.drop_at = cfg.num("lock_drop_at", lp.drop_at);
    lp.half_life_s = cfg.num("evidence_half_life_s", lp.half_life_s);
    lp.cap = cfg.num("evidence_cap", lp.cap);
    lp.ref_rate_hz = cfg.num("evidence_ref_hz", lp.ref_rate_hz);
    lp.max_weight = cfg.num("evidence_max_weight", lp.max_weight);
    lp.clip = cfg.num("evidence_clip", lp.clip);
    lp.clip_neg = cfg.num("evidence_clip_neg", lp.clip);
    const std::string mode = cfg.str("evidence_mode", "frame");
    if (mode != "frame" && mode != "per_second") {
        throw std::runtime_error("evidence_mode must be frame or per_second, not " + mode);
    }
    lp.per_second = mode == "per_second";
    lp.rate_hz = cfg.num("evidence_rate_hz", lp.rate_hz);
    lp.adopt_trust_max = cfg.num("find_by_place_trust", lp.adopt_trust_max);
    lock_ = LockManager(lp);
    crossing_doubt_ = cfg.flag("crossing_doubt", false);
    crossing_on_iou_ = cfg.num("crossing_on_iou", crossing_on_iou_);
    crossing_off_iou_ = cfg.num("crossing_off_iou", crossing_off_iou_);
    crossing_min_height_ratio_ = cfg.num("crossing_min_height_ratio", crossing_min_height_ratio_);
    regain_doubt_s_ = cfg.num("regain_doubt_s", regain_doubt_s_);

    min_period_s_ = cfg.num("vision_min_period_s", 0.0);
    extra_delay_s_ = cfg.num("vision_extra_delay_s", 0.0);
    max_age_s_ = cfg.num("vision_max_age_s", max_age_s_);
    blind_ = parse_windows(cfg.str("blind", ""));
    record_path_ = cfg.str("record_video", "");
    noise_ = SimNoise(cfg.num("sim_noise_sd", 0.0), static_cast<unsigned>(cfg.num("sim_noise_seed", 1)));

    std::string log_path = node_log_path;
    const auto dot = log_path.rfind(".csv");
    log_path = (dot == std::string::npos ? log_path : log_path.substr(0, dot)) + "_vision.csv";
    log_.open(log_path);
    if (!log_) {
        return "cannot open " + log_path;
    }
    log_.setf(std::ios::fixed);
    log_.precision(3);
    log_ << "t_s,seq,stamp_s,rx_s,done_s,detect_ms,identity_ms,n_det,locked_id,locked_seen,evidence,event,rec_index,"
            "tracks,truth,shoulders,people\n";

    if (const std::string e = recorder_.setup(cfg, source_.get(), roll_.deg); !e.empty()) {
        return e;
    }
    if (!source_->start()) {
        return "cannot start " + source_->describe();
    }
    std::ostringstream d;
    d << source_->describe() << "; detector " << detector_kind_
      << (detector_kind_ == "yolo" ? " " + cfg.str("detector_model", "") + " at " + cfg.str("detector_size", "320") + " " +
                                         cfg.str("detector_resize", "letterbox") +
                                         (cfg.str("detector_server", "").empty() ? "" : " on the graphics card (" + cfg.str("detector_server", "") + ")") : "")
      << "; identity " << identity_ << (shoulder_finder_ ? "; shoulders " + cfg.str("shoulder_model", "") : "") << "; log " << log_path;
    if (min_period_s_ > 0 || extra_delay_s_ > 0) {
        d << "; Pi speed: at most one frame per " << min_period_s_ << " s, " << extra_delay_s_ << " s extra delay";
    }
    if (noise_.active()) {
        d << "; camera noise sd " << noise_.sd() << " levels (simulation)";
    }
    describe_ = d.str();
    return "";
}

void VisionPipeline::start()
{
    th_ = std::thread([this] { run(); });
#ifdef HAVE_NCNN
    if (shoulder_finder_) {
        sh_th_ = std::thread([this] {
#ifdef __linux__
            setpriority(PRIO_PROCESS, static_cast<id_t>(syscall(SYS_gettid)), sh_nice_);   // this thread and its helpers only: the shirt check goes first
#endif
            while (!stop_) {
                cv::Mat piece;
                ShoulderPoints job;
                Box in;
                {
                    std::lock_guard<std::mutex> lk(sh_m_);
                    if (sh_waiting_) {
                        piece = sh_piece_;
                        job = sh_job_;
                        in = sh_in_piece_;
                        sh_waiting_ = false;
                    }
                }
                if (piece.empty()) {
                    std::this_thread::sleep_for(std::chrono::milliseconds(2));
                    continue;
                }
                ShoulderPoints s = shoulder_finder_->find(piece, in);
                const double du = job.box.x1 - in.x1, dv = job.box.y1 - in.y1;
                s.u1 += du; s.u2 += du; s.v1 += dv; s.v2 += dv;
                s.seq = job.seq;
                s.capture_s = job.capture_s;
                s.track_id = job.track_id;
                s.box = job.box;
                std::lock_guard<std::mutex> lk(sh_m_);
                sh_found_ = s;
            }
        });
    }
#endif
    if (gf_ && gf_own_thread_) {
        // Ground-flow at the camera's rate on its own core (finding 126): every frame the source delivers, not only the
        // ones the detector has time for; people's boxes come from the vision thread's latest tracks.
        gf_th_ = std::thread([this] {
            long seq = -1;
            while (!stop_) {
                Frame f;
                if (!source_->latest_gray(f, seq)) {
                    if (source_->finished()) {
                        break;
                    }
                    std::this_thread::sleep_for(std::chrono::milliseconds(2));
                    continue;
                }
                seq = f.seq;
                if (gf_min_period_s_ > 0.0 && f.rx_s - gf_last_rx_ < gf_min_period_s_) {
                    continue;
                }
                gf_last_rx_ = f.rx_s;
                as_the_sensor(f);
                std::vector<Box> people;
                {
                    std::lock_guard<std::mutex> lk(gf_m_);
                    people = gf_people_;
                }
                run_ground_flow(f, people);
            }
        });
    }
}

void VisionPipeline::stop()
{
    stop_ = true;
    if (th_.joinable()) {
        th_.join();
    }
    if (gf_th_.joinable()) {
        gf_th_.join();
    }
    if (sh_th_.joinable()) {
        sh_th_.join();
    }
    if (writer_) {
        writer_->release();
    }
}

VisionOut VisionPipeline::latest(double now) const
{
    std::lock_guard<std::mutex> lk(m_);
    while (!held_back_.empty() && held_back_.front().first <= now) {
        out_ = held_back_.front().second;
        held_back_.pop_front();
    }
    VisionOut o = out_;
    if (o.capture_s < 0 || now - o.capture_s > max_age_s_ + extra_delay_s_) {
        o.s.seen = false;
    }
    return o;
}

std::vector<Detection> VisionPipeline::truth_detections(const std::vector<TruthFigure>& figs)
{
    std::vector<Detection> out;
    std::normal_distribution<double> noise(0.0, det_noise_px_ > 0 ? det_noise_px_ : 1.0);
    std::uniform_real_distribution<double> u(0.0, 1.0);
    for (const auto& f : figs) {
        if (!f.visible || f.covered > 0.6 || f.box.h() < 8) {
            continue;
        }
        if (det_miss_ > 0 && u(rng_) < det_miss_) {
            continue;
        }
        Detection d;
        d.box = f.box;
        if (det_noise_px_ > 0) {
            const double dx = noise(rng_), dy = noise(rng_);
            d.box.x1 += dx;
            d.box.x2 += dx;
            d.box.y1 += dy;
            d.box.y2 += dy;
        }
        d.score = 0.9;
        out.push_back(d);
    }
    return out;
}

namespace {
// OpenCV's code for turning the sensor's picture upright, by the camera's roll; -1 for none.
int upright_code(int roll_deg)
{
    return roll_deg == 90 ? cv::ROTATE_90_COUNTERCLOCKWISE : roll_deg == 180 ? cv::ROTATE_180 : roll_deg == 270 ? cv::ROTATE_90_CLOCKWISE : -1;
}
} // namespace

void VisionPipeline::as_the_sensor(Frame& f) const
{
    if (sim_roll_ && roll_.on() && !f.bgr.empty()) {
        cv::Mat turned;
        cv::rotate(f.bgr, turned, roll_.deg == 90 ? cv::ROTATE_90_CLOCKWISE : roll_.deg == 180 ? cv::ROTATE_180 : cv::ROTATE_90_COUNTERCLOCKWISE);
        f.bgr = turned;
    }
}

cv::Mat VisionPipeline::upright_piece(const cv::Mat& raw, Box& box) const
{
    // whole pixels, a little more than the box, so that what is cut from the piece is what would be cut from the picture
    Box u{std::floor(box.x1) - 0.1 * box.w() - 2, std::floor(box.y1) - 0.1 * box.h() - 2, box.x2 + 0.1 * box.w() + 2, box.y2 + 0.1 * box.h() + 2};
    u.x1 = std::clamp(std::floor(u.x1), 0.0, double(roll_.up_w()));
    u.y1 = std::clamp(std::floor(u.y1), 0.0, double(roll_.up_h()));
    u.x2 = std::clamp(std::ceil(u.x2), 0.0, double(roll_.up_w()));
    u.y2 = std::clamp(std::ceil(u.y2), 0.0, double(roll_.up_h()));
    if (u.x2 - u.x1 < 1 || u.y2 - u.y1 < 1) {
        box = Box{0, 0, 0, 0};
        return cv::Mat(1, 1, CV_8UC3, cv::Scalar(114, 114, 114));
    }
    const Box r = roll_.to_raw(u);
    cv::Mat piece;
    cv::rotate(raw(cv::Rect(int(r.x1), int(r.y1), int(r.x2 - r.x1), int(r.y2 - r.y1))), piece, upright_code(roll_.deg));
    box.x1 -= u.x1;
    box.x2 -= u.x1;
    box.y1 -= u.y1;
    box.y2 -= u.y1;
    return piece;
}

std::vector<Detection> VisionPipeline::detect_on_pi(const cv::Mat& raw)
{
#ifdef HAVE_NCNN
    if (!roll_.on()) {
        return detector_->detect(raw, min_score_);
    }
    // Shrunk to the detector's size first, then turned: 0.1 ms instead of 11 for the whole picture.
    const double k = double(detector_size_) / std::max(raw.cols, raw.rows);
    const bool sq = detector_->squeezed();
    cv::Mat small, up;
    cv::resize(raw, small, sq ? cv::Size(detector_size_, detector_size_) : cv::Size(int(raw.cols * k + 0.5), int(raw.rows * k + 0.5)), 0, 0,
               cv::INTER_LINEAR);
    cv::rotate(small, up, upright_code(roll_.deg));
    auto dets = detector_->detect(up, min_score_);
    const double sx = double(roll_.up_w()) / up.cols, sy = double(roll_.up_h()) / up.rows;
    for (auto& d : dets) {
        d.box = Box{d.box.x1 * sx, d.box.y1 * sy, d.box.x2 * sx, d.box.y2 * sy};
    }
    return dets;
#else
    (void)raw;
    return {};
#endif
}

IdScores VisionPipeline::identify(const cv::Mat& bgr, const Track& tr, const std::vector<TruthFigure>& figs)
{
    if (identity_ == "truth") {
        const TruthFigure* f = match_figure(figs, tr.last_box, 0.3);
        return f ? truth_identity(*f, truth_id_, &rng_) : IdScores{};
    }
    if (identity_ == "colour") {
        Box b = tr.last_box;
        const cv::Mat pic = roll_.on() ? upright_piece(bgr, b) : bgr;
        return colour_identity(torso_colour(pic, b, hue_deg_, hue_tol_deg_), colour_id_);
    }
#ifdef HAVE_NCNN
    if (classifier_) {
        Box b = tr.last_box;
        const cv::Mat pic = roll_.on() ? upright_piece(bgr, b) : bgr;
        const IdScores whole = classifier_->classify(pic, b);
        if (torso_classifier_ && tr.last_box.h() >= torso_min_h_) {
            const IdScores torso = torso_classifier_->classify(pic, torso_box(b, torso_top_, torso_bottom_));
            return torso_when_unsure_ ? torso_when_unsure(whole, torso) : more_certain(whole, torso);
        }
        return whole;
    }
#endif
    return IdScores{};
}

void VisionPipeline::look_for_shoulders(const Frame& f, const Track& tr)
{
    if (f.bgr.empty() || tr.last_box.h() < sh_min_h_ || f.rx_s - sh_last_rx_ < sh_period_s_) {
        return;
    }
    Box in = tr.last_box;
    cv::Mat piece;
    if (roll_.on()) {
        piece = upright_piece(f.bgr, in);
    } else {
        const double mx = 0.05 * in.h() + 2;
        const int x1 = std::clamp(int(in.x1 - mx), 0, f.bgr.cols), y1 = std::clamp(int(in.y1 - mx), 0, f.bgr.rows);
        const int x2 = std::clamp(int(in.x2 + mx), 0, f.bgr.cols), y2 = std::clamp(int(in.y2 + mx), 0, f.bgr.rows);
        if (x2 - x1 < 16 || y2 - y1 < 16) {
            return;
        }
        piece = f.bgr(cv::Rect(x1, y1, x2 - x1, y2 - y1)).clone();   // the picture's buffer may be used again
        in = Box{in.x1 - x1, in.y1 - y1, in.x2 - x1, in.y2 - y1};
    }
    sh_last_rx_ = f.rx_s;
    std::lock_guard<std::mutex> lk(sh_m_);
    sh_piece_ = piece;
    sh_in_piece_ = in;
    sh_job_ = ShoulderPoints{};
    sh_job_.seq = f.seq;
    sh_job_.capture_s = f.rx_s;
    sh_job_.track_id = tr.id;
    sh_job_.box = tr.last_box;
    sh_waiting_ = true;
}

void VisionPipeline::check_crossing(const std::vector<Track>& tracks)
{
    if (!lock_.locked()) {
        crossing_locked_ = crossing_partner_ = -1;
        return;
    }
    const int lid = lock_.locked_id();
    if (lid != crossing_locked_) {
        crossing_locked_ = lid;
        crossing_partner_ = -1;
    }
    const Track* me = tracker_.find(lid);
    if (!me || !me->matched) {
        return;  // no box for the locked track this frame: wait for one before judging overlap
    }
    // the other tracks' boxes: this frame's box, or the predicted one for a track that is hidden in a merged box
    int other = -1;
    double most = 0.0;
    for (const auto& tr : tracks) {
        if (tr.id == lid || (!tr.matched && lock_.was_wearer(tr.id))) {
            continue;  // their own old track, left behind when a wall hid their legs, set off seven alarms in 18 flights (finding 246)
        }
        const Box ob = tr.matched ? tr.last_box : tr.predicted();
        if (crossing_min_height_ratio_ > 0.0 && ob.h() < crossing_min_height_ratio_ * me->last_box.h()) {
            continue;  // far behind the locked person: passing behind, not crossing in front
        }
        const double o = iou(me->last_box, ob);
        if (o > most) {
            most = o;
            other = tr.id;
        }
    }
    if (most >= crossing_on_iou_) {
        crossing_partner_ = other;
    } else if (crossing_partner_ >= 0 && most <= crossing_off_iou_) {
        lock_.crossing(lid, crossing_partner_);
        last_crossing_t_ = now_();
        crossing_partner_ = -1;
    }
}

void VisionPipeline::run()
{
    long last_seq = -1;
    double last_processed_rx = -1e9;
    char num[96];
    while (!stop_) {
        Frame f;
        if (!source_->latest(f, last_seq)) {
            if (source_->finished()) {
                break;
            }
            std::this_thread::sleep_for(std::chrono::milliseconds(2));
            continue;
        }
        last_seq = f.seq;
        if (video_) {
            video_->taken(f.seq);
        }
        if (detector_kind_ == "camera" && !f.has_dets) {
            continue;  // the AI Camera has no new result for this frame (network still loading, or between results)
        }
        if (min_period_s_ > 0 && f.rx_s - last_processed_rx < min_period_s_) {
            continue;  // emulate a slower computer: this frame is never processed
        }
        last_processed_rx = f.rx_s;
        as_the_sensor(f);
        if (noise_.active() && !f.bgr.empty()) {
            cv::Mat noisy = f.bgr.clone();  // the source may still hold the frame's buffer
            noise_.apply(noisy.data, noisy.total() * noisy.elemSize());
            f.bgr = noisy;  // the detector, the classifier and record_video all see the noisy frame
        }

        std::vector<TruthFigure> figs;
        if (truth_) {
            truth_->poll();
            figs = truth_->at(f.stamp_s);
        }
        const double t_track0 = track_t0_;
        bool blind = false;
        for (const auto& [a, len] : blind_) {
            if (t_track0 >= 0 && f.rx_s - t_track0 >= a && f.rx_s - t_track0 < a + len) {
                blind = true;
            }
        }

        const auto t0 = std::chrono::steady_clock::now();
        std::vector<Detection> dets;
        if (!blind) {
            if (detector_kind_ == "truth") {
                dets = truth_detections(figs);
            } else if (detector_kind_ == "camera") {
                dets = f.dets;      // on the sensor's picture
                for (auto& d : dets) {
                    d.box = roll_.to_upright(d.box);
                }
            }
#ifdef HAVE_NCNN
            else if (detector_) {
                const auto known = answers_path_.empty() ? answers_det_.end() : answers_det_.find(f.seq);
                if (known != answers_det_.end()) {
                    dets = known->second;
                } else {
                    dets = detect_on_pi(f.bgr);
                    if (!answers_path_.empty()) {
                        answers_det_[f.seq] = dets;
                        answers_new_ = true;
                    }
                }
            }
#endif
            if (detector_kind_ != "truth") {
                for (auto& d : dets) {
                    d.box = box_shift_.put(d.box, img_h_);      // the chip's boxes sit too high (box_shift.hpp, problem D20); off: unchanged
                }
            }
        }
        const auto t1 = std::chrono::steady_clock::now();
        if (attitude_ && motion_comp_) {
            double yaw = 0, pitch = 0;
            if (attitude_(f.rx_s - cam_delay_s_, yaw, pitch)) {
                if (have_prev_att_) {
                    constexpr double k = 3.14159265358979323846 / 180.0;
                    // Turning right moves the scene left; nose up moves it down.
                    tracker_.shift(-cam_fx_ * shift_tilt_cos_ * std::tan((yaw - prev_yaw_) * k), cam_fy_ * std::tan((pitch - prev_pitch_) * k));
                }
                prev_yaw_ = yaw;
                prev_pitch_ = pitch;
                have_prev_att_ = true;
            } else {
                have_prev_att_ = false;
            }
        }
        const auto& tracks = tracker_.update(dets, f.stamp_s);
        if (gf_ && gf_source_ && !f.bgr.empty()) {
            std::vector<Box> people;
            for (const auto& tr : tracks) {
                people.push_back(tr.matched ? tr.last_box : tr.predicted());
            }
            if (gf_own_thread_) {
                std::lock_guard<std::mutex> lk(gf_m_);
                gf_people_ = std::move(people);   // the ground-flow thread keeps corners off these
            } else {
                run_ground_flow(f, people);
            }
        }
        lock_.tracks_removed(tracker_.removed(), f.stamp_s);
        std::vector<int> alive, matched_ids;
        std::ostringstream tr_log;
        int people = 0;     // people with a box in this picture: what the flight video counts (P11)
        std::vector<MarkedBox> marked;
        // identity_alone_against (L20): on real photos a quarter of the wearer's back views are refused, and the lock let go of them. With
        // others about it has to let go that fast (the clips); with nobody else in view there is nobody to mistake them for
        for (const auto& tr : tracks) {
            if (tr.id != lock_.locked_id() && tr.matched) {
                others_seen_s_ = f.stamp_s;
            }
        }
        const bool alone = lock_.locked_id() >= 0 && f.stamp_s - others_seen_s_ > 2.0;
        for (const auto& tr : tracks) {
            alive.push_back(tr.id);
            if (tr.matched) {
                matched_ids.push_back(tr.id);
            }
            IdScores s;
            // identity_skip_cut (F2): no answer for a box cut by the picture's edge (the close follow's dead stop leaves
            // only head and shoulders at the bottom edge, which the identity check misreads); identity_skip_covered
            // (L5): no answer while a nearer person's box lies over this one (the crop shows the other person)
            const bool cut = skip_cut_ && (tr.last_box.x1 <= skip_edge_px_ || tr.last_box.y1 <= skip_edge_px_ ||
                                           tr.last_box.x2 >= img_w_ - skip_edge_px_ || tr.last_box.y2 >= img_h_ - skip_edge_px_);
            const bool covered = skip_covered_ && tr.covered;
            if (tr.matched && !cut && !covered) {
                if (answers_path_.empty()) {
                    s = identify(f.bgr, tr, figs);
                } else {
                    const Box& q = tr.last_box;
                    const std::array<long, 5> key{f.seq, std::lround(q.x1 * 4), std::lround(q.y1 * 4), std::lround(q.x2 * 4), std::lround(q.y2 * 4)};
                    const auto known = answers_id_.find(key);
                    if (known != answers_id_.end()) {
                        s = known->second;
                    } else {
                        s = identify(f.bgr, tr, figs);
                        answers_id_[key] = s;
                        answers_new_ = true;
                    }
                }
                // identity_part_against (L19): the one followed, most of them behind a wall: the check sees half a person, and its now and then
                // "not target" wore the trust down to a drop in plain view within 25 to 40 s
                const bool part = tr.id == lock_.locked_id() && tr.last_box.h() < part_ratio_ * tr.last_box.w();
                lock_.add_evidence(tr.id, s, f.stamp_s, std::min(part ? part_against_ : 1.0, alone && tr.id == lock_.locked_id() ? alone_against_ : 1.0));
            }
            const Box b = tr.matched ? tr.last_box : tr.predicted();
            std::snprintf(num, sizeof(num), "%d:%.0f:%.0f:%.0f:%.0f:%d:%.2f:", tr.id, b.cx(), b.cy(), b.w(), b.h(),
                          tr.matched ? 1 : 0, lock_.evidence(tr.id));
            tr_log << (tr_log.tellp() > 0 ? "|" : "") << num;
            people += tr.matched ? 1 : 0;
            if (s.valid) {
                Told& q = told_[tr.id];
                const double a = q.since < 0.0 ? 1.0 : 1.0 - std::exp(-std::max(0.0, f.stamp_s - q.last) / 0.4);
                q.since = q.since < 0.0 ? f.stamp_s : q.since;
                q.last = f.stamp_s;
                q.cant += a * (s.p_cant - q.cant);
                q.no += a * (s.p_not - q.no);
                q.tells_nothing = s.p_cant >= 0.5;
                std::snprintf(num, sizeof(num), "%.2f:%.2f:%.2f", s.p_target, s.p_not, s.p_cant);
                tr_log << num;
            } else {
                tr_log << "::";
            }
            if (recorder_.on() && tr.matched) {
                MarkedBox mb;
                mb.box = tr.last_box;
                mb.id = tr.id;
                mb.sure = float(tr.score);
                if (s.valid) {
                    const double top = std::max({s.p_target, s.p_not, s.p_cant});
                    mb.answer = top == s.p_target ? 't' : top == s.p_not ? 'n' : 'c';
                    mb.sure = float(top);
                    mb.shirt = float(s.p_target);
                }
                marked.push_back(mb);
            }
        }
        if (const int d = doubt_id_.exchange(-1); d >= 0) {
            lock_.doubt(d);
        }
        if (const int d = adopt_id_.exchange(-1); d >= 0) {
            const Track* now_locked = tracker_.find(lock_.locked_id());
            const Track* them = tracker_.find(d);
            if (them && them->matched && !(now_locked && now_locked->matched)) {
                lock_.adopt(d);
            }
        }
        if (crossing_doubt_) {
            check_crossing(tracks);
        }
        if (regain_doubt_s_ > 0.0 && lock_.locked()) {
            const int lid = lock_.locked_id();
            if (lid != regain_track_) {
                regain_track_ = lid;
                regain_unseen_since_ = -1.0;
            }
            const Track* me = tracker_.find(lid);
            if (me && !me->matched) {
                if (regain_unseen_since_ < 0.0) {
                    regain_unseen_since_ = f.stamp_s;
                }
            } else if (me && regain_unseen_since_ >= 0.0) {
                if (f.stamp_s - regain_unseen_since_ >= regain_doubt_s_) {
                    lock_.doubt(lid);
                }
                regain_unseen_since_ = -1.0;
            }
        } else {
            regain_track_ = -1;
            regain_unseen_since_ = -1.0;
        }
        lock_.decide(alive, f.stamp_s, &matched_ids);
        {
            std::vector<RejoinTrack> rt;
            for (const auto& tr : tracks) {
                rt.push_back({tr.id, tr.last_box, tr.predicted(), tr.matched, lock_.evidence(tr.id)});
            }
            if (const int n = rejoin_.update(f.stamp_s, lock_.locked_id(), rt); n >= 0) {
                lock_.pass_to(n);
            }
        }
        const auto t2 = std::chrono::steady_clock::now();

        VisionOut o;
        o.seq = f.seq;
        o.capture_s = f.rx_s;
        o.locked = lock_.locked();
        if (o.locked) {
            const Track* tr = tracker_.find(lock_.locked_id());
            if (tr) {
                o.track_id = tr->id;
                o.evidence = lock_.evidence(tr->id);
                if (tr->matched) {
                    o.box = tr->last_box;
                    o.confidence = tr->score;
                    o.s.seen = true;
                    o.s.error_x = (o.box.cx() - img_w_ / 2.0) / (img_w_ / 2.0);
                    const double want = box_frac_ * img_h_;
                    o.s.error_h = (want - o.box.h()) / want;
                    if (shoulder_finder_) {
                        look_for_shoulders(f, *tr);
                    }
                }
            }
        }
        if (o.locked && !o.s.seen) {
            double best = 1.0;
            for (const auto& tr : tracks) {
                if (tr.matched && tr.id != o.track_id && lock_.evidence(tr.id) > best) {
                    best = lock_.evidence(tr.id);
                    o.maybe = true;
                    o.maybe_x = (tr.last_box.cx() - img_w_ / 2.0) / (img_w_ / 2.0);
                }
            }
        }
        for (auto it = told_.begin(); it != told_.end();) {
            it = std::find(alive.begin(), alive.end(), it->first) == alive.end() ? told_.erase(it) : std::next(it);
        }
        if (!o.s.seen) {
            int who = -1, open = 0, look = -1;
            double most = -2.0;
            for (const auto& tr : tracks) {
                if (tr.matched && lock_.evidence(tr.id) > most) {
                    most = lock_.evidence(tr.id);
                    o.there_id = tr.id;
                    o.there_x = (tr.last_box.cx() - img_w_ / 2.0) / (img_w_ / 2.0);
                }
                if (!tr.matched || lock_.evidence(tr.id) <= -3.0) {
                    continue;  // out of view, or found not to be the wearer
                }
                ++open;
                const auto q = told_.find(tr.id);
                if (q != told_.end() && q->second.tells_nothing) {
                    look = tr.id;
                    o.cand_box = tr.last_box;
                }
                if (q != told_.end() && f.stamp_s - q->second.since >= 0.5 && q->second.cant >= 0.6 && q->second.no <= 0.2) {
                    who = tr.id;
                    o.cand_box = tr.last_box;
                }
            }
            o.cand_id = open == 1 ? who : -1;
            o.look_id = open == 1 ? look : -1;
        }
        if (!o.locked && hold_after_drop_s_ > 0.0) {
            const int d = lock_.last_dropped();
            if (d != held_id_) {
                held_id_ = d;
                held_since_ = f.rx_s;
            }
            const Track* tr = d >= 0 ? tracker_.find(d) : nullptr;
            // Never after a crossing (round R017): a drop there may be the tracker having swapped the two people, and
            // holding the dropped track would turn after the wrong one
            if (tr && tr->matched && f.rx_s - held_since_ <= hold_after_drop_s_ && now_() - last_crossing_t_ > 3.0) {
                o.held = true;
                o.track_id = tr->id;
                o.evidence = lock_.evidence(tr->id);
                o.box = tr->last_box;
                o.confidence = tr->score;
                o.s.seen = true;
                o.s.error_x = (o.box.cx() - img_w_ / 2.0) / (img_w_ / 2.0);
                o.s.error_h = 0.0;
            }
        } else if (o.locked) {
            held_id_ = -1;
        }
        if (const TruthFigure* tf = find_target(figs)) {
            o.true_u = tf->box.cx();
            o.true_v = tf->box.cy();
        }

        if (recorder_.on()) {
            for (auto& mb : marked) {
                mb.followed = mb.id == lock_.locked_id() || (o.held && mb.id == o.track_id);
            }
            recorder_.detected(f, std::move(marked));
        }

        // Record the raw frame (boxes are drawn afterwards from this log).
        long rec_index = -1;
        if (!record_path_.empty()) {
            if (!writer_) {
                writer_ = std::make_unique<cv::VideoWriter>(record_path_, cv::VideoWriter::fourcc('M', 'J', 'P', 'G'),
                                                            min_period_s_ > 0 ? 1.0 / min_period_s_ : 30.0, f.bgr.size());
            }
            if (writer_->isOpened()) {
                writer_->write(f.bgr);
                rec_index = recorded_++;
            }
        }

        std::string sh_log;
        if (shoulder_finder_) {
            std::lock_guard<std::mutex> lk(sh_m_);
            o.shoulders = sh_found_;
        }
        if (const ShoulderPoints& q = o.shoulders; q.ok && q.seq != sh_logged_) {
            sh_logged_ = q.seq;
            char b[160];
            std::snprintf(b, sizeof(b), "%ld:%.1f:%.1f:%.1f:%.1f:%.2f:%.2f", q.seq, q.u1, q.v1, q.u2, q.v2, q.sure, q.wide_over_torso);
            sh_log = b;
        }

        // The result is seen vision_extra_delay_s after its picture came, while the next pictures are worked on, as with the
        // camera's chip. (Until 2026-12-16 this thread slept through the delay, so 0.15 s of it also cut 14 looks a second to 7.5.)
        o.done_s = std::max(now_(), f.rx_s + extra_delay_s_);
        {
            std::lock_guard<std::mutex> lk(m_);
            if (extra_delay_s_ > 0) {
                held_back_.emplace_back(o.done_s, o);
            } else {
                out_ = o;
            }
        }

        std::ostringstream truth_log;
        for (const auto& tf : figs) {
            std::snprintf(num, sizeof(num), "%s:%d:%.0f:%.0f:%.0f:%.0f:%.0f:%.2f:%.2f", tf.name.c_str(), tf.visible ? 1 : 0,
                          tf.box.x1, tf.box.y1, tf.box.x2, tf.box.y2, tf.facing_deg, tf.covered, tf.dist_m);
            truth_log << (truth_log.tellp() > 0 ? "|" : "") << num;
        }
        const double det_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
        const double id_ms = std::chrono::duration<double, std::milli>(t2 - t1).count();
        log_ << o.done_s << ',' << f.seq << ',' << f.stamp_s << ',' << f.rx_s << ',' << o.done_s << ',' << det_ms << ','
             << id_ms << ',' << dets.size() << ',' << o.track_id << ',' << (o.s.seen ? 1 : 0) << ',' << o.evidence
             << ',' << lock_.take_event() << ',' << rec_index << ',' << tr_log.str() << ',' << truth_log.str() << ',' << sh_log << ',' << people << '\n';
    }
    log_.flush();
    save_answers();
}

// The detector's and the classifier's answers of a recording kept in a file (vision_answers), so that rules of the tracker
// and the lock can be compared on it in a minute instead of a quarter of an hour. For vision_replay on one clip with one
// detector and one classifier; a file made with others gives their answers.
void VisionPipeline::load_answers(const std::string& path)
{
    answers_path_ = path;
    if (path.empty()) {
        return;
    }
    std::ifstream in(path);
    char kind = 0;
    while (in >> kind) {
        if (kind == 'd') {
            long seq = 0;
            std::size_t n = 0;
            in >> seq >> n;
            auto& v = answers_det_[seq];
            v.resize(n);
            for (auto& d : v) {
                in >> d.box.x1 >> d.box.y1 >> d.box.x2 >> d.box.y2 >> d.score;
            }
        } else {
            std::array<long, 5> k{};
            for (auto& x : k) {
                in >> x;
            }
            IdScores s;
            in >> s.p_target >> s.p_not >> s.p_cant >> s.valid;
            answers_id_[k] = s;
        }
    }
}

void VisionPipeline::save_answers() const
{
    if (answers_path_.empty() || !answers_new_) {
        return;
    }
    std::ofstream out(answers_path_ + ".part");
    out << std::setprecision(17);
    for (const auto& [seq, v] : answers_det_) {
        out << "d " << seq << ' ' << v.size();
        for (const auto& d : v) {
            out << ' ' << d.box.x1 << ' ' << d.box.y1 << ' ' << d.box.x2 << ' ' << d.box.y2 << ' ' << d.score;
        }
        out << '\n';
    }
    for (const auto& [k, s] : answers_id_) {
        out << 'i';
        for (const long x : k) {
            out << ' ' << x;
        }
        out << ' ' << s.p_target << ' ' << s.p_not << ' ' << s.p_cant << ' ' << s.valid << '\n';
    }
    out.close();
    std::rename((answers_path_ + ".part").c_str(), answers_path_.c_str());
}

GroundFlowOut VisionPipeline::ground_flow_latest() const
{
    std::lock_guard<std::mutex> lk(gf_m_);
    return gf_last_;
}

void VisionPipeline::run_ground_flow(const Frame& f, const std::vector<Box>& people_full)
{
    if (!gf_ || !gf_source_ || (f.bgr.empty() && f.gray.empty())) {
        return;
    }
    GfAttitude att;
    double h = 0.0;
    const double t = f.rx_s - cam_delay_s_;
    if (!gf_source_(t, att, h) || h <= 0.3) {
        return;
    }
    const auto work0 = std::chrono::steady_clock::now();
    if (!gf_cam_set_) {
        GfCamera cam;
        cam.f_px = cam_fx_ * gf_scale_;
        cam.cx = img_w_ * gf_scale_ / 2.0;
        cam.cy = img_h_ * gf_scale_ / 2.0;
        cam.pitch_deg = gf_pitch_deg_;
        GroundFlowParams p = gf_params_;
        p.box_margin_px *= gf_scale_;
        gf_ = std::make_unique<GroundFlow>(p, cam);
        gf_cam_set_ = true;
    }
    cv::Mat gray;
    if (f.gray.empty()) {
        cv::cvtColor(f.bgr, gray, cv::COLOR_BGR2GRAY);
    } else {
        gray = f.gray;
    }
    if (gf_scale_ != 1.0) {
        cv::resize(gray, gray, cv::Size(), gf_scale_, gf_scale_, cv::INTER_AREA);
    }
    if (roll_.on()) {
        cv::Mat up;
        cv::rotate(gray, up, upright_code(roll_.deg));
        gray = up;
    }
    std::vector<Box> people;
    people.reserve(people_full.size());
    for (Box b : people_full) {
        b.x1 *= gf_scale_;
        b.y1 *= gf_scale_;
        b.x2 *= gf_scale_;
        b.y2 *= gf_scale_;
        people.push_back(b);
    }
    const GroundFlowOut g = gf_->update(gray, t, att, h, people);
    const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - work0).count();
    std::lock_guard<std::mutex> lk(gf_m_);
    gf_cost_.frames++;
    gf_cost_.ok += g.ok ? 1 : 0;
    gf_cost_.ms += ms;
    gf_cost_.ms_max = std::max(gf_cost_.ms_max, ms);
    if (g.ok) {
        gf_last_ = g;
    }
}
