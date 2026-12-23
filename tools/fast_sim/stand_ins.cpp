// In place of PX4, Gazebo's camera and the three models: the node's own classes, answered by the fast simulator's world.
#include "prelude.hpp"

#include <algorithm>
#include <cmath>

#include "link/px4_link.hpp"
#include "vision/detector.hpp"
#include "vision/frame_source.hpp"
#include "world.hpp"

using fast::World;

// ---- PX4 (link/px4_link.cpp)
bool Px4Link::connect(const std::string&, const std::string&, double)
{
    offboard_ = std::make_unique<mavsdk::Offboard>();
    return true;
}
bool Px4Link::link_ok() const { return true; }
bool Px4Link::offboard_active() const { return World::get().offboard(); }
bool Px4Link::armed() const { return true; }
bool Px4Link::in_air() const { return World::get().in_air(); }
void Px4Link::announce(const std::string&, bool) {}
double Px4Link::ground_speed_m_s() const { return 0.0; }       // the flight video's figures only (P11)
double Px4Link::battery_v() const { return 12.0; }
double Px4Link::relative_alt_m() const { return -World::get().pose().d; }
std::string Px4Link::flight_mode() const { return offboard_active() ? "Offboard" : "Hold"; }
bool Px4Link::pose(double& n, double& e, double& d, double& yaw, double& pitch, double* roll) const
{
    const auto p = World::get().pose();
    n = p.n, e = p.e, d = p.d, yaw = p.yaw, pitch = p.pitch;
    if (roll) {
        *roll = p.roll;
    }
    return true;
}
bool Px4Link::send_vision_velocity(double, double, double, double) { return true; }
bool Px4Link::wait_ready(double) { return true; }
bool Px4Link::arm_and_takeoff(double, double) { return true; }
bool Px4Link::goto_home(double, double, double) { return true; }
bool Px4Link::start_offboard() { return true; }
bool Px4Link::send_velocity(double forward, double yaw_rate, double down, double right)
{
    if (!offboard_) {
        return false;
    }
    World::get().command(forward, right, down, yaw_rate);
    return true;
}
bool Px4Link::send_position(double, double, double, double, double, double) { return true; }
void Px4Link::stop_offboard() { release(); }
void Px4Link::release()
{
    offboard_.reset();
    World::get().let_go();
}
void Px4Link::resume()
{
    if (!offboard_) {
        offboard_ = std::make_unique<mavsdk::Offboard>();
    }
}

// ---- the camera: fifteen pictures a second, as flown (vision_min_period_s takes every second one of Gazebo's thirty)
namespace {
class FastSource : public FrameSource {
public:
    explicit FastSource(NowFn now) : now_(std::move(now)) {}
    bool start() override
    {
        th_ = std::thread([this] {
            const cv::Mat grey(1280, 960, CV_8UC3, cv::Scalar(114, 114, 114));     // nobody looks at it; every picture shares it
            while (true) {
                World::get().check_end();
                publish(grey, World::get().sim_time(), now_());
                std::this_thread::sleep_for(std::chrono::microseconds(66667));
            }
        });
        return true;
    }
    std::string describe() const override { return "the fast simulator"; }

private:
    NowFn now_;
    std::thread th_;
};
} // namespace
std::unique_ptr<FrameSource> make_gazebo_source(const std::string&, NowFn now)
{
    World::get().load();
    return std::make_unique<FastSource>(std::move(now));
}

// ---- the models. The detector is the first to look at a picture, 1 ms after it was taken: it has the world take it.
namespace ncnn {
class Net {};
} // namespace ncnn
YoloDetector::YoloDetector() = default;
YoloDetector::~YoloDetector() = default;
bool YoloDetector::load(const std::string&, int, int) { return true; }
std::vector<Detection> YoloDetector::detect(const cv::Mat&, double min_score, double)
{
    World::get().take_picture();
    std::vector<Detection> out;
    for (int w = 0; w < 2; ++w) {
        const auto& a = World::get().answers()[w];
        if (a.seen && a.sure >= min_score) {
            out.push_back(Detection{Box{a.x1, a.y1, a.x2, a.y2}, a.sure});
        }
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(11));
    return out;
}
#ifdef HAS_SERVER
std::string YoloDetector::use_server(const std::string&) { return ""; }
#endif

namespace {
// whose box this is: the one it fits best (the torso's box lies inside its person's)
int whose(const Box& b)
{
    double best = 0.0;
    int who = 0;
    for (int w = 0; w < 2; ++w) {
        const auto& a = World::get().answers()[w];
        const double x = std::min(a.x2, b.x2) - std::max(a.x1, b.x1), y = std::min(a.y2, b.y2) - std::max(a.y1, b.y1);
        const double share = a.seen && x > 0 && y > 0 ? x * y / std::max(1.0, (a.x2 - a.x1) * (a.y2 - a.y1) + b.w() * b.h() - x * y) : 0.0;
        if (share > best) {
            best = share;
            who = w;
        }
    }
    return who;
}
} // namespace
ShirtClassifier::ShirtClassifier() = default;
ShirtClassifier::~ShirtClassifier() = default;
bool ShirtClassifier::load(const std::string&, int, int, const std::vector<std::string>&) { return true; }
IdScores ShirtClassifier::classify(const cv::Mat&, const Box& b) const
{
    std::this_thread::sleep_for(std::chrono::milliseconds(3));
    const auto& a = World::get().answers()[whose(b)];         // the recorded answers are those of both classifiers together
    IdScores s;
    s.p_target = a.p_t, s.p_not = a.p_n, s.p_cant = a.p_c, s.valid = a.valid;
    return s;
}

#ifndef NO_SHOULDERS
ShoulderFinder::ShoulderFinder() = default;
ShoulderFinder::~ShoulderFinder() = default;
bool ShoulderFinder::load(const std::string&, int, int) { return true; }
ShoulderPoints ShoulderFinder::find(const cv::Mat&, const Box& in) const
{
    // whose: the box in the piece has the size of the one in the picture
    const fast::Answer* a = World::get().answers();
    const auto off = [&](int w) { return a[w].seen ? std::fabs(a[w].x2 - a[w].x1 - in.w()) + std::fabs(a[w].y2 - a[w].y1 - in.h()) : 1e9; };
    const int w = off(1) < off(0) ? 1 : 0;
    const double dx = a[w].x1 - in.x1, dy = a[w].y1 - in.y1;
    const auto s = World::get().look(w);
    std::this_thread::sleep_for(std::chrono::milliseconds(40));
    ShoulderPoints p;
    p.ok = s.ok;
    p.u1 = s.u1 - dx, p.v1 = s.v1 - dy, p.u2 = s.u2 - dx, p.v2 = s.v2 - dy;
    p.sure = s.sure;
    p.wide_over_torso = s.wide;
    return p;
}
#endif
