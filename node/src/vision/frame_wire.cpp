#include "vision/frame_wire.hpp"

#include <cstring>

static_assert(__BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__, "the frame format is little-endian");

namespace {
template <typename T>
void put(unsigned char* p, T v)
{
    std::memcpy(p, &v, sizeof(T));
}
template <typename T>
T get(const unsigned char* p)
{
    T v;
    std::memcpy(&v, p, sizeof(T));
    return v;
}
} // namespace

std::array<unsigned char, kFrameHeaderBytes> pack_frame_header(std::uint32_t width, std::uint32_t height,
                                                               std::uint32_t seq, double stamp_s, bool boxes)
{
    std::array<unsigned char, kFrameHeaderBytes> h{};
    std::memcpy(h.data(), boxes ? "SHF2" : "SHF1", 4);
    put<std::uint32_t>(h.data() + 4, width);
    put<std::uint32_t>(h.data() + 8, height);
    put<std::uint32_t>(h.data() + 12, seq);
    put<double>(h.data() + 16, stamp_s);
    put<std::uint32_t>(h.data() + 24, i420_bytes(width, height));
    return h;
}

std::optional<FrameHeader> parse_frame_header(const unsigned char* p)
{
    const bool boxes = std::memcmp(p, "SHF2", 4) == 0;
    if (!boxes && std::memcmp(p, "SHF1", 4) != 0) {
        return std::nullopt;
    }
    FrameHeader h;
    h.boxes = boxes;
    h.width = get<std::uint32_t>(p + 4);
    h.height = get<std::uint32_t>(p + 8);
    h.seq = get<std::uint32_t>(p + 12);
    h.stamp_s = get<double>(p + 16);
    h.payload = get<std::uint32_t>(p + 24);
    if (h.width == 0 || h.height == 0 || h.width > kMaxFrameSide || h.height > kMaxFrameSide || (h.width & 1) ||
        (h.height & 1) || h.payload != i420_bytes(h.width, h.height)) {
        return std::nullopt;
    }
    return h;
}
