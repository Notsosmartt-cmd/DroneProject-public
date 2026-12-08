// frame_sender: sends the simulation's camera frames to the Pi over TCP (SIM_PLAN phase 8). Runs on the PC (WSL)
// beside Gazebo; the node on the Pi receives them as if they came from its camera (frame_source = network).
//
//   frame_sender <pi address> [key=value ...]
//     port = 15560            the Pi node's frame_port
//     world = shirt_turns     picks the camera topic ...
//     topic =                 ... or give it in full
//     max_fps = 0             send at most this many frames a second; 0 = every frame the simulation draws (30)
//
// Set GZ_PARTITION to the simulation's partition (px4sim). Each frame is sent as raw I420 (what the Pi camera
// delivers) with the simulation clock as its capture time. If the link cannot keep up, newer frames replace older
// ones that were not sent yet (like a camera whose reader is slow); it prints what it did every 5 seconds.
#include <arpa/inet.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <sys/socket.h>
#include <unistd.h>

#include <chrono>
#include <csignal>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <map>
#include <string>
#include <thread>

#include <opencv2/imgproc.hpp>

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
