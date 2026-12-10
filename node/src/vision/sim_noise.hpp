// Camera noise for the simulation (key sim_noise_sd; added 2026-12-09). Gazebo's own camera <noise> setting loaded but
// never showed in the picture on this PC (docs/SIM_SETUP.md, "Camera noise in Gazebo"), so the node adds it after each
// frame arrives, before the detector and the classifier see it. Gaussian, the same spread on every sample, in levels of
// 255; a small real sensor in daylight is around 2-6 levels (an estimate, not measured on the AI Camera).
//
// The noise is drawn once into a long table; each frame starts at a random place in it, so a frame costs one pass of
// additions. Simulation only: on the drone the camera brings its own noise.
#pragma once

#include <cstddef>
#include <cstdint>
#include <random>
#include <vector>

class SimNoise {
public:
    SimNoise() = default;
    // sd_levels <= 0 leaves frames untouched. table_len: samples drawn up front (default 4 Mi, a bit more than one
    // 1280 x 960 colour frame).
    SimNoise(double sd_levels, unsigned seed, std::size_t table_len = std::size_t(1) << 22);
    bool active() const { return sd_ > 0.0 && !table_.empty(); }
    double sd() const { return sd_; }
    // Add noise in place to n samples of 0-255 (saturating at both ends).
    void apply(std::uint8_t* data, std::size_t n);

private:
    double sd_ = 0.0;
    std::vector<std::int16_t> table_;
    std::mt19937 rng_;
};
