#include "vision/imx500_decode.hpp"

#include <algorithm>
#include <cstring>

namespace {

constexpr std::size_t kNameLen = 64, kMaxTensors = 16, kMaxDims = 16;
constexpr std::size_t kTensorInfoSize = 4 + 4 + 2 * kMaxDims;                  // 40
constexpr std::size_t kOutputInfoSize = kNameLen + 4 + kMaxTensors * kTensorInfoSize;  // 708
constexpr std::size_t kInputInfoSize = kNameLen + 3 * 4;                        // 76

std::uint32_t u32(const std::uint8_t* p)
{
    return std::uint32_t(p[0]) | std::uint32_t(p[1]) << 8 | std::uint32_t(p[2]) << 16 | std::uint32_t(p[3]) << 24;
}

std::uint16_t u16(const std::uint8_t* p) { return std::uint16_t(p[0] | p[1] << 8); }

std::string name_of(const std::uint8_t* p)
{
    const char* c = reinterpret_cast<const char*>(p);
    return std::string(c, strnlen(c, kNameLen));
}

std::size_t elements(const std::vector<int>& dims)
{
    std::size_t e = 1;
    for (int d : dims) {
        e *= static_cast<std::size_t>(d);
    }
    return e;
}

// The number of detections a tensor holds and how to step through it. A boxes tensor is N x 4 (or 4 x N); a scores or
// classes tensor is N, N x 1 or 1 x N. Column-major order: element (i0, i1) of a d0 x d1 tensor is at i0 + d0 * i1.
struct Layout {
    std::size_t n = 0;           // detections
    std::size_t det_stride = 1;  // step between detections
    std::size_t coord_stride = 0;  // step between the 4 coordinates (boxes only)
};

bool box_layout(const std::vector<int>& dims, Layout& l)
{
    std::vector<int> d;
    for (int x : dims) {
        if (x != 1) d.push_back(x);  // drop batch-like dimensions of 1
    }
    if (d.size() != 2) {
        return false;
    }
    if (d[1] == 4) {  // N x 4: box i coordinate j at i + N * j (what rpicam-apps reads)
        l.n = static_cast<std::size_t>(d[0]);
        l.det_stride = 1;
        l.coord_stride = l.n;
        return true;
    }
    if (d[0] == 4) {  // 4 x N: coordinate j of box i at j + 4 * i
        l.n = static_cast<std::size_t>(d[1]);
        l.det_stride = 4;
        l.coord_stride = 1;
        return true;
    }
    return false;
}

bool vector_layout(const std::vector<int>& dims, Layout& l)
{
    std::size_t n = 1, big = 0;
    for (int x : dims) {
        if (x != 1) {
            ++big;
        }
        n *= static_cast<std::size_t>(x);
    }
    if (big > 1) {
        return false;
    }
    l.n = n;
    l.det_stride = 1;
    return true;
}

}  // namespace

bool parse_cnn_output_info(const std::uint8_t* p, std::size_t n, CnnOutputInfo& out)
{
    if (!p || n != kOutputInfoSize) {
        return false;
    }
    const std::uint32_t count = u32(p + kNameLen);
    if (count == 0 || count > kMaxTensors) {
        return false;
    }
    CnnOutputInfo r;
    r.network = name_of(p);
    for (std::uint32_t t = 0; t < count; ++t) {
        const std::uint8_t* q = p + kNameLen + 4 + t * kTensorInfoSize;
        const std::uint32_t nd = u32(q + 4);
        if (nd == 0 || nd > kMaxDims) {
            return false;
        }
        std::vector<int> dims;
        for (std::uint32_t k = 0; k < nd; ++k) {
            dims.push_back(u16(q + 8 + 2 * k));
        }
        r.shapes.push_back(dims);
    }
    out = r;
    return true;
}

bool parse_cnn_input_info(const std::uint8_t* p, std::size_t n, std::string& network, int& width, int& height,
                          int& channels)
{
    if (!p || n != kInputInfoSize) {
        return false;
    }
    network = name_of(p);
    width = static_cast<int>(u32(p + kNameLen));
    height = static_cast<int>(u32(p + kNameLen + 4));
    channels = static_cast<int>(u32(p + kNameLen + 8));
    return true;
}

std::vector<ImxDetection> decode_imx_detections(const float* data, std::size_t n, const CnnOutputInfo& info,
                                                const ImxDecodeParams& p, std::string* err)
{
    std::vector<ImxDetection> dets;
    auto fail = [&](const std::string& why) {
        if (err) *err = why;
        return std::vector<ImxDetection>{};
    };
    const int need = std::max({p.boxes_tensor, p.scores_tensor, p.classes_tensor});
    if (!data || static_cast<int>(info.shapes.size()) <= need) {
        return fail("the camera sent " + std::to_string(info.shapes.size()) + " output tensors; the model needs " +
                    std::to_string(need + 1));
    }
    // Where each tensor starts in the flat buffer
    std::vector<std::size_t> start(info.shapes.size() + 1, 0);
    for (std::size_t t = 0; t < info.shapes.size(); ++t) {
        start[t + 1] = start[t] + elements(info.shapes[t]);
    }
    if (start.back() > n) {
        return fail("the output tensors need " + std::to_string(start.back()) + " values; the camera sent " +
                    std::to_string(n));
    }
    Layout lb, ls, lc;
    if (!box_layout(info.shapes[p.boxes_tensor], lb) || !vector_layout(info.shapes[p.scores_tensor], ls) ||
        !vector_layout(info.shapes[p.classes_tensor], lc)) {
        return fail("the output tensors are not boxes (N x 4), scores (N) and classes (N)");
    }
    const std::size_t count = std::min({lb.n, ls.n, lc.n});
    const float* boxes = data + start[p.boxes_tensor];
    const float* scores = data + start[p.scores_tensor];
    const float* classes = data + start[p.classes_tensor];
    const double sx = p.bbox_normalized ? 1.0 : 1.0 / std::max(1, p.input_w);
    const double sy = p.bbox_normalized ? 1.0 : 1.0 / std::max(1, p.input_h);
    for (std::size_t i = 0; i < count; ++i) {
        const double score = scores[i * ls.det_stride];
        if (!(score >= p.min_score)) {
            continue;
        }
        const int cls = static_cast<int>(classes[i * lc.det_stride] + 0.5f);
        if (p.person_class >= 0 && cls != p.person_class) {
            continue;
        }
        const float* b = boxes + i * lb.det_stride;
        double c[4];
        for (int j = 0; j < 4; ++j) {
            c[j] = b[j * lb.coord_stride];
        }
        ImxDetection d;
        if (p.bbox_xy) {
            d.x1 = c[0] * sx, d.y1 = c[1] * sy, d.x2 = c[2] * sx, d.y2 = c[3] * sy;
        } else {
            d.y1 = c[0] * sy, d.x1 = c[1] * sx, d.y2 = c[2] * sy, d.x2 = c[3] * sx;
        }
        if (d.x2 <= d.x1 || d.y2 <= d.y1) {
            continue;
        }
        d.score = score;
        d.cls = cls;
        dets.push_back(d);
    }
    std::sort(dets.begin(), dets.end(), [](const ImxDetection& a, const ImxDetection& b) { return a.score > b.score; });
    return dets;
}

Box imx_to_image(const ImxDetection& d, const SensorRect& roi, const SensorRect& sc, double out_w, double out_h)
{
    auto fx = [&](double xn) { return std::clamp((roi.x + xn * roi.w - sc.x) * out_w / sc.w, 0.0, out_w); };
    auto fy = [&](double yn) { return std::clamp((roi.y + yn * roi.h - sc.y) * out_h / sc.h, 0.0, out_h); };
    return Box{fx(d.x1), fy(d.y1), fx(d.x2), fy(d.y2)};
}
