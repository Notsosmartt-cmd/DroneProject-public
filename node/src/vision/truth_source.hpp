// Every figure's true box, received over UDP from tools/truth_bridge.py (--figures-port, default 15551):
//   F <sim time s> <name> <visible 0/1> <x1> <y1> <x2> <y2> <facing deg> <distance m> <is target 0/1> <covered 0-1>
// one line per figure, one datagram per Gazebo pose message. Kept for a few seconds so a frame can be matched to
// the truth at its own capture time (the detector's delay would otherwise shift the truth against the image).
// Simulation only: used by the truth identity mode, the truth "detector" and the logs for scoring.
#pragma once

#include <deque>
#include <optional>
#include <string>
#include <vector>

#include "vision/types.hpp"

std::optional<TruthFigure> parse_truth_line(const std::string& line);

class TruthSource {
public:
    explicit TruthSource(int port, double keep_s = 5.0, std::string bind_addr = "127.0.0.1")
        : port_(port), keep_s_(keep_s), bind_addr_(std::move(bind_addr)) {}
    ~TruthSource();
    bool open();  // bind bind_addr:port (127.0.0.1; 0.0.0.0 on the Pi, phase 8), non-blocking
    void poll();  // read everything waiting
    // The figures at the sample nearest sim time t, if one lies within max_gap_s.
    std::vector<TruthFigure> at(double t, double max_gap_s = 0.1) const;
    // Exposed for the unit tests: add one datagram's figures (all with the same time).
    void add(const std::vector<TruthFigure>& figs);
    long received() const { return received_; }

private:
    int port_;
    double keep_s_;
    std::string bind_addr_;
    int fd_ = -1;
    std::deque<std::vector<TruthFigure>> samples_;  // oldest first, each with one sim time
    long received_ = 0;
};

// The true target among figures, if present.
const TruthFigure* find_target(const std::vector<TruthFigure>& figs);
// The figure whose box best matches b (IoU at least min_iou), or nullptr.
const TruthFigure* match_figure(const std::vector<TruthFigure>& figs, const Box& b, double min_iou = 0.3);
