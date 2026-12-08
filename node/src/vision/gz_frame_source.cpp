// Gazebo camera frames through Gazebo's transport library (gz-transport13, gz-msgs10: Gazebo Harmonic).
// Set GZ_PARTITION to the simulation's partition (run_sim.sh uses px4sim) before starting the node.
#include "vision/frame_source.hpp"

#include <gz/msgs/image.pb.h>
#include <gz/transport/Node.hh>

#include <opencv2/imgproc.hpp>

namespace {
class GzFrameSource : public FrameSource {
public:
    GzFrameSource(std::string topic, NowFn now) : topic_(std::move(topic)), now_(std::move(now)) {}
    bool start() override { return node_.Subscribe(topic_, &GzFrameSource::on_image, this); }
    std::string describe() const override { return "gazebo " + topic_; }

private:
    void on_image(const gz::msgs::Image& msg)
    {
        const double rx = now_();
        const int w = static_cast<int>(msg.width()), h = static_cast<int>(msg.height());
        const std::size_t step = msg.step() ? msg.step() : static_cast<std::size_t>(w) * 3;
        if (w <= 0 || h <= 0 || msg.data().size() < step * h) {
            return;
        }
        cv::Mat bgr;
        const auto* data = reinterpret_cast<const unsigned char*>(msg.data().data());
        switch (msg.pixel_format_type()) {
        case gz::msgs::PixelFormatType::RGB_INT8:
            cv::cvtColor(cv::Mat(h, w, CV_8UC3, const_cast<unsigned char*>(data), step), bgr, cv::COLOR_RGB2BGR);
            break;
        case gz::msgs::PixelFormatType::BGR_INT8:
            cv::Mat(h, w, CV_8UC3, const_cast<unsigned char*>(data), step).copyTo(bgr);
            break;
        default:
            return;  // other formats are not used by the drone's camera
        }
        const double stamp = msg.header().stamp().sec() + msg.header().stamp().nsec() * 1e-9;
        publish(std::move(bgr), stamp, rx);
    }

    std::string topic_;
    NowFn now_;
    gz::transport::Node node_;
};
} // namespace

std::unique_ptr<FrameSource> make_gazebo_source(const std::string& topic, NowFn now)
{
    return std::make_unique<GzFrameSource>(topic, std::move(now));
}
