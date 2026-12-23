#include "vision/flight_recorder.hpp"

#include <algorithm>
#include <chrono>
#include <csignal>
#include <cstdio>
#include <ctime>
#include <filesystem>
#include <memory>
#include <sstream>

#include <fcntl.h>
#include <spawn.h>
#include <sys/resource.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <unistd.h>

#include <opencv2/imgproc.hpp>

extern char** environ;
namespace fs = std::filesystem;

namespace {

void lower_this_thread()
{
    setpriority(PRIO_PROCESS, static_cast<id_t>(syscall(SYS_gettid)), 15);
}

// each of the three planes turned on its own
cv::Mat turn_i420(const cv::Mat& in, int roll_deg)
{
    const int code = roll_deg == 90 ? cv::ROTATE_90_COUNTERCLOCKWISE : roll_deg == 180 ? cv::ROTATE_180 : roll_deg == 270 ? cv::ROTATE_90_CLOCKWISE : -1;
    if (code < 0) {
        return in;
    }
    const int w = in.cols, h = in.rows * 2 / 3;
    const int uw = roll_deg == 180 ? w : h, uh = roll_deg == 180 ? h : w;
    cv::Mat out(uh * 3 / 2, uw, CV_8UC1);
    auto plane = [](const cv::Mat& m, int pw, int ph, std::size_t at) { return cv::Mat(ph, pw, CV_8UC1, const_cast<std::uint8_t*>(m.data) + at); };
    const std::size_t y = std::size_t(w) * h, c = y / 4;
    cv::Mat a = plane(out, uw, uh, 0), b = plane(out, uw / 2, uh / 2, y), d = plane(out, uw / 2, uh / 2, y + c);
    cv::rotate(plane(in, w, h, 0), a, code);
    cv::rotate(plane(in, w / 2, h / 2, y), b, code);
    cv::rotate(plane(in, w / 2, h / 2, y + c), d, code);
    return out;
}

}  // namespace

FlightRecorder::~FlightRecorder()
{
    if (going_) {
        end();
    }
    if (ending_.joinable()) {
        ending_.join();
    }
}

std::string FlightRecorder::setup(const Config& cfg, FrameSource* source, int roll_deg)
{
    const std::string dir = cfg.str("flight_videos", "");
    if (dir.empty()) {
        return "";
    }
    source_ = source;
    roll_ = roll_deg;
    codec_ = cfg.str("flight_video_codec", "h264_v4l2m2m");
    rate_clear_ = cfg.str("flight_video_rate", "5M");
    rate_marked_ = cfg.str("flight_video_marked_rate", "1500k");
    after_s_ = cfg.num("flight_video_after_s", after_s_);
    min_free_mb_ = cfg.num("flight_video_min_free_mb", min_free_mb_);
    std::error_code ec;
    fs::create_directories(dir, ec);
    if (ec) {
        return "cannot make " + dir;
    }
    std::signal(SIGPIPE, SIG_IGN);   // an encoder that dies must not take the node with it
    dir_ = dir;
    return "";
}

void FlightRecorder::armed(bool armed, double t, const std::string& caption)
{
    if (!on()) {
        return;
    }
    {
        std::lock_guard<std::mutex> lk(m_);
        caption_ = caption;
    }
    if (armed) {
        off_since_ = -1.0;
        if (!going_) {
            begin();
        }
    } else if (going_) {
        if (off_since_ < 0) {
            off_since_ = t;
        } else if (t - off_since_ >= after_s_) {
            off_since_ = -1.0;
            end();
        }
    }
}

std::string FlightRecorder::take_news()
{
    std::lock_guard<std::mutex> lk(m_);
    return std::exchange(news_, std::string());
}

void FlightRecorder::begin()
{
    if (ending_.joinable()) {
        ending_.join();          // the last flight's files; a second at most
    }
    going_ = true;               // also when it cannot record: asked once a flight
    std::error_code ec;
    const auto space = fs::space(dir_, ec);
    if (ec || double(space.available) / 1e6 < min_free_mb_) {
        std::lock_guard<std::mutex> lk(m_);
        news_ = "NO VIDEO: the Pi's card is full";
        return;
    }
    int n = 0;
    for (const auto& e : fs::directory_iterator(dir_, ec)) {
        n = std::max(n, std::atoi(e.path().filename().c_str()));
    }
    char name[64];
    const std::time_t now = std::time(nullptr);
    std::tm tm{};
    localtime_r(&now, &tm);
    const int k = std::snprintf(name, sizeof(name), "%03d_", n + 1);
    std::strftime(name + k, sizeof(name) - std::size_t(k), "%Y%m%d_%H%M%S", &tm);
    flight_ = dir_ + "/" + name;
    fs::create_directories(flight_, ec);
    clear_n_ = marked_n_ = 0;
    {
        std::lock_guard<std::mutex> lk(m_);
        waiting_ = false;
        news_ = std::string("recording flight ") + name;
    }
    clear_ = std::thread([this] { run_clear(); });
    marked_ = std::thread([this] { run_marked(); });
}

void FlightRecorder::end()
{
    going_ = false;
    if (!clear_.joinable()) {
        return;
    }
    auto a = std::make_shared<std::thread>(std::move(clear_)), b = std::make_shared<std::thread>(std::move(marked_));
    ending_ = std::thread([this, a, b] {
        a->join();
        b->join();
        std::lock_guard<std::mutex> lk(m_);
        news_ = clear_n_ > 0 ? "videos saved: " + std::to_string(clear_n_) + " and " + std::to_string(marked_n_) + " pictures" : "NO VIDEO was written";
    });
}

bool FlightRecorder::open(Encoder& e, const std::string& path, int w, int h, const std::string& rate) const
{
    int p[2];
    if (::pipe2(p, O_CLOEXEC) != 0) {
        return false;
    }
    ::fcntl(p[1], F_SETPIPE_SZ, 1 << 20);
    const std::string size = std::to_string(w) + "x" + std::to_string(h);
    std::vector<std::string> a = {"ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-use_wallclock_as_timestamps", "1", "-f", "rawvideo", "-pix_fmt", "yuv420p",
                                  "-s", size, "-framerate", "30", "-i", "pipe:0", "-fps_mode", "passthrough", "-c:v", codec_, "-b:v", rate, "-g", "30"};
    if (codec_ == "libx264") {
        a.insert(a.end(), {"-preset", "ultrafast"});
    }
    a.insert(a.end(), {"-f", "mpegts", "-flush_packets", "1", path});
    std::vector<char*> av;
    for (auto& s : a) {
        av.push_back(s.data());
    }
    av.push_back(nullptr);
    posix_spawn_file_actions_t fa;
    posix_spawn_file_actions_init(&fa);
    posix_spawn_file_actions_adddup2(&fa, p[0], 0);
    posix_spawn_file_actions_addopen(&fa, 2, (path + ".log").c_str(), O_WRONLY | O_CREAT | O_TRUNC, 0644);
    posix_spawn_file_actions_addclosefrom_np(&fa, 3);     // not the Pixhawk's lead, nor the camera
    const int rc = posix_spawnp(&e.pid, "ffmpeg", &fa, nullptr, av.data(), environ);
    posix_spawn_file_actions_destroy(&fa);
    ::close(p[0]);
    if (rc != 0) {
        ::close(p[1]);
        e.pid = -1;
        return false;
    }
    setpriority(PRIO_PROCESS, static_cast<id_t>(e.pid), 10);
    e.fd = p[1];
    e.path = path;
    return true;
}

bool FlightRecorder::write(Encoder& e, const cv::Mat& i420)
{
    const std::uint8_t* d = i420.data;
    std::size_t n = i420.total();
    while (n > 0) {
        const ssize_t k = ::write(e.fd, d, n);
        if (k < 0 && errno == EINTR) {
            continue;
        }
        if (k <= 0) {
            return false;
        }
        d += k;
        n -= std::size_t(k);
    }
    ++e.frames;
    return true;
}

void FlightRecorder::close(Encoder& e)
{
    if (e.fd >= 0) {
        ::close(e.fd);
        e.fd = -1;
    }
    if (e.pid > 0) {
        for (int i = 0; i < 100 && ::waitpid(e.pid, nullptr, WNOHANG) == 0; ++i) {
            if (i == 80) {
                ::kill(e.pid, SIGKILL);
            }
            std::this_thread::sleep_for(std::chrono::milliseconds(50));
        }
        e.pid = -1;
    }
    for (const std::string& p : {e.path, fs::path(e.path).parent_path().string()}) {     // on the card, not only in memory
        const int fd = ::open(p.c_str(), O_RDONLY | O_CLOEXEC);
        if (fd >= 0) {
            ::fsync(fd);
            ::close(fd);
        }
    }
}

cv::Mat FlightRecorder::upright(const Frame& f) const
{
    if (!f.i420.empty()) {
        return turn_i420(f.i420, roll_);
    }
    cv::Mat y;
    if (!f.bgr.empty()) {
        cv::cvtColor(f.bgr, y, cv::COLOR_BGR2YUV_I420);
        y = turn_i420(y, roll_);
    }
    return y;
}

void FlightRecorder::run_clear()
{
    lower_this_thread();
    Encoder e;
    long last = -1;
    while (going_) {
        Frame f;
        if (!source_->latest_raw(f, last)) {
            std::this_thread::sleep_for(std::chrono::milliseconds(4));
            continue;
        }
        last = f.seq;
        const cv::Mat pic = upright(f);
        if (pic.empty()) {
            continue;
        }
        if (e.fd < 0 && (e.frames > 0 || !open(e, flight_ + "/clear.ts", pic.cols, pic.rows * 2 / 3, rate_clear_))) {
            break;
        }
        if (!write(e, pic)) {
            break;
        }
        clear_n_ = e.frames;
    }
    close(e);
}

void FlightRecorder::detected(const Frame& f, std::vector<MarkedBox> boxes)
{
    if (!going_) {
        return;
    }
    std::lock_guard<std::mutex> lk(m_);
    job_ = f;                                  // the pixels are shared, not copied
    job_boxes_ = std::move(boxes);
    waiting_ = true;
}

void FlightRecorder::run_marked()
{
    lower_this_thread();
    Encoder e;
    while (going_) {
        Frame f;
        std::vector<MarkedBox> boxes;
        std::string caption;
        {
            std::lock_guard<std::mutex> lk(m_);
            if (waiting_) {
                f = job_;
                boxes = std::move(job_boxes_);
                caption = caption_;
                waiting_ = false;
            }
        }
        if (f.seq < 0) {
            std::this_thread::sleep_for(std::chrono::milliseconds(4));
            continue;
        }
        cv::Mat up = upright(f);
        if (up.empty()) {
            continue;
        }
        // each plane halved, then in colour, so that little is moved about
        const int w = up.cols, h = up.rows * 2 / 3, sw = w / 4 * 2, sh = h / 4 * 2;
        cv::Mat small(sh * 3 / 2, sw, CV_8UC1), bgr;
        const std::size_t y = std::size_t(w) * h, sy = std::size_t(sw) * sh;
        auto halve = [&](std::size_t from, int fw, int fh, std::size_t to, int tw, int th) {
            cv::Mat out(th, tw, CV_8UC1, small.data + to);
            cv::resize(cv::Mat(fh, fw, CV_8UC1, up.data + from), out, out.size(), 0, 0, cv::INTER_AREA);
        };
        halve(0, w, h, 0, sw, sh);
        halve(y, w / 2, h / 2, sy, sw / 2, sh / 2);
        halve(y + y / 4, w / 2, h / 2, sy + sy / 4, sw / 2, sh / 2);
        cv::cvtColor(small, bgr, cv::COLOR_YUV2BGR_I420);
        const double k = double(sw) / w;
        auto text = [&](const std::string& s, cv::Point p, const cv::Scalar& c) {
            cv::putText(bgr, s, p, cv::FONT_HERSHEY_SIMPLEX, 0.45, cv::Scalar(0, 0, 0), 3);
            cv::putText(bgr, s, p, cv::FONT_HERSHEY_SIMPLEX, 0.45, c, 1);
        };
        // The owner's standard since 2026-12-20 (problem P11): the wearer's box green and how sure the shirt check is of the shirt,
        // everybody else a thin red box without words; two lines at the bottom, the first in the colour of the state, with the people counted.
        const cv::Scalar green(60, 220, 60), red(60, 60, 230), amber(40, 210, 230), white(255, 255, 255);
        for (const auto& b : boxes) {
            const cv::Rect r(int(b.box.x1 * k), int(b.box.y1 * k), int((b.box.x2 - b.box.x1) * k), int((b.box.y2 - b.box.y1) * k));
            cv::rectangle(bgr, r, b.followed ? green : red, b.followed ? 3 : 1);
            if (b.followed) {
                char s[32];
                if (b.shirt >= 0.0F) {
                    std::snprintf(s, sizeof(s), "YOU %.0f%%", b.shirt * 100.0);
                } else {
                    std::snprintf(s, sizeof(s), "YOU");
                }
                text(s, cv::Point(std::max(2, r.x), std::max(14, r.y - 5)), green);
            }
        }
        std::istringstream lines(caption);
        std::string ln;
        for (int at = sh - 28, n = 0; std::getline(lines, ln); at += 18, ++n) {
            cv::Scalar c = white;
            if (n == 0) {          // "G|...", "A|..." or "R|...": the colour of the first line; then the people in view
                if (ln.size() >= 2 && ln[1] == '|') {
                    c = ln[0] == 'G' ? green : ln[0] == 'A' ? amber : ln[0] == 'R' ? red : white;
                    ln = ln.substr(2);
                }
                // then, after tabs (P12): the processor's load in white, any warning (LOW V, HOT) in red
                std::vector<std::string> part;
                for (std::size_t i = 0, e; i <= ln.size(); i = e + 1) {
                    e = std::min(ln.find('\t', i), ln.size());
                    part.push_back(ln.substr(i, e - i));
                }
                part[0] += "   " + std::to_string(boxes.size()) + (boxes.size() == 1 ? " person" : " people");
                int x = 6;
                for (std::size_t i = 0; i < part.size(); ++i) {
                    const std::string seg = (i ? "   " : "") + part[i];
                    text(seg, cv::Point(x, at), i == 0 ? c : i == 1 ? white : red);
                    x += cv::getTextSize(seg, cv::FONT_HERSHEY_SIMPLEX, 0.45, 1, nullptr).width;
                }
                continue;
            }
            text(ln, cv::Point(6, at), c);
        }
        cv::cvtColor(bgr, small, cv::COLOR_BGR2YUV_I420);
        if (e.fd < 0 && (e.frames > 0 || !open(e, flight_ + "/detect.ts", sw, sh, rate_marked_))) {
            break;
        }
        if (!write(e, small)) {
            break;
        }
        marked_n_ = e.frames;
    }
    close(e);
}
