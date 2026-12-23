// Where camera frames come from (SIM_PLAN phase 6 step 1). The detector, tracker and controller never change between
// these; only the config's frame_source line does:
//   gazebo  the drone's camera in Gazebo, through Gazebo's transport library (this PC, phases 6-7)
//   video   a video file, played at its own rate or as fast as the pipeline takes it (offline tests, the Pi bench)
//   network frames from the PC (phase 8)
//   camera  the Pi camera through libcamera (the real drone; vision/camera_source.hpp), with the AI Camera's own
//           detections attached to the frames that have them
#pragma once

#include <functional>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <atomic>

#include <opencv2/core.hpp>

#include "vision/types.hpp"

struct Frame {
    cv::Mat bgr;
    cv::Mat i420;           // the camera's picture as it came (brightness and colour apart), where the source gives it so; for the videos
    cv::Mat gray;           // the brightness alone, as the camera delivers it; only from latest_gray()
    long seq = -1;          // increases by one per frame received
    double stamp_s = 0.0;   // capture time on the source's clock (Gazebo: simulation time; video: frame / fps)
    double rx_s = 0.0;      // when the node received it, node clock
    bool has_dets = false;          // the source detected people itself (the AI Camera) for this frame
    std::vector<Detection> dets;    // those people, in this frame's pixels
};

using NowFn = std::function<double()>;

class FrameSource {
public:
    virtual ~FrameSource() = default;
    virtual bool start() = 0;
    // Copy the newest frame into out if it is newer than after_seq. Returns false if there is none.
    bool latest(Frame& out, long after_seq);
    // The same without making a colour picture where the source delivers its brightness separately (the Pi's camera): gray
    // is set and bgr left empty. Other sources give bgr as latest() does. For the ground speed, which needs brightness
    // only, at every frame: turning each one into colour and back cost the Pi about 10 ms (2026-12-12).
    bool latest_gray(Frame& out, long after_seq);
    // The same as it came, nothing turned into colour: i420 or bgr is set. For the flight videos.
    bool latest_raw(Frame& out, long after_seq);
    virtual std::string describe() const = 0;
    virtual bool finished() const { return false; }  // a video that has ended
    // The camera chip's own figures for the system log (P12): its detector's time and its DSP's for the last picture, ms, and the
    // pictures the camera numbered but never delivered since the start. False where the source has none.
    virtual bool chip_stats(double& /*dnn_ms*/, double& /*dsp_ms*/, long& /*dropped*/) const { return false; }
    long received() const;

protected:
    // dets: people the source detected itself in this frame (nullptr: the source has no result for it).
    void publish(cv::Mat bgr, double stamp_s, double rx_s, const std::vector<Detection>* dets = nullptr);
    // A frame as raw I420 ((height * 3 / 2) rows by width, one byte per sample). It is turned into BGR only when the
    // pipeline takes it, so frames that arrive faster than the pipeline works cost no colour conversion.
    void publish_i420(cv::Mat i420, double stamp_s, double rx_s, const std::vector<Detection>* dets = nullptr);

private:
    mutable std::mutex m_;
    Frame newest_;
    cv::Mat newest_i420_;
};

class VideoFrameSource : public FrameSource {
public:
    // realtime: play at the file's frame rate (frames the pipeline is too slow for are skipped, as with a camera);
    // otherwise hand over every frame, waiting for the pipeline to take each one.
    VideoFrameSource(std::string path, NowFn now, bool realtime) : path_(std::move(path)), now_(std::move(now)), realtime_(realtime) {}
    ~VideoFrameSource() override;
    bool start() override;
    std::string describe() const override { return "video " + path_; }
    bool finished() const override { return done_; }
    // Non-realtime mode: the pipeline calls this when it has taken a frame.
    void taken(long seq) { taken_ = seq; }

private:
    std::string path_;
    NowFn now_;
    bool realtime_;
    std::thread th_;
    std::atomic<bool> stop_{false}, done_{false};
    std::atomic<long> taken_{-1};
};

// Frames sent by the PC over TCP (phase 8: the Pi's node and detector run on the Pi, Gazebo stays on the PC). Listens
// on the port; the sender (frame_sender, src/frame_sender.cpp) connects and sends one frame after another in the
// format of vision/frame_wire.hpp. When the connection drops it waits for the next one. Works on any Linux
// with OpenCV: no Gazebo library needed on the Pi.
class NetworkFrameSource : public FrameSource {
public:
    NetworkFrameSource(int port, NowFn now) : port_(port), now_(std::move(now)) {}
    ~NetworkFrameSource() override;
    bool start() override;
    std::string describe() const override { return "network frames on tcp port " + std::to_string(port_); }
    long bytes_received() const { return bytes_; }

private:
    void serve();
    bool read_full(int fd, void* buf, std::size_t n);
    int port_;
    NowFn now_;
    int listen_fd_ = -1;
    std::thread th_;
    std::atomic<bool> stop_{false};
    std::atomic<long> bytes_{0};
};

// Built only when Gazebo's transport library is found (HAVE_GZ).
std::unique_ptr<FrameSource> make_gazebo_source(const std::string& topic, NowFn now);
