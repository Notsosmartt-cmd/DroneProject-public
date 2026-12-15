#include "vision/identity_rules.hpp"

namespace {
IdScores scores(double t, double n, double c)
{
    IdScores s;
    s.p_target = t;
    s.p_not = n;
    s.p_cant = c;
    s.valid = true;
    return s;
}
} // namespace

IdScores truth_identity(const TruthFigure& f, const TruthIdParams& p, std::mt19937* rng)
{
    std::uniform_real_distribution<double> u(0.0, 1.0);
    if (rng && p.miss_prob > 0 && u(*rng) < p.miss_prob) {
        return scores(0.05, 0.05, 0.90);
    }
    bool target = f.is_target;
    if (rng && p.flip_prob > 0 && u(*rng) < p.flip_prob) {
        target = !target;
    }
    if (f.facing_deg <= p.front_deg) {
        return target ? scores(0.90, 0.05, 0.05) : scores(0.05, 0.90, 0.05);
    }
    if (f.facing_deg <= p.back_deg) {
        return target ? scores(0.60, 0.20, 0.20) : scores(0.20, 0.60, 0.20);
    }
    return scores(0.05, 0.05, 0.90);
}

IdScores colour_identity(const ColourStats& s, const ColourIdParams& p)
{
    if (s.pixels < p.min_pixels) {
        return scores(0.10, 0.10, 0.80);
    }
    if (s.matching >= p.match_share) {
        return scores(0.55, 0.25, 0.20);  // weak: ln(0.55/0.25) * 0.8 = 0.63 per frame
    }
    if (s.saturated >= p.other_share && s.matching <= p.other_match_max) {
        return scores(0.10, 0.75, 0.15);  // strong against: -1.71 per frame
    }
    return scores(0.15, 0.15, 0.70);
}

Box torso_box(const Box& b, double top, double bottom)
{
    const double h = b.h();
    return Box{b.x1, b.y1 + top * h, b.x2, b.y1 + bottom * h};
}

namespace {
int top_label(const IdScores& s)   // 0 target, 1 not target, 2 can't tell
{
    return s.p_target >= s.p_not && s.p_target >= s.p_cant ? 0 : (s.p_not >= s.p_cant ? 1 : 2);
}
} // namespace

IdScores torso_when_unsure(const IdScores& whole, const IdScores& torso)
{
    if (whole.valid && torso.valid && top_label(whole) == 2 && top_label(torso) == 0) {
        return torso;
    }
    return whole;
}

IdScores more_certain(const IdScores& whole, const IdScores& torso)
{
    if (!torso.valid) {
        return whole;
    }
    if (!whole.valid) {
        return torso;
    }
    return torso.p_cant < whole.p_cant ? torso : whole;
}
