// YOLO person detector through NCNN (Ultralytics NCNN export: input "in0", output "out0" of 84 rows by N anchors:
// box centre x, centre y, width, height in input pixels, then 80 class scores already through a sigmoid).
// Letterboxes to a square with grey 114 padding as Ultralytics does; checked against Ultralytics on the Pi
// (tools/pi_bench/deps_check: same score and box). People only (class 0), then non-maximum suppression.
// One-class exports (5 rows: the fine-tuned person detectors, class 0 "item") are read the same way.
#pragma once

#include <memory>
#include <string>
#include <vector>

#include <opencv2/core.hpp>

#include "vision/identity_rules.hpp"
#include "vision/types.hpp"

namespace ncnn {
class Net;
}

class YoloDetector {
public:
    YoloDetector();
    ~YoloDetector();
    // dir holds model.ncnn.param and model.ncnn.bin. size: the square input the model was exported at.
    bool load(const std::string& dir, int size, int threads);
    std::vector<Detection> detect(const cv::Mat& bgr, double min_score, double nms_iou = 0.45);
    // squeeze: stretch the whole picture into the square without padding, as the AI Camera does with its whole sensor as
    // the inference window (imx500_roi = full); default false: letterbox as Ultralytics does. Config detector_resize.
    void set_squeeze(bool squeeze) { squeeze_ = squeeze; }
    bool squeezed() const { return squeeze_; }
    // Simulation only (config detector_server; tools/sim_detector): the network runs on the PC's graphics card, for several flights at once.
    // path: a Unix socket. It gets the very picture the network here would get and answers with the same raw boxes; all before and after is
    // the code below. Empty string: connected, else what is wrong. When it stops answering, the network here takes over, and says so once.
    std::string use_server(const std::string& path);

private:
    std::unique_ptr<ncnn::Net> net_;
    int size_ = 320;
    bool squeeze_ = false;
    int server_ = -1;
    bool ask_server(const cv::Mat& boxed, double min_score, std::vector<float>& rows);  // rows: cx cy w h score
};

// The shirt classifier (Ultralytics classify export): crop the person, resize the short side to size and cut the
// centre square (Ultralytics' classify transform), RGB / 255. classes: the model's class names in output order.
class ShirtClassifier {
public:
    ShirtClassifier();
    ~ShirtClassifier();
    bool load(const std::string& dir, int size, int threads, const std::vector<std::string>& classes);
    IdScores classify(const cv::Mat& bgr, const Box& b) const;
    double last_ms() const { return last_ms_; }
    // How the box is cut for the classifier. padded (the default): the box as it is, padded with grey to a square
    // and scaled to the input, which is how the training crops are made (sim/shirt_render/effects.square), so the
    // classifier sees the whole person. centre: the box plus a 10% margin, the shorter side scaled to the input and
    // the middle kept, which showed it only the middle third of a standing person (the node's cut until 2026-12-10;
    // kept for comparison: on the same Gazebo frames it turned 96% "can't tell" back views into 50% "not target").
    void set_centre_crop(bool on) { centre_crop_ = on; }
    void set_size_for_tests(int size) { size_ = size; }   // crop_check: the input size without a model
    // The picture the classifier is given for a box (exposed for the unit tests): size x size, BGR.
    cv::Mat cut(const cv::Mat& bgr, const Box& b) const;

private:
    std::unique_ptr<ncnn::Net> net_;
    int size_ = 128;
    bool centre_crop_ = false;
    int i_target_ = -1, i_not_ = -1, i_cant_ = -1;
    mutable double last_ms_ = 0;
};

// The shoulders, from a YOLO pose model (Ultralytics NCNN export: 56 rows by N anchors: box, score, 17 points of x, y, certainty).
// Looks at the upper part of the person only: at 160 px as exact as the whole person at 256 and twice as fast (finding 244).
class ShoulderFinder {
public:
    ShoulderFinder();
    ~ShoulderFinder();
    bool load(const std::string& dir, int size, int threads);
    ShoulderPoints find(const cv::Mat& bgr, const Box& b) const;

private:
    std::unique_ptr<ncnn::Net> net_;
    int size_ = 160;
};

// The torso sample for the colour identity check: the upper torso of the box (avoids the head and the trousers),
// strongly coloured pixels near the hue (degrees, 0-360) counted. OpenCV only (colour.cpp).
ColourStats torso_colour(const cv::Mat& bgr, const Box& b, double hue_deg, double hue_tol_deg, int min_sat = 80,
                         int min_val = 40);
