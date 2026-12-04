#include "target/udp_source.hpp"

#include <arpa/inet.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <sstream>
#include <sys/socket.h>
#include <unistd.h>

std::optional<UdpLine> parse_udp_line(const std::string& s)
{
    std::istringstream in(s);
    UdpLine l;
    int seen = 0;
    if (!(in >> l.t >> seen >> l.u >> l.v >> l.h)) {
        return std::nullopt;
    }
    if (seen != 0 && seen != 1) {
        return std::nullopt;
    }
    l.seen = seen == 1;
    return l;
}

Sighting to_sighting(const UdpLine& l, const ImageGeometry& g)
{
    Sighting s;
    if (!l.seen) {
        return s;
    }
    s.seen = true;
    s.error_x = (l.u - g.width / 2.0) / (g.width / 2.0);
    const double want = g.desired_box_fraction * g.height;
    s.error_h = l.h > 0.0 ? (want - l.h) / want : 0.0;
    return s;
}

UdpSource::~UdpSource()
{
    if (fd_ >= 0) {
        close(fd_);
    }
}

bool UdpSource::open()
{
    fd_ = socket(AF_INET, SOCK_DGRAM, 0);
    if (fd_ < 0) {
        return false;
    }
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(static_cast<uint16_t>(port_));
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (bind(fd_, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) != 0) {
        return false;
    }
    return fcntl(fd_, F_SETFL, O_NONBLOCK) == 0;
}

void UdpSource::poll(double now_s)
{
    char buf[256];
    while (fd_ >= 0) {
        const ssize_t n = recv(fd_, buf, sizeof(buf) - 1, 0);
        if (n <= 0) {
            break;
        }
        buf[n] = '\0';
        if (auto l = parse_udp_line(buf)) {
            last_ = *l;
            last_rx_s_ = now_s;
            ++received_;
        }
    }
}

Sighting UdpSource::latest(double now_s) const
{
    if (now_s - last_rx_s_ > max_age_s_) {
        return Sighting{};
    }
    return to_sighting(last_, geom_);
}
