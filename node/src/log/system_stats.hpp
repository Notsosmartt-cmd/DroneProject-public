// The Pi's own figures during a flight, once a second (problem P12, the owner 2026-12-20): processor load in all and per core,
// temperature, processor clock, the firmware's under-voltage and throttling flags, memory left. Read from /proc and /sys on a
// thread of its own at the lowest priority; the flags come from `vcgencmd get_throttled` every 2 s, as pi-power-watch does.
// Off unless a config says system_log = true: the fast simulator runs everything on one thread and must not get one more.
#pragma once

#include <array>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <sys/resource.h>

struct SystemSnapshot {
    bool valid = false;
    double cpu_pct = -1.0;                        // all four cores together, 0 to 100
    std::array<double, 4> core_pct{-1, -1, -1, -1};
    double temp_c = -1.0;
    double arm_mhz = -1.0;
    long throttled = -1;                          // vcgencmd's bits; -1 not read
    bool under_voltage_now = false;               // bit 0, or the rpi_volt alarm
    bool hot_now = false;                         // bits 1 to 3: clock capped, throttled, soft temperature limit
    double mem_avail_mb = -1.0;
};

class SystemStats {
public:
    ~SystemStats() { stop(); }
    void start()
    {
        if (going_) {
            return;
        }
        going_ = true;
        th_ = std::thread([this] { run(); });
    }
    void stop()
    {
        going_ = false;
        if (th_.joinable()) {
            th_.join();
        }
    }
    SystemSnapshot latest() const
    {
        std::lock_guard<std::mutex> lk(m_);
        return snap_;
    }

private:
    static bool read_first(const char* path, std::string& out)
    {
        std::ifstream f(path);
        return static_cast<bool>(std::getline(f, out));
    }
    void run()
    {
        setpriority(PRIO_PROCESS, 0, 19);
        std::array<unsigned long long, 5> busy0{}, all0{};
        bool have0 = false;
        int n = 0;
        long throttled = -1;
        while (going_) {
            SystemSnapshot s;
            std::array<unsigned long long, 5> busy{}, all{};
            {
                std::ifstream f("/proc/stat");
                std::string line;
                for (int i = 0; i < 5 && std::getline(f, line); ++i) {   // "cpu" then cpu0 to cpu3
                    std::istringstream in(line);
                    std::string name;
                    unsigned long long v[8] = {};
                    in >> name;
                    for (auto& x : v) {
                        in >> x;
                    }
                    const unsigned long long idle = v[3] + v[4];
                    all[i] = v[0] + v[1] + v[2] + v[3] + v[4] + v[5] + v[6] + v[7];
                    busy[i] = all[i] - idle;
                }
            }
            if (have0) {
                for (int i = 0; i < 5; ++i) {
                    const double d = double(all[i] - all0[i]);
                    const double p = d > 0 ? 100.0 * double(busy[i] - busy0[i]) / d : -1.0;
                    if (i == 0) {
                        s.cpu_pct = p;
                    } else {
                        s.core_pct[i - 1] = p;
                    }
                }
            }
            busy0 = busy;
            all0 = all;
            have0 = true;
            std::string t;
            if (read_first("/sys/class/thermal/thermal_zone0/temp", t)) {
                s.temp_c = std::atof(t.c_str()) / 1000.0;
            }
            if (read_first("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq", t)) {
                s.arm_mhz = std::atof(t.c_str()) / 1000.0;
            }
            {
                std::ifstream f("/proc/meminfo");
                std::string key;
                long kb = 0;
                std::string unit;
                while (f >> key >> kb >> unit) {
                    if (key == "MemAvailable:") {
                        s.mem_avail_mb = kb / 1024.0;
                        break;
                    }
                }
            }
            if (n++ % 2 == 0) {                   // every 2 s: a process of its own, about 10 ms
                if (FILE* p = popen("vcgencmd get_throttled 2>/dev/null", "r")) {
                    char buf[64] = {};
                    if (std::fgets(buf, sizeof(buf), p)) {
                        if (const char* eq = std::strchr(buf, '=')) {
                            throttled = std::strtol(eq + 1, nullptr, 16);
                        }
                    }
                    pclose(p);
                }
            }
            s.throttled = throttled;
            bool volt_alarm = false;
            for (const char* path : {"/sys/class/hwmon/hwmon0/in0_lcrit_alarm", "/sys/class/hwmon/hwmon1/in0_lcrit_alarm",
                                     "/sys/class/hwmon/hwmon2/in0_lcrit_alarm"}) {
                if (read_first(path, t) && std::atoi(t.c_str()) != 0) {
                    volt_alarm = true;
                }
            }
            s.under_voltage_now = volt_alarm || (throttled > 0 && (throttled & 0x1));
            s.hot_now = throttled > 0 && (throttled & 0xE);
            s.valid = true;
            {
                std::lock_guard<std::mutex> lk(m_);
                snap_ = s;
            }
            for (int i = 0; i < 10 && going_; ++i) {
                std::this_thread::sleep_for(std::chrono::milliseconds(100));
            }
        }
    }

    std::atomic<bool> going_{false};
    std::thread th_;
    mutable std::mutex m_;
    SystemSnapshot snap_;
};
