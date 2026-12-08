#include <algorithm>
#include <cmath>

#include <opencv2/imgproc.hpp>

#include "vision/detector.hpp"

ColourStats torso_colour(const cv::Mat& bgr, const Box& b, double hue_deg, double hue_tol_deg, int min_sat, int min_val)
{
    ColourStats s;
    // Upper torso: 30-70% of the width, 22-45% of the height from the top of the box.
    const int x1 = std::max(0, static_cast<int>(b.x1 + 0.30 * b.w()));
    const int x2 = std::min(bgr.cols, static_cast<int>(b.x1 + 0.70 * b.w()));
    const int y1 = std::max(0, static_cast<int>(b.y1 + 0.22 * b.h()));
    const int y2 = std::min(bgr.rows, static_cast<int>(b.y1 + 0.45 * b.h()));
    if (x2 - x1 < 2 || y2 - y1 < 2) {
        return s;
    }
    cv::Mat hsv;
    cv::cvtColor(bgr(cv::Rect(x1, y1, x2 - x1, y2 - y1)), hsv, cv::COLOR_BGR2HSV);  // H 0-179 (degrees / 2)
    const double h_ref = hue_deg / 2.0, tol = hue_tol_deg / 2.0;
    int sat = 0, match = 0;
    for (int r = 0; r < hsv.rows; ++r) {
        const cv::Vec3b* p = hsv.ptr<cv::Vec3b>(r);
        for (int c = 0; c < hsv.cols; ++c) {
            if (p[c][1] < min_sat || p[c][2] < min_val) {
                continue;
            }
            ++sat;
            double d = std::fabs(p[c][0] - h_ref);
            d = std::min(d, 180.0 - d);
            if (d <= tol) {
                ++match;
            }
        }
    }
    s.pixels = hsv.rows * hsv.cols;
    s.saturated = static_cast<double>(sat) / s.pixels;
    s.matching = static_cast<double>(match) / s.pixels;
    return s;
}
