#include "vision/sim_noise.hpp"

#include <algorithm>
#include <cmath>

SimNoise::SimNoise(double sd_levels, unsigned seed, std::size_t table_len) : sd_(sd_levels), rng_(seed)
{
    if (sd_ <= 0.0 || table_len == 0) {
        return;
    }
    std::normal_distribution<double> g(0.0, sd_);
    table_.resize(table_len);
    for (auto& v : table_) {
        v = static_cast<std::int16_t>(std::clamp(std::lround(g(rng_)), -255L, 255L));
    }
}

void SimNoise::apply(std::uint8_t* data, std::size_t n)
{
    if (!active() || n == 0) {
        return;
    }
    const std::size_t len = table_.size();
    std::size_t at = rng_() % len;
    std::size_t done = 0;
    while (done < n) {
        const std::size_t run = std::min(n - done, len - at);
        const std::int16_t* t = table_.data() + at;
        std::uint8_t* d = data + done;
        for (std::size_t i = 0; i < run; ++i) {
            const int v = d[i] + t[i];
            d[i] = static_cast<std::uint8_t>(v < 0 ? 0 : (v > 255 ? 255 : v));
        }
        done += run;
        at = 0;
    }
}
