// The library of what the models answer, made from extract.py's rows:  library OUT.bin FLIGHT.txt ...   (rows2bin.py writes the .txt's)
// input, binary: int32 n_pic, n_look, then rows of floats as extract.PIC and extract.SH name them.
#include "geometry.hpp"

#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <vector>

using namespace fast;

int main(int argc, char** argv)
{
    std::vector<Seen> S[2];
    std::vector<Look> L;
    const float nan = std::nanf("");
    for (int a = 2; a < argc; ++a) {
        std::ifstream in(argv[a], std::ios::binary);
        std::int32_t n[2] = {0, 0};
        in.read(reinterpret_cast<char*>(n), 8);
        std::vector<float> P(n[0] * 28), Q(n[1] * 22);
        in.read(reinterpret_cast<char*>(P.data()), P.size() * 4);
        in.read(reinterpret_cast<char*>(Q.data()), Q.size() * 4);
        if (!in) {
            std::cerr << argv[a] << " is cut off\n";
            return 1;
        }
        for (int who = 0; who < 2; ++who) {
            double last = -9;
            for (int i = 0; i < n[0]; ++i) {
                const float* r = &P[i * 28];
                if (int(r[1]) != who) {
                    continue;
                }
                const Lens c{r[2], r[3], r[4], r[5], r[6], r[7]};
                const Person p{r[8], r[9], r[10], r[11]};
                const Wall w{r[12] > 0, r[13], r[14], r[15], r[16]};
                const View v = view(c, p, w);
                if (!v.there || c.up < 0.7) {
                    continue;
                }
                if (r[0] - last > 0.12) {
                    S[who].push_back(Seen{-1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, {}});
                }
                last = r[0];
                Seen s{v.bin, r[17], nan, nan, nan, nan, r[22], r[23], r[24], r[25], r[26], v.cut > 0.01 ? 1.0f : 0.0f, like_of(v)};
                if (s.seen > 0) {
                    const double x1 = r[18], y1 = r[19], x2 = r[20], y2 = r[21];
                    s.top = y1 > 3 ? float((y1 - v.top) / v.scale) : nan;
                    s.bottom = s.edge > 0 ? float((y2 - H) / v.scale) : y2 < H - 3 ? float((y2 - v.bottom) / v.scale) : nan;
                    if (x1 > 3 && x2 < W - 3) {
                        s.middle = float((0.5 * (x1 + x2) - v.u) / v.scale);
                        s.width = float((x2 - x1) / v.scale);
                    }
                }
                S[who].push_back(s);
            }
            S[who].push_back(Seen{-1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, {}});
        }
        double last = -9;
        for (int i = 0; i < n[1]; ++i) {
            const float* r = &Q[i * 22];
            const Lens c{r[1], r[2], r[3], r[4], r[5], r[6]};
            const View v = view(c, Person{r[7], r[8], r[9], r[10]}, Wall{r[14] > 0, r[11], r[12], r[13], r[14]});
            if (!v.there || c.up < 0.7) {
                continue;
            }
            if (r[0] - last > 0.3) {
                L.push_back(Look{-1, 0, 0, 0, 0, 0, 0, 0, {}});
            }
            last = r[0];
            const double k = v.scale;
            L.push_back(Look{v.bin, r[15], float((r[16] - v.su1) / k), float((r[17] - v.sv1) / k), float((r[18] - v.su2) / k), float((r[19] - v.sv2) / k), r[20], r[21], like_of(v)});
        }
        L.push_back(Look{-1, 0, 0, 0, 0, 0, 0, 0, {}});
    }
    std::ofstream out(argv[1], std::ios::binary);
    const std::int32_t n[3] = {std::int32_t(S[0].size()), std::int32_t(S[1].size()), std::int32_t(L.size())};
    out.write(reinterpret_cast<const char*>(n), 12);
    for (auto& s : S) {
        out.write(reinterpret_cast<const char*>(s.data()), s.size() * sizeof(Seen));
    }
    out.write(reinterpret_cast<const char*>(L.data()), L.size() * sizeof(Look));
    // what is in it, by state, and how well the geometry fits
    const char* name[STATES] = {"whole", "feet cut", "half cut", "wall <.3", "wall <.5", "wall <.7", "crouch", "crouch+wall", "crouch+cut", "side cut", "head cut", "wall >.7"};
    for (int st = 0; st < STATES; ++st) {
        long m = 0, seen = 0, looks = 0, found = 0;
        std::vector<float> t, b, c, w, su, sv;
        for (auto& s : S[0]) {
            if (s.bin >= 0 && s.bin / (FACINGS * DISTANCES) == st) {
                ++m;
                seen += s.seen > 0;
                if (std::isfinite(s.top) && s.seen > 0) t.push_back(s.top);
                if (std::isfinite(s.bottom) && s.seen > 0) b.push_back(s.bottom);
                if (std::isfinite(s.middle) && s.seen > 0) { c.push_back(s.middle); w.push_back(s.width); }
            }
        }
        for (auto& l : L) {
            if (l.bin >= 0 && l.bin / (FACINGS * DISTANCES) == st) {
                ++looks;
                found += l.found > 0;
                if (l.found > 0) { su.push_back(0.5f * (l.u1 + l.u2)); sv.push_back(0.5f * (l.v1 + l.v2)); }
            }
        }
        auto q = [](std::vector<float>& x, double f) { if (x.empty()) return 0.0f; const size_t k = size_t(f * (x.size() - 1)); std::nth_element(x.begin(), x.begin() + k, x.end()); return x[k]; };
        std::printf("%-12s %6ld seen %.2f | 5/50/95%% top %+.2f %+.2f %+.2f bottom %+.2f %+.2f %+.2f middle %+.2f %+.2f %+.2f width %.2f %.2f %.2f | looks %5ld found %.2f  u %+.2f %+.2f v %+.2f %+.2f\n", name[st], m, m ? double(seen) / m : 0.0,
                    q(t, .05), q(t, .5), q(t, .95), q(b, .05), q(b, .5), q(b, .95), q(c, .05), q(c, .5), q(c, .95), q(w, .05), q(w, .5), q(w, .95), looks, looks ? double(found) / looks : 0.0, q(su, .05), q(su, .95), q(sv, .05), q(sv, .95));
    }
    std::printf("rows %d + %d, looks %d\n", n[0], n[1], n[2]);
}
