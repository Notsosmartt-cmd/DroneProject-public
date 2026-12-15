// The identity check's rules, as pure functions (SIM_PLAN phase 6 step 5). Every mode answers target / not target /
// can't tell for each person, so the lock logic never changes between modes.
//
// truth (simulation): from the figure's true name and which way it faces the camera, following the labelling rule
//   in docs/DATA_QUALITY_SPEC.md point 8 (the print-bearing areas are the front panel and the outer sleeves):
//     facing the camera (within front_deg): the front shows: clear target / not target;
//     side on (front_deg to back_deg): a sleeve shows: weaker target / not target;
//     back to the camera (beyond back_deg): can't tell.
//   Optional faults: flip_prob swaps target and not target, miss_prob answers can't tell.
// colour: the share of strongly coloured torso pixels near the shirt's hue. A match is weak evidence only (a plain
//   shirt of the same colour matches too); a clearly different colour is strong evidence against.
#pragma once

#include <random>

#include "vision/types.hpp"

struct TruthIdParams {
    double front_deg = 60.0;
    double back_deg = 110.0;
    double flip_prob = 0.0;
    double miss_prob = 0.0;
};

IdScores truth_identity(const TruthFigure& f, const TruthIdParams& p, std::mt19937* rng = nullptr);

struct ColourStats {
    int pixels = 0;            // torso sample size
    double saturated = 0.0;    // share of strongly coloured pixels
    double matching = 0.0;     // share of pixels near the shirt's hue (strongly coloured ones only)
};

struct ColourIdParams {
    int min_pixels = 36;       // smaller samples: can't tell
    double match_share = 0.35; // at least this share near the hue: weak "target"
    double other_share = 0.35; // at least this share strongly coloured ...
    double other_match_max = 0.10;  // ... with at most this near the hue: "not target"
};

IdScores colour_identity(const ColourStats& s, const ColourIdParams& p);

// The torso crop (candidate C21, 2026-12-10): when a person is large in the picture the shirt classifier is also given
// the upper body alone (the box's width, rows top to bottom of its height: shoulders to hips), padded to a square as
// every classifier crop is, so the sleeve lettering keeps about five times the pixels. The torso classifier is trained
// on the same cut (sim/shirt_render/torso_cut.py).
Box torso_box(const Box& b, double top = 0.10, double bottom = 0.58);
// Of the whole-person answer and the torso answer, the one that can tell: the lower "can't tell" share wins, so the
// torso crop speaks when it reads the print and the whole person speaks otherwise. An invalid answer never wins.
IdScores more_certain(const IdScores& whole, const IdScores& torso);
// The torso answer only where the whole-person crop cannot read the person (its top label is "can't tell") and the
// torso crop reads "target": it settles back views at close range and never overrides a clear answer. In Gazebo
// (round R012) more_certain let the torso crop's "not target" on the wearer's back drain the lock (finding 94).
IdScores torso_when_unsure(const IdScores& whole, const IdScores& torso);
