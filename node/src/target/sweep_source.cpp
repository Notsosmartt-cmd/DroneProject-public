#include "target/sweep_source.hpp"

#include <cmath>
#include <sstream>
#include <stdexcept>

SweepSource::SweepSource(double period_s, double amplitude, const std::string& dropouts)
    : period_s_(period_s), amplitude_(amplitude)
{
    std::stringstream ss(dropouts);
    std::string item;
    while (std::getline(ss, item, ',')) {
        if (item.find_first_not_of(" \t") == std::string::npos) {
            continue;
        }
        const auto colon = item.find(':');
        if (colon == std::string::npos) {
            throw std::runtime_error("dropout must be start:duration, got " + item);
        }
        dropouts_.emplace_back(std::stod(item.substr(0, colon)), std::stod(item.substr(colon + 1)));
    }
}

Sighting SweepSource::at(double t_s) const
{
    for (const auto& [start, dur] : dropouts_) {
        if (t_s >= start && t_s < start + dur) {
            return Sighting{};
        }
    }
    constexpr double kTwoPi = 6.283185307179586;
    Sighting s;
    s.seen = true;
    s.error_x = period_s_ > 0 ? amplitude_ * std::sin(kTwoPi * t_s / period_s_) : 0.0;
    s.error_h = 0.0;
    return s;
}
