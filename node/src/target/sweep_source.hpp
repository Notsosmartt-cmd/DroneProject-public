// Phase 4 stand-in for the detector: a target that drifts left and right in the image on a sine wave,
// with scheduled dropouts, so the controller and the lost-target timers can be exercised in SITL without vision.
#pragma once

#include <string>
#include <utility>
#include <vector>

struct Sighting {
    bool seen = false;
    double error_x = 0.0;  // as in Controller
    double error_h = 0.0;
};

class SweepSource {
public:
    // dropouts: "start:duration,start:duration" in seconds since tracking began, e.g. "20:0.3,35:1.5".
    SweepSource(double period_s, double amplitude, const std::string& dropouts);
    Sighting at(double t_s) const;
    const std::vector<std::pair<double, double>>& dropouts() const { return dropouts_; }

private:
    double period_s_;
    double amplitude_;
    std::vector<std::pair<double, double>> dropouts_;
};
