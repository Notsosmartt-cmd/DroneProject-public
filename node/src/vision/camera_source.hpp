// The Raspberry Pi camera through libcamera (the real drone). Built only when libcamera is found (HAVE_LIBCAMERA).
//
// With the AI Camera (Sony IMX500) and a network file (.rpk), the detector runs on the camera: the network is loaded
// onto the camera before it starts, and each frame that carries a new result also carries the person boxes, decoded
// by vision/imx500_decode and mapped to this frame's pixels. The pipeline then uses them with detector = camera.
// Without a network file the camera is an ordinary camera and the Pi's own detector (detector = yolo) runs on its
// frames.
//
// Config keys (read by VisionPipeline::setup):
//   camera_width = 1280, camera_height = 960, camera_fps = 30
//   imx500_network =                     the .rpk file (empty: no on-camera detector)
//   imx500_class = 0                     class kept (COCO person = 0; a one-class model also 0); -1 = all
//   imx500_bbox_order = xy | yx          imx500_bbox_normalized = false
//   imx500_roi = full | square           the inference window on the sensor: the whole sensor (the image squeezed
//                                        into the square input, the default of both Raspberry Pi tools), or a centred
//                                        square crop (keeps proportions, loses the sides)
#pragma once

#include <memory>
#include <string>

#include "vision/frame_source.hpp"
#include "vision/imx500_decode.hpp"

struct CameraParams {
    int width = 1280, height = 960;
    double fps = 30;
    std::string network;  // .rpk; empty = plain camera
    ImxDecodeParams decode;
    bool square_roi = false;
};

// Returns nullptr and sets err if the camera cannot be opened (or the build has no libcamera).
std::unique_ptr<FrameSource> make_camera_source(const CameraParams& p, NowFn now, std::string& err);
