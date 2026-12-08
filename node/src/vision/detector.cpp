#include "vision/detector.hpp"

#include <algorithm>
#include <chrono>
#include <cmath>

#include <net.h>  // ncnn (its CMake target adds include/ncnn)
#include <opencv2/imgproc.hpp>

YoloDetector::YoloDetector() = default;
YoloDetector::~YoloDetector() = default;

bool YoloDetector::load(const std::string& dir, int size, int threads)
{
    net_ = std::make_unique<ncnn::Net>();
    net_->opt.num_threads = threads;
    net_->opt.use_vulkan_compute = false;
    size_ = size;
    return net_->load_param((dir + "/model.ncnn.param").c_str()) == 0 &&
           net_->load_model((dir + "/model.ncnn.bin").c_str()) == 0;
}

std::vector<Detection> YoloDetector::detect(const cv::Mat& bgr, double min_score, double nms_iou)
{
    const float scale = std::min(size_ / float(bgr.cols), size_ / float(bgr.rows));
    const int nw = int(bgr.cols * scale + 0.5f), nh = int(bgr.rows * scale + 0.5f);
    const int px = (size_ - nw) / 2, py = (size_ - nh) / 2;
    cv::Mat resized, boxed(size_, size_, CV_8UC3, cv::Scalar(114, 114, 114));
    cv::resize(bgr, resized, cv::Size(nw, nh), 0, 0, cv::INTER_LINEAR);
    resized.copyTo(boxed(cv::Rect(px, py, nw, nh)));

    ncnn::Mat in = ncnn::Mat::from_pixels(boxed.data, ncnn::Mat::PIXEL_BGR2RGB, size_, size_);
    const float norm[3] = {1 / 255.f, 1 / 255.f, 1 / 255.f};
    in.substract_mean_normalize(nullptr, norm);
    ncnn::Extractor ex = net_->create_extractor();
    ex.input("in0", in);
    ncnn::Mat out;
    ex.extract("out0", out);

    std::vector<Detection> dets;
    if (out.h < 5) {
        return dets;
    }
    const float* cx = out.row(0);
    const float* cy = out.row(1);
    const float* w = out.row(2);
    const float* h = out.row(3);
    const float* person = out.row(4);
    for (int i = 0; i < out.w; ++i) {
        if (person[i] < min_score) {
            continue;
        }
        Detection d;
        d.score = person[i];
        d.box = Box::from_centre((cx[i] - px) / scale, (cy[i] - py) / scale, w[i] / scale, h[i] / scale);
        dets.push_back(d);
    }
    std::sort(dets.begin(), dets.end(), [](const Detection& a, const Detection& b) { return a.score > b.score; });
    std::vector<Detection> kept;
    for (const auto& d : dets) {
        bool overlap = false;
        for (const auto& k : kept) {
            if (iou(d.box, k.box) > nms_iou) {
                overlap = true;
                break;
            }
        }
        if (!overlap) {
            kept.push_back(d);
        }
    }
    return kept;
}

ShirtClassifier::ShirtClassifier() = default;
ShirtClassifier::~ShirtClassifier() = default;

bool ShirtClassifier::load(const std::string& dir, int size, int threads, const std::vector<std::string>& classes)
{
    net_ = std::make_unique<ncnn::Net>();
    net_->opt.num_threads = threads;
    net_->opt.use_vulkan_compute = false;
    size_ = size;
    for (int i = 0; i < static_cast<int>(classes.size()); ++i) {
        if (classes[i] == "target") i_target_ = i;
        else if (classes[i] == "not_target") i_not_ = i;
        else if (classes[i] == "cant_tell") i_cant_ = i;
    }
    if (i_target_ < 0 || i_not_ < 0) {
        return false;  // needs at least target and not_target (version 1 and 2 models are two-class)
    }
    return net_->load_param((dir + "/model.ncnn.param").c_str()) == 0 &&
           net_->load_model((dir + "/model.ncnn.bin").c_str()) == 0;
}

IdScores ShirtClassifier::classify(const cv::Mat& bgr, const Box& b) const
{
    IdScores s;
    const auto t0 = std::chrono::steady_clock::now();
    // The person box with 10% margin, clipped to the image.
    const double mx = 0.1 * b.w(), my = 0.1 * b.h();
    const int x1 = std::max(0, int(b.x1 - mx)), y1 = std::max(0, int(b.y1 - my));
    const int x2 = std::min(bgr.cols, int(b.x2 + mx)), y2 = std::min(bgr.rows, int(b.y2 + my));
    if (x2 - x1 < 8 || y2 - y1 < 8) {
        return s;
    }
    cv::Mat crop = bgr(cv::Rect(x1, y1, x2 - x1, y2 - y1));
    const double k = double(size_) / std::min(crop.cols, crop.rows);
    cv::Mat resized;
    cv::resize(crop, resized, cv::Size(std::max(size_, int(crop.cols * k + 0.5)), std::max(size_, int(crop.rows * k + 0.5))),
               0, 0, cv::INTER_LINEAR);
    cv::Mat centre = resized(cv::Rect((resized.cols - size_) / 2, (resized.rows - size_) / 2, size_, size_)).clone();
    ncnn::Mat in = ncnn::Mat::from_pixels(centre.data, ncnn::Mat::PIXEL_BGR2RGB, size_, size_);
    const float norm[3] = {1 / 255.f, 1 / 255.f, 1 / 255.f};
    in.substract_mean_normalize(nullptr, norm);
    ncnn::Extractor ex = net_->create_extractor();
    ex.input("in0", in);
    ncnn::Mat out;
    ex.extract("out0", out);
    const float* p = static_cast<const float*>(out.data);
    const int n = out.w * out.h * out.c;
    auto at = [&](int i) { return (i >= 0 && i < n) ? double(p[i]) : 0.0; };
    const double t = at(i_target_), nt = at(i_not_), c = at(i_cant_);
    const double sum = t + nt + c;
    if (sum > 0) {
        s.p_target = t / sum;
        s.p_not = nt / sum;
        s.p_cant = c / sum;
        s.valid = true;
    }
    last_ms_ = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
    return s;
}
