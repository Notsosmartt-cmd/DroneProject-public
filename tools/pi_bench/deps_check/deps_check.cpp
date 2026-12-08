// Checks that the node's C++ libraries are installed and work on the Pi:
// OpenCV (read and letterbox an image), NCNN (run the INT8 person detector), libcamera (list cameras),
// and MAVSDK (create the object the node uses). Usage: deps_check <model_dir> <image> [runs] [size]
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <string>
#include <vector>

#include <libcamera/libcamera.h>
#include <mavsdk/mavsdk.hpp>
#include <ncnn/net.h>
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>

int main(int argc, char** argv)
{
    if (argc < 3) {
        std::fprintf(stderr, "usage: %s <model_dir> <image> [runs=20] [size=320]\n", argv[0]);
        return 2;
    }
    const std::string dir = argv[1];
    const int runs = argc > 3 ? std::atoi(argv[3]) : 20;
    const int size = argc > 4 ? std::atoi(argv[4]) : 320;

    // MAVSDK: the same configuration the node uses
    mavsdk::Mavsdk mav{mavsdk::Mavsdk::Configuration{mavsdk::ComponentType::CompanionComputer}};
    std::printf("MAVSDK: %s\n", mav.version().c_str());

    // libcamera: list cameras (none until the Camera Module 3 is connected)
    {
        auto cm = std::make_unique<libcamera::CameraManager>();
        if (cm->start() == 0) {
            std::printf("libcamera %s: %zu camera(s)\n", cm->version().c_str(), cm->cameras().size());
            cm->stop();
        } else {
            std::printf("libcamera: camera manager failed to start\n");
        }
    }

    // OpenCV: read and letterbox to size x size with grey 114 padding, as Ultralytics does
    cv::Mat bgr = cv::imread(argv[2]);
    if (bgr.empty()) {
        std::fprintf(stderr, "could not read %s\n", argv[2]);
        return 1;
    }
    const float scale = std::min(size / float(bgr.cols), size / float(bgr.rows));
    const int nw = int(bgr.cols * scale + 0.5f), nh = int(bgr.rows * scale + 0.5f);
    cv::Mat resized, boxed(size, size, CV_8UC3, cv::Scalar(114, 114, 114));
    cv::resize(bgr, resized, cv::Size(nw, nh));
    const int px = (size - nw) / 2, py = (size - nh) / 2;
    resized.copyTo(boxed(cv::Rect(px, py, nw, nh)));
    std::printf("OpenCV %s: image %dx%d -> %dx%d\n", CV_VERSION, bgr.cols, bgr.rows, size, size);

    // NCNN: load and run the detector
    ncnn::Net net;
    net.opt.num_threads = 4;
    net.opt.use_vulkan_compute = false;
    if (net.load_param((dir + "/model.ncnn.param").c_str()) || net.load_model((dir + "/model.ncnn.bin").c_str())) {
        std::fprintf(stderr, "could not load the model in %s\n", dir.c_str());
        return 1;
    }
    ncnn::Mat in = ncnn::Mat::from_pixels(boxed.data, ncnn::Mat::PIXEL_BGR2RGB, size, size);
    const float norm[3] = {1 / 255.f, 1 / 255.f, 1 / 255.f};
    in.substract_mean_normalize(nullptr, norm);

    std::vector<double> ms;
    ncnn::Mat out;
    for (int i = 0; i < runs + 3; ++i) {
        auto t0 = std::chrono::steady_clock::now();
        ncnn::Extractor ex = net.create_extractor();
        ex.input("in0", in);
        ex.extract("out0", out);
        double dt = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
        if (i >= 3) ms.push_back(dt);  // first runs warm up
    }
    std::sort(ms.begin(), ms.end());
    std::printf("NCNN: output w=%d h=%d c=%d; %d runs, median %.1f ms, min %.1f ms\n",
                out.w, out.h, out.c, runs, ms[ms.size() / 2], ms.front());

    // Best person box (row 4 of [4 box + 80 classes] x anchors)
    if (out.h == 84) {
        const float* person = out.row(4);
        int best = int(std::max_element(person, person + out.w) - person);
        float cx = out.row(0)[best], cy = out.row(1)[best], w = out.row(2)[best], h = out.row(3)[best];
        std::printf("best person score %.3f at (%.0f, %.0f) size %.0fx%.0f in the original image\n", person[best],
                    (cx - px) / scale, (cy - py) / scale, w / scale, h / scale);
    }
    return 0;
}
