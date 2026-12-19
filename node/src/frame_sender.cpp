// frame_sender: sends the simulation's camera frames to the Pi over TCP (SIM_PLAN phase 8). Runs on the PC (WSL)
// beside Gazebo; the node on the Pi receives them as if they came from its camera (frame_source = network).
//
//   frame_sender <pi address> [key=value ...]
//     port = 15560            the Pi node's frame_port
//     world = shirt_turns     picks the camera topic ...
//     topic =                 ... or give it in full
//     max_fps = 0             send at most this many frames a second; 0 = every frame the simulation draws (30)
//
// To play the AI Camera (2026-12-16; wiki finding 216: 14 pictures a second, each 95 ms old on arrival with its boxes):
//     detector_model =        the person detector's NCNN folder; its boxes go with each picture
//     detector_size = 640, detector_threads = 4
//     detector_server =       the person finder on the PC's graphics card (tools/sim_detector): on the processor the simulation ran 7% slow
//     roll = 0                90: the picture is sent lying on its side, as the mounted camera gives it, the boxes with it
//     every = 1               use every n-th picture the simulation draws (2 of 30: 15 a second)
//     age_s = 0               hold each picture so that it arrives this old
//
// Set GZ_PARTITION to the simulation's partition (px4sim). Each frame is sent as raw I420 (what the Pi camera
// delivers) with the simulation clock as its capture time. If the link cannot keep up, newer frames replace older
// ones that were not sent yet (like a camera whose reader is slow); it prints what it did every 5 seconds.
#include <arpa/inet.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <sys/socket.h>
#include <unistd.h>

#include <array>
#include <chrono>
#include <csignal>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <map>
#include <deque>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

#include <opencv2/imgproc.hpp>

#include "vision/camera_roll.hpp"
#include "vision/detector.hpp"
#include "vision/frame_source.hpp"
#include "vision/frame_wire.hpp"

namespace {
volatile std::sig_atomic_t g_stop = 0;
void on_signal(int) { g_stop = 1; }
using Clock = std::chrono::steady_clock;

int connect_to(const std::string& host, int port)
{
    const int fd = ::socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) {
        return -1;
    }
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(static_cast<uint16_t>(port));
    if (::inet_pton(AF_INET, host.c_str(), &a.sin_addr) != 1 ||
        ::connect(fd, reinterpret_cast<sockaddr*>(&a), sizeof(a)) != 0) {
        ::close(fd);
        return -1;
    }
    const int one = 1, sndbuf = 4 << 20;
    ::setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof(one));
    ::setsockopt(fd, SOL_SOCKET, SO_SNDBUF, &sndbuf, sizeof(sndbuf));
    return fd;
}

bool send_all(int fd, const void* buf, std::size_t n)
{
    const auto* p = static_cast<const unsigned char*>(buf);
    while (n > 0 && !g_stop) {
        const ssize_t k = ::send(fd, p, n, MSG_NOSIGNAL);
        if (k <= 0) {
            return false;
        }
        p += k;
        n -= static_cast<std::size_t>(k);
    }
    return n == 0;
}
} // namespace

int main(int argc, char** argv)
{
    if (argc < 2) {
        std::cerr << "usage: frame_sender <pi address> [port=15560] [world=shirt_turns] [topic=...] [max_fps=30]\n";
        return 2;
    }
    const std::string host = argv[1];
    std::map<std::string, std::string> kv;
    for (int i = 2; i < argc; ++i) {
        const std::string a = argv[i];
        const auto eq = a.find('=');
        if (eq == std::string::npos) {
            std::cerr << "expected key=value, got " << a << "\n";
            return 2;
        }
        kv[a.substr(0, eq)] = a.substr(eq + 1);
    }
    const int port = kv.count("port") ? std::stoi(kv["port"]) : 15560;
    const std::string world = kv.count("world") ? kv["world"] : "shirt_turns";
    const std::string topic = kv.count("topic") && !kv["topic"].empty()
                                  ? kv["topic"]
                                  : "/world/" + world + "/model/x500_mono_cam_0/link/camera_link/sensor/camera/image";
    const double max_fps = kv.count("max_fps") ? std::stod(kv["max_fps"]) : 0.0;
    std::signal(SIGINT, on_signal);
    std::signal(SIGTERM, on_signal);

    // --- playing the AI Camera: look, hold, send, each in its own thread so that the rate does not depend on the age
    if (kv.count("detector_model")) {
        const auto num = [&kv](const char* k, double d) { return kv.count(k) ? std::stod(kv[k]) : d; };
        const int every = std::max(1, static_cast<int>(num("every", 1))), roll = static_cast<int>(num("roll", 0));
        const double age = num("age_s", 0.0);
        YoloDetector det;
        if (!det.load(kv["detector_model"], static_cast<int>(num("detector_size", 640)), static_cast<int>(num("detector_threads", 4)))) {
            std::cerr << "cannot load the detector from " << kv["detector_model"] << "\n";
            return 1;
        }
        det.set_squeeze(true);  // as the camera does with its whole sensor
        if (kv.count("detector_server") && !kv["detector_server"].empty()) {
            if (const std::string wrong = det.use_server(kv["detector_server"]); !wrong.empty()) {
                std::cerr << wrong << "\n";
                return 1;
            }
            std::printf("frame_sender: person finder on the graphics card\n");
        }
        const auto start = Clock::now();
        auto clock = [start] { return std::chrono::duration<double>(Clock::now() - start).count(); };
        auto cam = make_gazebo_source(topic, clock);
        if (!cam || !cam->start()) {
            std::cerr << "cannot subscribe to " << topic << "\n";
            return 1;
        }
        struct Out {
            std::array<unsigned char, kFrameHeaderBytes> head;
            std::vector<unsigned char> boxes;
            cv::Mat i420;
            double rx;
        };
        std::deque<Out> line;
        std::mutex m;
        std::printf("frame_sender: the AI Camera played from %s -> %s:%d, every %d, %.3f s old, turned %d\n", topic.c_str(), host.c_str(), port, every, age, roll);
        std::fflush(stdout);
        std::thread sender([&] {
            int fd = -1;
            double send_s = 0.015, aged = 0, oldest = 0, last = 0;  // send_s: how long a picture takes over the cable, learnt
            long n = 0;
            while (!g_stop) {
                Out o;
                {
                    std::lock_guard<std::mutex> lk(m);
                    if (line.empty() || clock() < line.front().rx + age - send_s) {
                        o.rx = -1;
                    } else {
                        o = std::move(line.front());
                        line.pop_front();
                    }
                }
                if (o.rx < 0) {
                    std::this_thread::sleep_for(std::chrono::microseconds(500));
                    continue;
                }
                if (fd < 0 && (fd = connect_to(host, port)) < 0) {
                    std::this_thread::sleep_for(std::chrono::milliseconds(300));
                    std::lock_guard<std::mutex> lk(m);
                    line.clear();
                    continue;
                }
                const double s0 = clock();
                if (!send_all(fd, o.head.data(), o.head.size()) || !send_all(fd, o.boxes.data(), o.boxes.size()) ||
                    !send_all(fd, o.i420.data, o.i420.total())) {
                    std::printf("[%7.1f] connection to the Pi lost\n", clock());
                    ::close(fd);
                    fd = -1;
                    continue;
                }
                const double t = clock();
                send_s += 0.1 * (std::min(0.06, t - s0) - send_s);
                aged += t - o.rx;
                oldest = std::max(oldest, t - o.rx);
                if (++n, t - last >= 5.0) {
                    std::printf("[%7.1f] %.1f pictures a second, %.0f ms old when sent (oldest %.0f), %.1f ms to send\n", t, n / (t - last), 1e3 * aged / n, 1e3 * oldest, 1e3 * send_s);
                    std::fflush(stdout);
                    last = t;
                    n = 0;
                    aged = oldest = 0;
                }
            }
            if (fd >= 0) {
                ::close(fd);
            }
        });
        long last_seq = -1, last_used = -1000000;
        std::uint32_t seq = 0;
        while (!g_stop) {
            Frame f;
            if (!cam->latest(f, last_seq)) {
                std::this_thread::sleep_for(std::chrono::milliseconds(1));
                continue;
            }
            last_seq = f.seq;
            if (f.seq - last_used < every) {
                continue;
            }
            last_used = f.seq;
            const auto dets = det.detect(f.bgr, 0.1);
            CameraRoll cr{roll, roll == 90 || roll == 270 ? f.bgr.rows : f.bgr.cols, roll == 90 || roll == 270 ? f.bgr.cols : f.bgr.rows};
            cv::Mat raw = f.bgr;
            if (roll) {
                cv::rotate(f.bgr, raw, roll == 90 ? cv::ROTATE_90_CLOCKWISE : roll == 180 ? cv::ROTATE_180 : cv::ROTATE_90_COUNTERCLOCKWISE);
            }
            Out o;
            cv::cvtColor(raw, o.i420, cv::COLOR_BGR2YUV_I420);
            o.head = pack_frame_header(static_cast<std::uint32_t>(raw.cols), static_cast<std::uint32_t>(raw.rows), seq++, f.stamp_s, true);
            const std::uint32_t n = static_cast<std::uint32_t>(std::min<std::size_t>(dets.size(), kMaxWireBoxes));
            o.boxes.resize(4 + 20 * n);
            std::memcpy(o.boxes.data(), &n, 4);
            for (std::uint32_t i = 0; i < n; ++i) {
                const Box b = cr.to_raw(dets[i].box);
                const float v[5] = {float(b.x1), float(b.y1), float(b.x2), float(b.y2), float(dets[i].score)};
                std::memcpy(o.boxes.data() + 4 + 20 * i, v, 20);
            }
            o.rx = f.rx_s;
            std::lock_guard<std::mutex> lk(m);
            line.push_back(std::move(o));
        }
        sender.join();
        return 0;
    }

    const auto t0 = Clock::now();
    auto now = [t0] { return std::chrono::duration<double>(Clock::now() - t0).count(); };
    auto src = make_gazebo_source(topic, now);
    if (!src || !src->start()) {
        std::cerr << "cannot subscribe to " << topic << " (GZ_PARTITION set? built with Gazebo?)\n";
        return 1;
    }
    std::printf("frame_sender: %s -> %s:%d, %.0f fps limit (0 = every frame)\n", topic.c_str(), host.c_str(), port, max_fps);
    std::fflush(stdout);

    int fd = -1;
    long last_seq = -1, sent = 0, skipped = 0, bytes = 0, reconnects = 0;
    std::uint32_t wire_seq = 0;
    double convert_ms = 0, send_ms = 0, last_report = 0;
    auto next_allowed = Clock::now();
    while (!g_stop) {
        Frame f;
        if (!src->latest(f, last_seq)) {
            std::this_thread::sleep_for(std::chrono::milliseconds(2));
            continue;
        }
        if (last_seq >= 0) {
            skipped += f.seq - last_seq - 1;
        }
        last_seq = f.seq;
        if (max_fps > 0) {
            if (Clock::now() < next_allowed) {
                continue;
            }
            next_allowed = Clock::now() + std::chrono::duration_cast<Clock::duration>(std::chrono::duration<double>(0.9 / max_fps));
        }
        if (fd < 0) {
            fd = connect_to(host, port);
            if (fd < 0) {
                std::this_thread::sleep_for(std::chrono::milliseconds(500));
                continue;
            }
            ++reconnects;
            std::printf("[%7.1f] connected to the Pi\n", now());
        }
        const auto c0 = Clock::now();
        cv::Mat i420;
        cv::cvtColor(f.bgr, i420, cv::COLOR_BGR2YUV_I420);
        const auto c1 = Clock::now();
        const auto hdr = pack_frame_header(static_cast<std::uint32_t>(f.bgr.cols), static_cast<std::uint32_t>(f.bgr.rows),
                                           wire_seq++, f.stamp_s);
        const bool ok = send_all(fd, hdr.data(), hdr.size()) && send_all(fd, i420.data, i420.total() * i420.elemSize());
        const auto c2 = Clock::now();
        if (!ok) {
            std::printf("[%7.1f] connection to the Pi lost\n", now());
            ::close(fd);
            fd = -1;
            continue;
        }
        ++sent;
        bytes += static_cast<long>(kFrameHeaderBytes + i420.total());
        convert_ms += std::chrono::duration<double, std::milli>(c1 - c0).count();
        send_ms += std::chrono::duration<double, std::milli>(c2 - c1).count();
        if (now() - last_report >= 5.0 && sent > 0) {
            std::printf("[%7.1f] sent %ld frames (%.1f MB/s), skipped %ld, convert %.1f ms, send %.1f ms per frame, reconnects %ld\n",
                        now(), sent, bytes / 1e6 / std::max(1e-9, now() - last_report), skipped, convert_ms / sent,
                        send_ms / sent, reconnects - 1);
            std::fflush(stdout);
            last_report = now();
            sent = skipped = bytes = 0;
            convert_ms = send_ms = 0;
        }
    }
    if (fd >= 0) {
        ::close(fd);
    }
    return 0;
}
