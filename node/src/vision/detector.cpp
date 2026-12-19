#include "vision/detector.hpp"

#include <algorithm>
#include <chrono>
#include <cmath>

#include <cerrno>
#include <cstdint>
#include <cstring>
#include <iostream>

#include <sys/socket.h>
#include <sys/time.h>
#include <sys/un.h>
#include <unistd.h>

#include <net.h>  // ncnn (its CMake target adds include/ncnn)
#include <opencv2/imgproc.hpp>

YoloDetector::YoloDetector() = default;
YoloDetector::~YoloDetector()
{
    if (server_ >= 0) {
        close(server_);
    }
}

static bool send_all(int fd, const void* data, std::size_t n)
{
    const char* p = static_cast<const char*>(data);
    while (n > 0) {
        const ssize_t k = ::send(fd, p, n, MSG_NOSIGNAL);
        if (k <= 0) {
            return false;
        }
        p += k;
        n -= static_cast<std::size_t>(k);
    }
    return true;
}

static bool receive_all(int fd, void* data, std::size_t n)
{
    char* p = static_cast<char*>(data);
    while (n > 0) {
        const ssize_t k = ::recv(fd, p, n, 0);
        if (k <= 0) {
            return false;
        }
        p += k;
        n -= static_cast<std::size_t>(k);
    }
    return true;
}

std::string YoloDetector::use_server(const std::string& path)
{
    sockaddr_un a{};
    a.sun_family = AF_UNIX;
    if (path.size() >= sizeof(a.sun_path)) {
        return "detector_server: the path is too long";
    }
    std::memcpy(a.sun_path, path.c_str(), path.size() + 1);
    server_ = socket(AF_UNIX, SOCK_STREAM, 0);
    if (server_ < 0 || connect(server_, reinterpret_cast<sockaddr*>(&a), sizeof(a)) != 0) {
        const std::string why = std::strerror(errno);
        if (server_ >= 0) {
            close(server_);
            server_ = -1;
        }
        return "no detector server at " + path + ": " + why;
    }
    const timeval wait{2, 0};   // the first picture may have to wait for the card to wake up
    setsockopt(server_, SOL_SOCKET, SO_RCVTIMEO, &wait, sizeof(wait));
    setsockopt(server_, SOL_SOCKET, SO_SNDTIMEO, &wait, sizeof(wait));
    std::vector<float> rows;
    return ask_server(cv::Mat(size_, size_, CV_8UC3, cv::Scalar(114, 114, 114)), 0.9, rows) ? "" : "the detector server does not answer";
}

bool YoloDetector::ask_server(const cv::Mat& boxed, double min_score, std::vector<float>& rows)
{
    struct {
        char mark[4];
        std::int32_t size;
        float min_score;
    } head{{'S', 'D', '0', '1'}, size_, static_cast<float>(min_score)};
    std::int32_t n = -1;
    bool ok = boxed.isContinuous() && send_all(server_, &head, sizeof(head)) && send_all(server_, boxed.data, boxed.total() * boxed.elemSize()) &&
              receive_all(server_, &n, sizeof(n)) && n >= 0 && n <= 100000;
    if (ok) {
        rows.resize(static_cast<std::size_t>(n) * 5);
        ok = n == 0 || receive_all(server_, rows.data(), rows.size() * sizeof(float));
    }
    if (!ok) {
        close(server_);
        server_ = -1;
        std::cerr << "detector server lost: the detector on the processor from here on" << std::endl;
    }
    return ok;
}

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
    const float lb = std::min(size_ / float(bgr.cols), size_ / float(bgr.rows));
    const float sx = squeeze_ ? size_ / float(bgr.cols) : lb, sy = squeeze_ ? size_ / float(bgr.rows) : lb;
    const int nw = squeeze_ ? size_ : int(bgr.cols * lb + 0.5f), nh = squeeze_ ? size_ : int(bgr.rows * lb + 0.5f);
    const int px = (size_ - nw) / 2, py = (size_ - nh) / 2;
    cv::Mat resized, boxed(size_, size_, CV_8UC3, cv::Scalar(114, 114, 114));
    cv::resize(bgr, resized, cv::Size(nw, nh), 0, 0, cv::INTER_LINEAR);
    resized.copyTo(boxed(cv::Rect(px, py, nw, nh)));

    std::vector<Detection> dets;
    const auto add = [&](float cx, float cy, float w, float h, float person) {
        Detection d;
        d.score = person;
        d.box = Box::from_centre((cx - px) / sx, (cy - py) / sy, w / sx, h / sy);
        dets.push_back(d);
    };
    std::vector<float> rows;
    if (server_ >= 0 && ask_server(boxed, min_score, rows)) {
        for (std::size_t i = 0; i + 4 < rows.size(); i += 5) {
            add(rows[i], rows[i + 1], rows[i + 2], rows[i + 3], rows[i + 4]);
        }
    } else {
        ncnn::Mat in = ncnn::Mat::from_pixels(boxed.data, ncnn::Mat::PIXEL_BGR2RGB, size_, size_);
        const float norm[3] = {1 / 255.f, 1 / 255.f, 1 / 255.f};
        in.substract_mean_normalize(nullptr, norm);
        ncnn::Extractor ex = net_->create_extractor();
        ex.input("in0", in);
        ncnn::Mat out;
        ex.extract("out0", out);
        if (out.h < 5) {
            return dets;
        }
        const float* person = out.row(4);
        for (int i = 0; i < out.w; ++i) {
            if (person[i] >= min_score) {
                add(out.row(0)[i], out.row(1)[i], out.row(2)[i], out.row(3)[i], person[i]);
            }
        }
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

cv::Mat ShirtClassifier::cut(const cv::Mat& bgr, const Box& b) const
{
    if (centre_crop_) {
        // The earlier cut: the person box with 10% margin, clipped to the image; the shorter side to the input size;
        // the middle kept.
        const double mx = 0.1 * b.w(), my = 0.1 * b.h();
        const int x1 = std::max(0, int(b.x1 - mx)), y1 = std::max(0, int(b.y1 - my));
        const int x2 = std::min(bgr.cols, int(b.x2 + mx)), y2 = std::min(bgr.rows, int(b.y2 + my));
        if (x2 - x1 < 8 || y2 - y1 < 8) {
            return cv::Mat();
        }
        cv::Mat crop = bgr(cv::Rect(x1, y1, x2 - x1, y2 - y1));
        const double k = double(size_) / std::min(crop.cols, crop.rows);
        cv::Mat resized;
        cv::resize(crop, resized,
                   cv::Size(std::max(size_, int(crop.cols * k + 0.5)), std::max(size_, int(crop.rows * k + 0.5))), 0, 0,
                   cv::INTER_LINEAR);
        return resized(cv::Rect((resized.cols - size_) / 2, (resized.rows - size_) / 2, size_, size_)).clone();
    }
    // As the training crops are cut (prepare_v3.py: the detector's box, clipped to the image, padded with grey 114 to
    // a square), then the whole square scaled to the input. Shrinking averages the pixels it covers, as the Python
    // scorer's resize does.
    const int x1 = std::max(0, int(b.x1)), y1 = std::max(0, int(b.y1));
    const int x2 = std::min(bgr.cols, int(b.x2)), y2 = std::min(bgr.rows, int(b.y2));
    if (x2 - x1 < 8 || y2 - y1 < 8) {
        return cv::Mat();
    }
    const int w = x2 - x1, h = y2 - y1, side = std::max(w, h);
    cv::Mat square(side, side, CV_8UC3, cv::Scalar(114, 114, 114));
    bgr(cv::Rect(x1, y1, w, h)).copyTo(square(cv::Rect((side - w) / 2, (side - h) / 2, w, h)));
    cv::Mat out;
    cv::resize(square, out, cv::Size(size_, size_), 0, 0, side > size_ ? cv::INTER_AREA : cv::INTER_LINEAR);
    return out;
}

IdScores ShirtClassifier::classify(const cv::Mat& bgr, const Box& b) const
{
    IdScores s;
    const auto t0 = std::chrono::steady_clock::now();
    const cv::Mat centre = cut(bgr, b);
    if (centre.empty()) {
        return s;
    }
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

ShoulderFinder::ShoulderFinder() = default;
ShoulderFinder::~ShoulderFinder() = default;

bool ShoulderFinder::load(const std::string& dir, int size, int threads)
{
    net_ = std::make_unique<ncnn::Net>();
    net_->opt.num_threads = threads;
    net_->opt.use_vulkan_compute = false;
    net_->opt.openmp_blocktime = 0;   // its helpers go to sleep at once, not after 20 ms of spinning: the shirt check needs the cores
    size_ = size;
    return net_->load_param((dir + "/model.ncnn.param").c_str()) == 0 && net_->load_model((dir + "/model.ncnn.bin").c_str()) == 0;
}

ShoulderPoints ShoulderFinder::find(const cv::Mat& bgr, const Box& b) const
{
    ShoulderPoints s;
    // 5% of the person's height round the box; down to 55% of it, or one and a half times its width if that is more: crouching or behind a
    // wall, 55% of what is left of them would end above their hips
    const double m = 0.05 * b.h();
    const double down = std::max(0.55 * b.h(), std::min(b.h(), 1.5 * b.w()));
    const int x1 = std::max(0, int(b.x1 - m)), y1 = std::max(0, int(b.y1 - m));
    const int x2 = std::min(bgr.cols, int(b.x2 + m)), y2 = std::min(bgr.rows, int(b.y1 + down));
    if (x2 - x1 < 16 || y2 - y1 < 16) {
        return s;
    }
    const int w = x2 - x1, h = y2 - y1, side = std::max(w, h), ox = (side - w) / 2, oy = (side - h) / 2;
    cv::Mat square(side, side, CV_8UC3, cv::Scalar(114, 114, 114)), small;
    bgr(cv::Rect(x1, y1, w, h)).copyTo(square(cv::Rect(ox, oy, w, h)));
    cv::resize(square, small, cv::Size(size_, size_), 0, 0, side > size_ ? cv::INTER_AREA : cv::INTER_LINEAR);
    ncnn::Mat in = ncnn::Mat::from_pixels(small.data, ncnn::Mat::PIXEL_BGR2RGB, size_, size_);
    const float norm[3] = {1 / 255.f, 1 / 255.f, 1 / 255.f};
    in.substract_mean_normalize(nullptr, norm);
    ncnn::Extractor ex = net_->create_extractor();
    ex.input("in0", in);
    ncnn::Mat out;
    ex.extract("out0", out);
    if (out.h != 56 || out.w < 1) {
        return s;
    }
    const float* score = out.row(4);
    const int i = int(std::max_element(score, score + out.w) - score);
    if (score[i] < 0.25f) {
        return s;
    }
    const double k = double(side) / size_;
    const auto point = [&](int n, double& u, double& v) {
        u = out.row(5 + 3 * n)[i] * k - ox + x1;
        v = out.row(6 + 3 * n)[i] * k - oy + y1;
        return double(out.row(7 + 3 * n)[i]);
    };
    double hu1, hv1, hu2, hv2;
    const double c1 = point(5, s.u1, s.v1), c2 = point(6, s.u2, s.v2);   // left and right shoulder; hips 11 and 12
    point(11, hu1, hv1);
    point(12, hu2, hv2);
    s.sure = std::min(c1, c2);
    const double torso = std::hypot(0.5 * (s.u1 + s.u2 - hu1 - hu2), 0.5 * (s.v1 + s.v2 - hv1 - hv2));
    s.wide_over_torso = std::hypot(s.u1 - s.u2, s.v1 - s.v2) / std::max(1.0, torso);
    s.ok = true;
    return s;
}
