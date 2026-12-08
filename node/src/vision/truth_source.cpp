#include "vision/truth_source.hpp"

#include <algorithm>
#include <cmath>
#include <sstream>

#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <unistd.h>

double iou(const Box& a, const Box& b)
{
    const double ix = std::max(0.0, std::min(a.x2, b.x2) - std::max(a.x1, b.x1));
    const double iy = std::max(0.0, std::min(a.y2, b.y2) - std::max(a.y1, b.y1));
    const double inter = ix * iy;
    const double uni = a.area() + b.area() - inter;
    return uni > 0 ? inter / uni : 0.0;
}

std::optional<TruthFigure> parse_truth_line(const std::string& line)
{
    std::istringstream in(line);
    std::string tag;
    TruthFigure f;
    int vis = 0, tgt = 0;
    if (!(in >> tag) || tag != "F") {
        return std::nullopt;
    }
    if (!(in >> f.t >> f.name >> vis >> f.box.x1 >> f.box.y1 >> f.box.x2 >> f.box.y2 >> f.facing_deg >> f.dist_m >>
          tgt >> f.covered)) {
        return std::nullopt;
    }
    f.visible = vis != 0;
    f.is_target = tgt != 0;
    return f;
}

TruthSource::~TruthSource()
{
    if (fd_ >= 0) {
        ::close(fd_);
    }
}

bool TruthSource::open()
{
    fd_ = ::socket(AF_INET, SOCK_DGRAM | SOCK_NONBLOCK, 0);
    if (fd_ < 0) {
        return false;
    }
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(static_cast<uint16_t>(port_));
    if (::inet_pton(AF_INET, bind_addr_.c_str(), &a.sin_addr) != 1) {
        return false;
    }
    return ::bind(fd_, reinterpret_cast<sockaddr*>(&a), sizeof(a)) == 0;
}

void TruthSource::add(const std::vector<TruthFigure>& figs)
{
    if (figs.empty()) {
        return;
    }
    samples_.push_back(figs);
    const double newest = figs.front().t;
    while (!samples_.empty() && newest - samples_.front().front().t > keep_s_) {
        samples_.pop_front();
    }
    // Simulation restarted (time went backwards): keep only the new sample.
    if (samples_.size() > 1 && samples_[samples_.size() - 2].front().t > newest + 1.0) {
        samples_.erase(samples_.begin(), samples_.end() - 1);
    }
}

void TruthSource::poll()
{
    if (fd_ < 0) {
        return;
    }
    char buf[8192];
    while (true) {
        const ssize_t n = ::recv(fd_, buf, sizeof(buf) - 1, 0);
        if (n <= 0) {
            break;
        }
        buf[n] = '\0';
        std::istringstream lines{std::string(buf)};
        std::string line;
        std::vector<TruthFigure> figs;
        while (std::getline(lines, line)) {
            if (auto f = parse_truth_line(line)) {
                figs.push_back(*f);
            }
        }
        add(figs);
        ++received_;
    }
}

std::vector<TruthFigure> TruthSource::at(double t, double max_gap_s) const
{
    const std::vector<TruthFigure>* best = nullptr;
    double gap = max_gap_s;
    for (const auto& s : samples_) {
        const double g = std::fabs(s.front().t - t);
        if (g <= gap) {
            gap = g;
            best = &s;
        }
    }
    return best ? *best : std::vector<TruthFigure>{};
}

const TruthFigure* find_target(const std::vector<TruthFigure>& figs)
{
    for (const auto& f : figs) {
        if (f.is_target) {
            return &f;
        }
    }
    return nullptr;
}

const TruthFigure* match_figure(const std::vector<TruthFigure>& figs, const Box& b, double min_iou)
{
    const TruthFigure* best = nullptr;
    double best_iou = min_iou;
    for (const auto& f : figs) {
        const double v = iou(f.box, b);
        if (v >= best_iou) {
            best_iou = v;
            best = &f;
        }
    }
    return best;
}
