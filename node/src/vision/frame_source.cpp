#include "vision/frame_source.hpp"

#include <chrono>

#include <arpa/inet.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <poll.h>
#include <sys/socket.h>
#include <unistd.h>

#include <opencv2/imgproc.hpp>
#include <opencv2/videoio.hpp>

#include "vision/frame_wire.hpp"

bool FrameSource::latest(Frame& out, long after_seq)
{
    cv::Mat i420;
    {
        std::lock_guard<std::mutex> lk(m_);
        if (newest_.seq <= after_seq || (newest_.bgr.empty() && newest_i420_.empty())) {
            return false;
        }
        out = newest_;  // cv::Mat shares the pixels; publish() always makes a new Mat, so this stays valid
        i420 = newest_i420_;
    }
    if (out.bgr.empty()) {
        cv::cvtColor(i420, out.bgr, cv::COLOR_YUV2BGR_I420);
        out.i420 = i420;
    }
    return true;
}

bool FrameSource::latest_gray(Frame& out, long after_seq)
{
    std::lock_guard<std::mutex> lk(m_);
    if (newest_.seq <= after_seq || (newest_.bgr.empty() && newest_i420_.empty())) {
        return false;
    }
    out = newest_;
    if (!newest_i420_.empty()) {
        out.gray = newest_i420_.rowRange(0, newest_i420_.rows * 2 / 3);   // the first plane; shares the pixels
        out.bgr = cv::Mat();
    }
    return true;
}

bool FrameSource::latest_raw(Frame& out, long after_seq)
{
    std::lock_guard<std::mutex> lk(m_);
    if (newest_.seq <= after_seq || (newest_.bgr.empty() && newest_i420_.empty())) {
        return false;
    }
    out = newest_;
    out.i420 = newest_i420_;
    return true;
}

long FrameSource::received() const
{
    std::lock_guard<std::mutex> lk(m_);
    return newest_.seq + 1;
}

void FrameSource::publish_i420(cv::Mat i420, double stamp_s, double rx_s, const std::vector<Detection>* dets)
{
    std::lock_guard<std::mutex> lk(m_);
    newest_.bgr = cv::Mat();
    newest_i420_ = std::move(i420);
    newest_.seq++;
    newest_.stamp_s = stamp_s;
    newest_.rx_s = rx_s;
    newest_.has_dets = dets != nullptr;
    newest_.dets = dets ? *dets : std::vector<Detection>{};
}

void FrameSource::publish(cv::Mat bgr, double stamp_s, double rx_s, const std::vector<Detection>* dets)
{
    std::lock_guard<std::mutex> lk(m_);
    newest_i420_ = cv::Mat();
    newest_.bgr = std::move(bgr);
    newest_.seq++;
    newest_.stamp_s = stamp_s;
    newest_.rx_s = rx_s;
    newest_.has_dets = dets != nullptr;
    newest_.dets = dets ? *dets : std::vector<Detection>{};
}

VideoFrameSource::~VideoFrameSource()
{
    stop_ = true;
    if (th_.joinable()) {
        th_.join();
    }
}

bool VideoFrameSource::start()
{
    cv::VideoCapture probe(path_);
    if (!probe.isOpened()) {
        return false;
    }
    probe.release();
    th_ = std::thread([this] {
        cv::VideoCapture cap(path_);
        const double fps = cap.get(cv::CAP_PROP_FPS) > 0 ? cap.get(cv::CAP_PROP_FPS) : 30.0;
        const auto t0 = std::chrono::steady_clock::now();
        long idx = 0;
        while (!stop_) {
            if (!realtime_) {
                while (!stop_ && taken_ < idx - 1) {  // wait until the pipeline took the previous frame
                    std::this_thread::sleep_for(std::chrono::milliseconds(1));
                }
            }
            cv::Mat f;
            if (!cap.read(f)) {
                break;
            }
            if (realtime_) {
                std::this_thread::sleep_until(t0 + std::chrono::duration<double>(idx / fps));
            }
            publish(f, idx / fps, now_());
            ++idx;
        }
        done_ = true;
    });
    return true;
}

NetworkFrameSource::~NetworkFrameSource()
{
    stop_ = true;
    if (th_.joinable()) {
        th_.join();
    }
    if (listen_fd_ >= 0) {
        ::close(listen_fd_);
    }
}

bool NetworkFrameSource::start()
{
    listen_fd_ = ::socket(AF_INET, SOCK_STREAM, 0);
    if (listen_fd_ < 0) {
        return false;
    }
    const int one = 1;
    ::setsockopt(listen_fd_, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(static_cast<uint16_t>(port_));
    a.sin_addr.s_addr = htonl(INADDR_ANY);
    if (::bind(listen_fd_, reinterpret_cast<sockaddr*>(&a), sizeof(a)) != 0 || ::listen(listen_fd_, 1) != 0) {
        return false;
    }
    th_ = std::thread([this] { serve(); });
    return true;
}

bool NetworkFrameSource::read_full(int fd, void* buf, std::size_t n)
{
    auto* p = static_cast<unsigned char*>(buf);
    while (n > 0 && !stop_) {
        pollfd pf{fd, POLLIN, 0};
        const int r = ::poll(&pf, 1, 500);
        if (r < 0) {
            return false;
        }
        if (r == 0) {
            continue;  // nothing yet; check stop_ and wait again
        }
        const ssize_t k = ::recv(fd, p, n, 0);
        if (k <= 0) {
            return false;  // closed or failed
        }
        p += k;
        n -= static_cast<std::size_t>(k);
        bytes_ += k;
    }
    return n == 0;
}

void NetworkFrameSource::serve()
{
    while (!stop_) {
        pollfd pf{listen_fd_, POLLIN, 0};
        if (::poll(&pf, 1, 200) <= 0) {
            continue;
        }
        const int fd = ::accept(listen_fd_, nullptr, nullptr);
        if (fd < 0) {
            continue;
        }
        const int one = 1, rcvbuf = 4 << 20;
        ::setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof(one));
        ::setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &rcvbuf, sizeof(rcvbuf));
        unsigned char hb[kFrameHeaderBytes];
        while (!stop_ && read_full(fd, hb, sizeof(hb))) {
            const auto h = parse_frame_header(hb);
            if (!h) {
                break;  // out of step: drop the connection, the sender reconnects
            }
            std::vector<Detection> dets;
            if (h->boxes) {
                std::uint32_t n = 0;
                if (!read_full(fd, &n, sizeof(n)) || n > kMaxWireBoxes) {
                    break;
                }
                std::vector<float> v(5 * n);
                if (n > 0 && !read_full(fd, v.data(), v.size() * sizeof(float))) {
                    break;
                }
                for (std::uint32_t i = 0; i < n; ++i) {
                    dets.push_back(Detection{Box{v[5 * i], v[5 * i + 1], v[5 * i + 2], v[5 * i + 3]}, v[5 * i + 4]});
                }
            }
            cv::Mat i420(static_cast<int>(h->height) * 3 / 2, static_cast<int>(h->width), CV_8UC1);
            if (!read_full(fd, i420.data, h->payload)) {
                break;
            }
            publish_i420(std::move(i420), h->stamp_s, now_(), h->boxes ? &dets : nullptr);
        }
        ::close(fd);
    }
}

#ifndef HAVE_GZ
std::unique_ptr<FrameSource> make_gazebo_source(const std::string&, NowFn)
{
    return nullptr;
}
#endif
