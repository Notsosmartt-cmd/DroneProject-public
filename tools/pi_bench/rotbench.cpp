// Cost of turning a camera picture 90 degrees anticlockwise on the Pi 4, one thread, several ways.
// g++ -O3 rotbench.cpp -o rotbench $(pkg-config --cflags --libs opencv4) -I/usr/local/include -L/usr/local/lib -lncnn -fopenmp -lpthread
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>

#include <opencv2/imgproc.hpp>
#include <opencv2/core.hpp>
#include <ncnn/mat.h>

using Clock = std::chrono::steady_clock;

template <class F>
static void bench(const char* name, F f, int n = 300)
{
    for (int i = 0; i < 20; ++i) f();  // warm up
    std::vector<double> t;
    for (int i = 0; i < n; ++i) {
        const auto a = Clock::now();
        f();
        t.push_back(std::chrono::duration<double, std::milli>(Clock::now() - a).count());
    }
    std::sort(t.begin(), t.end());
    std::printf("%-62s median %7.3f ms   p95 %7.3f ms   min %7.3f ms\n", name, t[n / 2], t[n * 95 / 100], t[0]);
}

// One pass, tiled: dst (h wide, w tall) = src (w wide, h tall) turned 90 degrees anticlockwise.
static void rot90ccw_u8(const uint8_t* src, int w, int h, int sstride, uint8_t* dst)
{
    constexpr int B = 32;
    for (int by = 0; by < h; by += B) {
        const int ye = std::min(by + B, h);
        for (int bx = 0; bx < w; bx += B) {
            const int xe = std::min(bx + B, w);
            for (int x = bx; x < xe; ++x) {
                uint8_t* d = dst + std::size_t(w - 1 - x) * h;
                for (int y = by; y < ye; ++y) d[y] = src[std::size_t(y) * sstride + x];
            }
        }
    }
}

#include <arm_neon.h>

// 16x16 byte tiles transposed in registers (vtrn at 8, 16, 32 and 64 bits), then written as turned rows.
static int g_perm[16];
static inline void tile16(const uint8_t* s, int ss, uint8_t* const* outrow)
{
    uint8x16_t r[16], a[16], b[16], c[16], d[16];
    for (int i = 0; i < 16; ++i) r[i] = vld1q_u8(s + std::size_t(i) * ss);
    for (int i = 0; i < 8; ++i) { a[2 * i] = vtrn1q_u8(r[2 * i], r[2 * i + 1]); a[2 * i + 1] = vtrn2q_u8(r[2 * i], r[2 * i + 1]); }
    for (int k = 0; k < 4; ++k) {
        const int o = 4 * k;
        b[o + 0] = vreinterpretq_u8_u16(vtrn1q_u16(vreinterpretq_u16_u8(a[o]), vreinterpretq_u16_u8(a[o + 2])));
        b[o + 2] = vreinterpretq_u8_u16(vtrn2q_u16(vreinterpretq_u16_u8(a[o]), vreinterpretq_u16_u8(a[o + 2])));
        b[o + 1] = vreinterpretq_u8_u16(vtrn1q_u16(vreinterpretq_u16_u8(a[o + 1]), vreinterpretq_u16_u8(a[o + 3])));
        b[o + 3] = vreinterpretq_u8_u16(vtrn2q_u16(vreinterpretq_u16_u8(a[o + 1]), vreinterpretq_u16_u8(a[o + 3])));
    }
    for (int m = 0; m < 2; ++m) {
        const int o = 8 * m;
        for (int j = 0; j < 4; ++j) {
            c[o + j] = vreinterpretq_u8_u32(vtrn1q_u32(vreinterpretq_u32_u8(b[o + j]), vreinterpretq_u32_u8(b[o + j + 4])));
            c[o + j + 4] = vreinterpretq_u8_u32(vtrn2q_u32(vreinterpretq_u32_u8(b[o + j]), vreinterpretq_u32_u8(b[o + j + 4])));
        }
    }
    for (int j = 0; j < 8; ++j) {
        d[j] = vreinterpretq_u8_u64(vtrn1q_u64(vreinterpretq_u64_u8(c[j]), vreinterpretq_u64_u8(c[j + 8])));
        d[j + 8] = vreinterpretq_u8_u64(vtrn2q_u64(vreinterpretq_u64_u8(c[j]), vreinterpretq_u64_u8(c[j + 8])));
    }
    for (int i = 0; i < 16; ++i) vst1q_u8(outrow[i], d[i]);
}

// which source column ends up in register d[i]: found once with a known matrix
static void find_perm()
{
    alignas(16) uint8_t m[16 * 16], out[16][16];
    for (int r = 0; r < 16; ++r) for (int c = 0; c < 16; ++c) m[r * 16 + c] = uint8_t(c);
    uint8_t* rows[16];
    for (int i = 0; i < 16; ++i) rows[i] = out[i];
    tile16(m, 16, rows);
    for (int i = 0; i < 16; ++i) g_perm[i] = out[i][0];
}

// dst (h wide, w tall) = src turned 90 degrees anticlockwise; w and h multiples of 16
static void rot90ccw_neon(const uint8_t* src, int w, int h, int sstride, uint8_t* dst)
{
    uint8_t* rows[16];
    // stripes 64 columns wide: every source cache line is used whole, and the 64 destination rows being filled stay in L1
    for (int sx = 0; sx < w; sx += 64)
        for (int by = 0; by < h; by += 16)
            for (int bx = sx; bx < std::min(sx + 64, w); bx += 16) {
                for (int i = 0; i < 16; ++i) rows[i] = dst + std::size_t(w - 1 - (bx + g_perm[i])) * h + by;
                tile16(src + std::size_t(by) * sstride + bx, sstride, rows);
            }
}

int main()
{
    find_perm();
    const int W = 1280, H = 960;
    cv::Mat i420(H * 3 / 2, W, CV_8UC1);
    cv::randu(i420, 0, 255);
    cv::Mat bgr;
    cv::cvtColor(i420, bgr, cv::COLOR_YUV2BGR_I420);
    std::printf("picture %dx%d, I420 %zu bytes, BGR %zu bytes\n\n", W, H, i420.total(), bgr.total() * 3);

    // what the node already does for every camera frame
    std::vector<uint8_t> packed(W * H * 3 / 2);
    bench("already done: copy Y,U,V rows out of the camera buffer (memcpy)", [&] {
        const uint8_t* s = i420.data;
        uint8_t* d = packed.data();
        for (int pl = 0; pl < 3; ++pl) {
            const int w = pl == 0 ? W : W / 2, h = pl == 0 ? H : H / 2;
            for (int y = 0; y < h; ++y) { std::memcpy(d, s, w); d += w; s += w; }
        }
    });
    cv::Mat out;
    bench("already done: cvtColor I420 -> BGR (1280x960)", [&] { cv::cvtColor(i420, out, cv::COLOR_YUV2BGR_I420); });

    std::printf("\n-- turning the whole picture --\n");
    bench("cv::rotate BGR 1280x960 (what a first version would do)", [&] { cv::rotate(bgr, out, cv::ROTATE_90_COUNTERCLOCKWISE); });
    {
        cv::Mat y(H, W, CV_8UC1, i420.data), u(H / 2, W / 2, CV_8UC1, i420.data + W * H),
            v(H / 2, W / 2, CV_8UC1, i420.data + W * H * 5 / 4);
        cv::Mat ry, ru, rv;
        bench("cv::rotate Y plane only (gray, for the ground-flow tracker)", [&] { cv::rotate(y, ry, cv::ROTATE_90_COUNTERCLOCKWISE); });
        bench("cv::rotate Y, U and V planes (turn the I420, convert after)", [&] {
            cv::rotate(y, ry, cv::ROTATE_90_COUNTERCLOCKWISE);
            cv::rotate(u, ru, cv::ROTATE_90_COUNTERCLOCKWISE);
            cv::rotate(v, rv, cv::ROTATE_90_COUNTERCLOCKWISE);
        });
        std::vector<uint8_t> dy(W * H), du(W * H / 4), dv(W * H / 4);
        bench("own tiled one-pass turn, Y, U and V planes (replaces the memcpy)", [&] {
            rot90ccw_u8(y.data, W, H, W, dy.data());
            rot90ccw_u8(u.data, W / 2, H / 2, W / 2, du.data());
            rot90ccw_u8(v.data, W / 2, H / 2, W / 2, dv.data());
        });
        cv::Mat chk;
        cv::rotate(y, chk, cv::ROTATE_90_COUNTERCLOCKWISE);
        rot90ccw_u8(y.data, W, H, W, dy.data());
        std::printf("   own tiled turn equals cv::rotate on the Y plane: %s\n", std::memcmp(chk.data, dy.data(), dy.size()) == 0 ? "yes" : "NO");
        std::vector<uint8_t> ny(W * H), nu(W * H / 4), nv(W * H / 4);
        bench("NEON 16x16 register-transpose turn, Y, U and V planes", [&] {
            rot90ccw_neon(y.data, W, H, W, ny.data());
            rot90ccw_neon(u.data, W / 2, H / 2, W / 2, nu.data());
            rot90ccw_neon(v.data, W / 2, H / 2, W / 2, nv.data());
        });
        std::printf("   NEON turn equals cv::rotate on the Y plane: %s\n", std::memcmp(chk.data, ny.data(), ny.size()) == 0 ? "yes" : "NO");
        bench("NEON turn, Y plane only", [&] { rot90ccw_neon(y.data, W, H, W, ny.data()); });
    }

    std::printf("\n-- turning after shrinking (the Pi's own detector looks at 320x240 anyway) --\n");
    cv::Mat small, rs;
    bench("cv::resize BGR 1280x960 -> 320x240 (needed with or without a turn)", [&] { cv::resize(bgr, small, cv::Size(320, 240), 0, 0, cv::INTER_LINEAR); });
    cv::resize(bgr, small, cv::Size(320, 240), 0, 0, cv::INTER_LINEAR);
    bench("  then cv::rotate 320x240 BGR", [&] { cv::rotate(small, rs, cv::ROTATE_90_COUNTERCLOCKWISE); });
    {
        cv::Mat dst(320, 240, CV_8UC3);
        bench("  or ncnn::kanna_rotate_c3 (NEON) on 320x240 BGR", [&] {
            ncnn::kanna_rotate_c3(small.data, 320, 240, dst.data, 240, 320, 8);
        });
        cv::rotate(small, rs, cv::ROTATE_90_COUNTERCLOCKWISE);
        for (int type : {5, 6, 7, 8}) {
            ncnn::kanna_rotate_c3(small.data, 320, 240, dst.data, 240, 320, type);
            if (std::memcmp(rs.data, dst.data, rs.total() * 3) == 0) std::printf("   ncnn rotate type %d equals cv::rotate anticlockwise\n", type);
        }
    }

    std::printf("\n-- turning only what is needed (a crop) --\n");
    for (auto sz : {cv::Size(128, 128), cv::Size(200, 400), cv::Size(400, 200)}) {
        cv::Mat crop = bgr(cv::Rect(300, 200, sz.width, sz.height)), rc;
        char nm[96];
        std::snprintf(nm, sizeof nm, "crop %dx%d out of the full picture, then cv::rotate", sz.width, sz.height);
        bench(nm, [&] { cv::rotate(crop, rc, cv::ROTATE_90_COUNTERCLOCKWISE); });
    }

    std::printf("\n-- turning only the coordinates --\n");
    volatile double sink = 0;
    bench("map one box from the sensor picture to the upright picture", [&] {
        double x1 = 100, y1 = 200, x2 = 500, y2 = 700;
        for (int i = 0; i < 1000; ++i) {  // 1000 boxes per timed call: divide the figure by 1000
            const double nx1 = y1, ny1 = W - x2, nx2 = y2, ny2 = W - x1;
            sink = nx1 + ny1 + nx2 + ny2;
            x1 += 0.001;
        }
    });
    std::printf("   (the figure above is for 1000 boxes: divide by 1000)\n");
    return 0;
}
