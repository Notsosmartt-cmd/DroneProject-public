// Target sightings received over UDP, one line per datagram:
//   <time s> <seen 0/1> <u px> <v px> <box height px>
// Phase 5: sent by tools/truth_bridge.py (the target's true position). Phase 8: the same interface can carry
// detections from another machine. A sighting older than max_age_s counts as "not seen", so a sender that stops
// leads to the lost-target timers, not to a stale command.
#pragma once

#include <optional>
#include <string>

#include "target/sweep_source.hpp"  // Sighting

struct UdpLine {
    double t = 0.0;
    bool seen = false;
    double u = -1.0, v = -1.0, h = 0.0;
};

// Parse one line; nullopt if malformed. Exposed for the unit tests.
std::optional<UdpLine> parse_udp_line(const std::string& s);

struct ImageGeometry {
    double width = 1280.0;
    double height = 960.0;
    double desired_box_fraction = 0.35;  // desired box height as a fraction of the image height
};

// Convert a line to controller errors (see Controller for the definitions).
Sighting to_sighting(const UdpLine& l, const ImageGeometry& g);

class UdpSource {
public:
    UdpSource(int port, double max_age_s, ImageGeometry g) : port_(port), max_age_s_(max_age_s), geom_(g) {}
    ~UdpSource();
    bool open();                         // bind 127.0.0.1:port, non-blocking
    // Read everything waiting, keep the newest line. now_s: the node's monotonic clock.
    void poll(double now_s);
    Sighting latest(double now_s) const;
    const UdpLine& last_line() const { return last_; }
    long received() const { return received_; }

private:
    int port_;
    double max_age_s_;
    ImageGeometry geom_;
    int fd_ = -1;
    UdpLine last_{};
    double last_rx_s_ = -1e9;
    long received_ = 0;
};
