// YOLO person detector through NCNN (Ultralytics NCNN export: input "in0", output "out0" of 84 rows by N anchors:
// box centre x, centre y, width, height in input pixels, then 80 class scores already through a sigmoid).
// Letterboxes to a square with grey 114 padding as Ultralytics does; checked against Ultralytics on the Pi
// (tools/pi_bench/deps_check: same score and box). People only (class 0), then non-maximum suppression.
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

private:
    std::unique_ptr<ncnn::Net> net_;
    int size_ = 320;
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

private:
    std::unique_ptr<ncnn::Net> net_;
    int size_ = 128;
    int i_target_ = -1, i_not_ = -1, i_cant_ = -1;
    mutable double last_ms_ = 0;
};

// The torso sample for the colour identity check: the upper torso of the box (avoids the head and the trousers),
// strongly coloured pixels near the hue (degrees, 0-360) counted. OpenCV only (colour.cpp).
ColourStats torso_colour(const cv::Mat& bgr, const Box& b, double hue_deg, double hue_tol_deg, int min_sat = 80,
                         int min_val = 40);
