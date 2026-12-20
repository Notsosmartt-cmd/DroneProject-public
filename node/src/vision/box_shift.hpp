// The detector on the camera's chip puts every box too high (wiki problem D20). It was turned for the sideways camera with plain
// padding, since the chip's converter cannot take the exact one: each layer that halves the picture then starts one pixel off, and the
// three sizes of grid the boxes come from end up about 17, 40 and 71 px of 1280 too high. Size and place across are right, so the
// box is only moved down again, by a table over its height. Off unless a config names one:
//   camera_box_shift = 100:18,130:36,...     box height : px down, both in an upright picture 1280 px tall, a line in between
#pragma once

#include <algorithm>
#include <cstdlib>
#include <string>
#include <utility>
#include <vector>

#include "vision/types.hpp"

class BoxShift {
public:
    // Empty if the table is good (an empty text turns it off), else what is wrong with it.
    std::string setup(const std::string& text)
    {
        t_.clear();
        std::vector<std::pair<double, double>> t;
        for (std::size_t i = 0; i < text.size();) {
            const std::size_t e = std::min(text.find(',', i), text.size());
            const std::string part = text.substr(i, e - i);
            char* end = nullptr;
            const double h = std::strtod(part.c_str(), &end);
            if (end == part.c_str() || *end != ':') {
                return "camera_box_shift: '" + part + "' is not height:px";
            }
            const char* const second = end + 1;
            const double px = std::strtod(second, &end);
            if (end == second || *end != 0 || h <= 0 || px < 0 || px > 200 || (!t.empty() && h <= t.back().first)) {
                return "camera_box_shift: '" + part + "' (heights rising, 0 to 200 px down)";
            }
            t.emplace_back(h, px);
            i = e + 1;
        }
        t_ = std::move(t);
        return "";
    }
    bool on() const { return !t_.empty(); }

    // px down for a box this tall; both in a picture 1280 px tall.
    double down(double h) const
    {
        if (t_.empty()) {
            return 0.0;
        }
        if (h <= t_.front().first) {
            return t_.front().second;
        }
        for (std::size_t i = 1; i < t_.size(); ++i) {
            if (h <= t_[i].first) {
                const double f = (h - t_[i - 1].first) / (t_[i].first - t_[i - 1].first);
                return t_[i - 1].second + f * (t_[i].second - t_[i - 1].second);
            }
        }
        return t_.back().second;
    }

    // A box of the upright picture, img_h tall, put where the person is. A box that began at the picture's top edge keeps its top
    // there: its true top is not known (a head near the edge or over it), and everything after this takes the edge for "cut off".
    // A box that ends within 12 px of the bottom edge is put at it: with the feet below the picture the raw boxes ended 70 px short of
    // the edge, every time, and the program took the shins for feet in view (806 pictures of the first two follows; 1 in 1,226 wrongly).
    Box put(const Box& b, double img_h) const
    {
        if (t_.empty() || img_h <= 0) {
            return b;
        }
        const double s = img_h / 1280.0;
        const double d = down(b.h() / s) * s;
        const double y2 = b.y2 + d;
        return Box{b.x1, b.y1 <= 1.0 * s ? b.y1 : std::min(b.y1 + d, img_h), b.x2, y2 >= img_h - 12.0 * s ? img_h : y2};
    }

private:
    std::vector<std::pair<double, double>> t_;
};
