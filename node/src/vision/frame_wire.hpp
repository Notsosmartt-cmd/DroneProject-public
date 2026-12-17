// The frame format between the PC and the Pi in phase 8 (SIM_PLAN): the PC sends the simulation's camera frames over
// TCP, the Pi's node receives them as if they came from its camera.
//
// One frame: a 28-byte header, then the picture as raw I420 (YUV 4:2:0, 1.5 bytes a pixel: what the Pi camera's own
// processor delivers, so the Pi does the same colour conversion it would do in flight). 1280 x 960 is 1.84 MB a frame,
// 55 MB/s at 30 frames a second: about half a gigabit link. Little-endian; the PC and the Pi both are.
//   bytes 0-3   "SHF1"
//   bytes 4-7   width (u32)      bytes 8-11  height (u32)      bytes 12-15  sequence number (u32)
//   bytes 16-23 capture time, seconds (f64): the simulation clock, so the true boxes can be matched to the frame
//   bytes 24-27 picture bytes that follow (u32): width * height * 3 / 2
// "SHF2" (2026-12-16): the same header, then the person detector's boxes on this picture, then the picture. The PC plays the AI
// Camera, whose chip sends its boxes with the picture they were found on:
//   u32 count, then for each box five f32: x1 y1 x2 y2 score, in the sent picture's pixels
#pragma once

#include <array>
#include <cstdint>
#include <optional>

constexpr std::size_t kFrameHeaderBytes = 28;
constexpr std::uint32_t kMaxFrameSide = 8192;

struct FrameHeader {
    std::uint32_t width = 0, height = 0, seq = 0;
    double stamp_s = 0.0;
    std::uint32_t payload = 0;
    bool boxes = false;  // SHF2: the boxes come before the picture
};
constexpr std::uint32_t kMaxWireBoxes = 300;

constexpr std::uint32_t i420_bytes(std::uint32_t w, std::uint32_t h) { return w * h / 2 * 3; }

// payload is filled in from the size.
std::array<unsigned char, kFrameHeaderBytes> pack_frame_header(std::uint32_t width, std::uint32_t height,
                                                               std::uint32_t seq, double stamp_s, bool boxes = false);
// nullopt if the magic is wrong, a side is odd, zero or over kMaxFrameSide, or the payload is not the I420 size.
std::optional<FrameHeader> parse_frame_header(const unsigned char* p);
