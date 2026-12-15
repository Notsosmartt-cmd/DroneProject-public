// The node's classifier crops for a list of boxes (problem D5): the training side's crops (sim/shirt_render/effects.py
// square, then the scorer's resize) are compared with these by tools/audit/crop_check.py.
//
//   crop_check IMAGE OUT_DIR SIZE x1,y1,x2,y2 [x1,y1,x2,y2 ...]      writes OUT_DIR/crop_<k>.png, size x size
#include <cstdio>
#include <string>

#include <opencv2/imgcodecs.hpp>

#include "vision/detector.hpp"

int main(int argc, char** argv)
{
    if (argc < 5) {
        std::fprintf(stderr, "crop_check IMAGE OUT_DIR SIZE x1,y1,x2,y2 ...\n");
        return 2;
    }
    const cv::Mat img = cv::imread(argv[1], cv::IMREAD_COLOR);
    if (img.empty()) {
        std::fprintf(stderr, "cannot read %s\n", argv[1]);
        return 1;
    }
    ShirtClassifier cls;
    cls.set_size_for_tests(std::stoi(argv[3]));
    for (int k = 4; k < argc; ++k) {
        Box b;
        if (std::sscanf(argv[k], "%lf,%lf,%lf,%lf", &b.x1, &b.y1, &b.x2, &b.y2) != 4) {
            return 2;
        }
        const cv::Mat c = cls.cut(img, b);
        cv::imwrite(std::string(argv[2]) + "/crop_" + std::to_string(k - 4) + ".png", c);
    }
    return 0;
}
