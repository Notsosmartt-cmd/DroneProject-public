// A camera mounted rolled about its own axis (problem F10). The sensor's picture is then turned; everything after the
// detector works in the upright one. roll_deg is how far the camera is rolled to the left (anticlockwise, seen from behind
// it): 90 on the owner's drone, where the world's up is at the sensor picture's right edge. The whole picture is never
// turned (2 to 11 ms a frame on the Pi, finding 136): boxes are, by a formula, and so are the small pieces that are looked at.
#pragma once

#include "vision/types.hpp"

struct CameraRoll {
    int deg = 0;                   // 0, 90, 180 or 270
    int raw_w = 1280, raw_h = 960; // the sensor's picture, px

    bool on() const { return deg != 0; }
    int up_w() const { return deg == 90 || deg == 270 ? raw_h : raw_w; }
    int up_h() const { return deg == 90 || deg == 270 ? raw_w : raw_h; }
    // A box in the sensor's picture -> the upright picture.
    Box to_upright(const Box& b) const
    {
        switch (deg) {
        case 90: return Box{b.y1, raw_w - b.x2, b.y2, raw_w - b.x1};
        case 180: return Box{raw_w - b.x2, raw_h - b.y2, raw_w - b.x1, raw_h - b.y1};
        case 270: return Box{raw_h - b.y2, b.x1, raw_h - b.y1, b.x2};
        default: return b;
        }
    }
    // And back.
    Box to_raw(const Box& b) const
    {
        switch (deg) {
        case 90: return Box{raw_w - b.y2, b.x1, raw_w - b.y1, b.x2};
        case 180: return Box{raw_w - b.x2, raw_h - b.y2, raw_w - b.x1, raw_h - b.y1};
        case 270: return Box{b.y1, raw_h - b.x2, b.y2, raw_h - b.x1};
        default: return b;
        }
    }
};
