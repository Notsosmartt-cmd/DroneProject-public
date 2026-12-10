// Detections computed on the Raspberry Pi AI Camera (Sony IMX500): turn the camera's output tensors into person
// boxes in the node's image. Plain C++, no libcamera or OpenCV, so it builds into node_core and is unit-tested on its
// own; the camera itself is read by vision/camera_source.cpp.
//
// What the camera sends with each frame that has a new result (libcamera controls::rpi):
//   CnnOutputTensor      every output tensor as float32, one after another, each flattened in column-major
//                        (Fortran) order of its dimensions (Picamera2 reshapes with order='F'; rpicam-apps reads
//                        box i, coordinate j at i + j * N)
//   CnnOutputTensorInfo  708 bytes: char network_name[64]; uint32 num_tensors; 16 x {uint32 tensor_data_num;
//                        uint32 num_dimensions; uint16 size[16]}
//   CnnInputTensorInfo   76 bytes: char network_name[64]; uint32 width, height, channels
//
// An Ultralytics YOLO export (format="imx") has non-maximum suppression built in and three outputs: boxes (N x 4:
// x1, y1, x2, y2 in input-tensor pixels), scores (N) and class indices (N); rows past the real detections have
// score 0. The input tensor is the camera's inference window (by default the whole 4056 x 3040 sensor) resized to
// the model's square input without padding, so the image is squeezed, not letterboxed.
#pragma once

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

#include "vision/types.hpp"

struct CnnOutputInfo {
    std::string network;
    std::vector<std::vector<int>> shapes;  // one per output tensor, dimensions as the camera reports them
};

// Returns false (and leaves out unchanged) if the buffer is not the 708-byte structure or its counts are impossible.
bool parse_cnn_output_info(const std::uint8_t* p, std::size_t n, CnnOutputInfo& out);
// Returns false if the buffer is not the 76-byte structure.
bool parse_cnn_input_info(const std::uint8_t* p, std::size_t n, std::string& network, int& width, int& height,
                          int& channels);

struct ImxDecodeParams {
    int input_w = 640, input_h = 640;  // the model's input tensor (CnnInputTensorInfo gives it at run time)
    bool bbox_xy = true;               // x1, y1, x2, y2 (Ultralytics); false: y1, x1, y2, x2 (SSD-style models)
    bool bbox_normalized = false;      // boxes already 0-1 of the input tensor
    int boxes_tensor = 0, scores_tensor = 1, classes_tensor = 2;
    int person_class = 0;              // keep this class only (COCO person = 0; a one-class model also 0); -1 = all
    double min_score = 0.1;
};

// A detection on the inference image, coordinates 0-1 of the input tensor.
struct ImxDetection {
    double x1 = 0, y1 = 0, x2 = 0, y2 = 0;
    double score = 0;
    int cls = 0;
};

// Decodes the boxes / scores / classes outputs. data: the CnnOutputTensor floats (n of them). On a layout that does not
// fit (too few tensors, sizes that do not add up), returns nothing and sets *err if given.
std::vector<ImxDetection> decode_imx_detections(const float* data, std::size_t n, const CnnOutputInfo& info,
                                                const ImxDecodeParams& p, std::string* err = nullptr);

// A rectangle in full-sensor pixels (the IMX500 has 4056 x 3040).
struct SensorRect {
    double x = 0, y = 0, w = 4056, h = 3040;
};

// Inference image -> the node's image (the ISP output, out_w x out_h). roi: the inference window on the sensor
// (default the whole sensor); scaler_crop: the frame's ScalerCrop, the part of the sensor the ISP output shows. With
// the whole sensor as the window this is rpicam-apps' ConvertInferenceCoordinates without its integer rounding.
// The box is clipped to the image.
Box imx_to_image(const ImxDetection& d, const SensorRect& roi, const SensorRect& scaler_crop, double out_w,
                 double out_h);
