#include "vision/camera_source.hpp"

#ifndef HAVE_LIBCAMERA

std::unique_ptr<FrameSource> make_camera_source(const CameraParams&, NowFn, std::string& err)
{
    err = "this build has no libcamera (frame_source = camera needs the Pi's libcamera-dev)";
    return nullptr;
}

#else

#include <atomic>
#include <chrono>
#include <cstring>
#include <filesystem>
#include <map>
#include <mutex>

#include <fcntl.h>
#include <linux/videodev2.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <unistd.h>

#include <libcamera/libcamera.h>

namespace {

namespace fs = std::filesystem;
using namespace libcamera;

// The IMX500 driver's controls (as Picamera2 and rpicam-apps use them)
constexpr unsigned int kRoiCtrl = 0x00982900;        // inference window: 4 x uint32 left, top, width, height
constexpr unsigned int kNetworkFwCtrl = 0x00982901;  // a file descriptor of the .rpk to load onto the camera

// The IMX500's V4L2 sub-device, or -1.
int open_imx500_subdev()
{
    for (int i = 0; i < 32; ++i) {
        const fs::path dev = "/sys/class/video4linux/v4l-subdev" + std::to_string(i) + "/device";
        const fs::path mod = dev / "driver/module";
        std::error_code ec;
        if (fs::is_symlink(mod, ec) && fs::read_symlink(mod, ec).string().find("imx500") != std::string::npos) {
            return ::open(("/dev/v4l-subdev" + std::to_string(i)).c_str(), O_RDWR);
        }
    }
    return -1;
}

class CameraFrameSource : public FrameSource {
public:
    CameraFrameSource(CameraParams p, NowFn now) : p_(std::move(p)), now_(std::move(now)) {}
    ~CameraFrameSource() override { shutdown(); }
    bool chip_stats(double& dnn_ms, double& dsp_ms, long& dropped) const override
    {
        dnn_ms = chip_dnn_us_ >= 0 ? chip_dnn_us_ / 1000.0 : -1.0;
        dsp_ms = chip_dsp_us_ >= 0 ? chip_dsp_us_ / 1000.0 : -1.0;
        dropped = dropped_;
        return true;
    }

    // Loads the network (if any), opens and configures the camera. Returns "" or what went wrong.
    std::string open()
    {
        if (!p_.network.empty()) {
            if (!fs::exists(p_.network)) {
                return "imx500_network " + p_.network + " not found";
            }
            subdev_ = open_imx500_subdev();
            if (subdev_ < 0) {
                return "no IMX500 found (imx500_network is set, so the AI Camera is needed)";
            }
            // The inference window on the sensor: whole sensor, or a centred square
            SensorRect roi;
            if (p_.square_roi) {
                roi = SensorRect{(4056.0 - 3040.0) / 2, 0, 3040, 3040};
            }
            roi_ = roi;
            std::uint32_t r[4] = {std::uint32_t(roi.x), std::uint32_t(roi.y), std::uint32_t(roi.w), std::uint32_t(roi.h)};
            v4l2_ext_control c{};
            c.id = kRoiCtrl;
            c.size = sizeof(r);
            c.p_u32 = r;
            v4l2_ext_controls cs{};
            cs.count = 1;
            cs.controls = &c;
            if (ioctl(subdev_, VIDIOC_S_EXT_CTRLS, &cs) != 0) {
                return "cannot set the IMX500 inference window";
            }
            // Loading the network can take minutes the first time; frames arrive meanwhile without results.
            const int fd = ::open(p_.network.c_str(), O_RDONLY);
            if (fd < 0) {
                return "cannot open " + p_.network;
            }
            v4l2_control fw{kNetworkFwCtrl, fd};
            const int rc = ioctl(subdev_, VIDIOC_S_CTRL, &fw);
            ::close(fd);
            if (rc != 0) {
                return "the IMX500 refused the network file " + p_.network;
            }
        }

        cm_ = std::make_unique<CameraManager>();
        if (cm_->start() != 0) {
            return "cannot start libcamera";
        }
        if (cm_->cameras().empty()) {
            return "no camera found";
        }
        camera_ = cm_->cameras()[0];
        if (camera_->acquire() != 0) {
            return "the camera is in use by another program";
        }
        config_ = camera_->generateConfiguration({StreamRole::VideoRecording});
        if (!config_) {
            return "the camera gave no configuration";
        }
        StreamConfiguration& sc = config_->at(0);
        sc.size = Size(p_.width, p_.height);
        sc.pixelFormat = formats::YUV420;
        sc.bufferCount = 6;
        if (config_->validate() == CameraConfiguration::Invalid || camera_->configure(config_.get()) != 0) {
            return "cannot configure the camera for " + std::to_string(p_.width) + "x" + std::to_string(p_.height);
        }
        width_ = static_cast<int>(sc.size.width);
        height_ = static_cast<int>(sc.size.height);
        stride_ = static_cast<int>(sc.stride);
        stream_ = sc.stream();
        alloc_ = std::make_unique<FrameBufferAllocator>(camera_);
        if (alloc_->allocate(stream_) < 0) {
            return "cannot allocate camera buffers";
        }
        for (const auto& buf : alloc_->buffers(stream_)) {
            for (const auto& plane : buf->planes()) {
                const int fd = plane.fd.get();
                const std::size_t len = plane.offset + plane.length;
                if (maps_.count(fd) == 0 || maps_[fd].second < len) {
                    void* m = mmap(nullptr, len, PROT_READ, MAP_SHARED, fd, 0);
                    if (m == MAP_FAILED) {
                        return "cannot map a camera buffer";
                    }
                    maps_[fd] = {static_cast<std::uint8_t*>(m), len};
                }
            }
            std::unique_ptr<Request> req = camera_->createRequest();
            if (!req || req->addBuffer(stream_, buf.get()) != 0) {
                return "cannot create a camera request";
            }
            requests_.push_back(std::move(req));
        }
        return "";
    }

    bool start() override
    {
        camera_->requestCompleted.connect(this, &CameraFrameSource::completed);
        ControlList ctrls(controls::controls);
        const std::int64_t us = static_cast<std::int64_t>(1e6 / p_.fps);
        ctrls.set(controls::FrameDurationLimits, Span<const std::int64_t, 2>({us, us}));
        if (camera_->start(&ctrls) != 0) {
            return false;
        }
        running_ = true;
        for (auto& r : requests_) {
            camera_->queueRequest(r.get());
        }
        return true;
    }

    std::string describe() const override
    {
        std::string d = "camera " + std::to_string(width_) + "x" + std::to_string(height_) + " at " +
                        std::to_string(static_cast<int>(p_.fps)) + " fps";
        if (!p_.network.empty()) {
            d += ", on-camera detector " + p_.network + (p_.square_roi ? " (square window)" : " (whole sensor)");
        }
        return d;
    }

private:
    void completed(Request* req)
    {
        if (req->status() == Request::RequestCancelled || !running_) {
            return;
        }
        const double rx = now_();
        FrameBuffer* buf = req->buffers().begin()->second;
        const auto& planes = buf->planes();
        // Copy Y, U and V into one tightly packed I420 image (the ISP's rows may be padded to the stride)
        cv::Mat i420(height_ * 3 / 2, width_, CV_8UC1);
        if (planes.size() >= 3) {
            std::uint8_t* dst = i420.data;
            for (int pl = 0; pl < 3; ++pl) {
                const auto& m = maps_[planes[pl].fd.get()];
                const std::uint8_t* src = m.first + planes[pl].offset;
                const int w = pl == 0 ? width_ : width_ / 2, h = pl == 0 ? height_ : height_ / 2;
                const int s = pl == 0 ? stride_ : stride_ / 2;
                for (int y = 0; y < h; ++y) {
                    std::memcpy(dst, src + std::size_t(y) * s, w);
                    dst += w;
                }
            }
        }
        const ControlList& md = req->metadata();
        {   // the system log (P12): the chip's times, and pictures numbered but not delivered
#ifdef LIBCAMERA_HAS_RPI_VENDOR_CONTROLS_CNN_KPI_INFO
            if (auto k = md.get(controls::rpi::CnnKpiInfo)) {
                chip_dnn_us_ = (*k)[0];
                chip_dsp_us_ = (*k)[1];
            }
#endif
            const long sq = static_cast<long>(buf->metadata().sequence);
            if (last_sq_ >= 0 && sq > last_sq_ + 1) {
                dropped_ += sq - last_sq_ - 1;
            }
            last_sq_ = sq;
        }
        double stamp = rx;
        if (auto ts = md.get(controls::SensorTimestamp)) {
            stamp = static_cast<double>(*ts) * 1e-9;
        }
        std::vector<Detection> dets;
        bool have = false;
        if (!p_.network.empty()) {
            auto out = md.get(controls::rpi::CnnOutputTensor);
            auto info = md.get(controls::rpi::CnnOutputTensorInfo);
            if (out && info) {
                if (auto in = md.get(controls::rpi::CnnInputTensorInfo)) {
                    std::string name;
                    int w = 0, h = 0, ch = 0;
                    if (parse_cnn_input_info(in->data(), in->size(), name, w, h, ch) && w > 0 && h > 0) {
                        p_.decode.input_w = w;
                        p_.decode.input_h = h;
                    }
                }
                CnnOutputInfo oi;
                if (parse_cnn_output_info(info->data(), info->size(), oi)) {
                    SensorRect crop;
                    if (auto c = md.get(controls::ScalerCrop)) {
                        crop = SensorRect{double(c->x), double(c->y), double(c->width), double(c->height)};
                    }
                    std::string err;
                    for (const auto& d : decode_imx_detections(out->data(), out->size(), oi, p_.decode, &err)) {
                        dets.push_back(Detection{imx_to_image(d, roi_, crop, width_, height_), d.score});
                    }
                    have = err.empty();
                }
            }
        }
        publish_i420(std::move(i420), stamp, rx, have ? &dets : nullptr);
        req->reuse(Request::ReuseBuffers);
        camera_->queueRequest(req);
    }

    void shutdown()
    {
        if (running_) {
            running_ = false;
            camera_->stop();
            camera_->requestCompleted.disconnect(this, &CameraFrameSource::completed);
        }
        requests_.clear();
        for (auto& [fd, m] : maps_) {
            munmap(m.first, m.second);
        }
        maps_.clear();
        if (alloc_ && stream_) {
            alloc_->free(stream_);
        }
        alloc_.reset();
        if (camera_) {
            camera_->release();
            camera_.reset();
        }
        if (cm_) {
            cm_->stop();
            cm_.reset();
        }
        if (subdev_ >= 0) {
            ::close(subdev_);
            subdev_ = -1;
        }
    }

    CameraParams p_;
    NowFn now_;
    int subdev_ = -1;
    SensorRect roi_;
    std::atomic<long> chip_dnn_us_{-1}, chip_dsp_us_{-1}, dropped_{0};
    long last_sq_ = -1;
    std::unique_ptr<CameraManager> cm_;
    std::shared_ptr<Camera> camera_;
    std::unique_ptr<CameraConfiguration> config_;
    std::unique_ptr<FrameBufferAllocator> alloc_;
    Stream* stream_ = nullptr;
    std::vector<std::unique_ptr<Request>> requests_;
    std::map<int, std::pair<std::uint8_t*, std::size_t>> maps_;
    int width_ = 0, height_ = 0, stride_ = 0;
    std::atomic<bool> running_{false};
};

}  // namespace

std::unique_ptr<FrameSource> make_camera_source(const CameraParams& p, NowFn now, std::string& err)
{
    auto src = std::make_unique<CameraFrameSource>(p, std::move(now));
    err = src->open();
    if (!err.empty()) {
        return nullptr;
    }
    return src;
}

#endif
