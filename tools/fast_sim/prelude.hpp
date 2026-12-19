// Put in front of every source file of the node when the fast simulator is built (tools/fast_sim/build.sh: -include). The node's own
// files stay as they are: after this header the clock, the sleeps and the threads they name are the simulator's (wiki problem S36).
//
// One thread runs at a time. A thread gives way only when it sleeps, waits for another to end, or ends; then the one due first goes on and
// the clock jumps to its time. So the same case gives the same flight, to the last digit.
#pragma once

#include <atomic>
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <functional>
#include <future>
#include <memory>
#include <mutex>
#include <shared_mutex>
#include <thread>
#include <opencv2/core.hpp>

namespace fast {
std::int64_t now_ns();
void sleep_until_ns(std::int64_t t);
void idle();                  // a loop that only looks whether there is work: again as soon as another thread has done something
int spawn(std::function<void()> f);
void join(int id);
} // namespace fast

namespace std {
namespace chrono {
struct fast_steady_clock {
    using duration = nanoseconds;
    using rep = duration::rep;
    using period = duration::period;
    using time_point = chrono::time_point<fast_steady_clock>;
    static constexpr bool is_steady = true;
    static time_point now() noexcept { return time_point(duration(::fast::now_ns())); }
};
} // namespace chrono
namespace this_thread {
template <class R, class P>
void fast_sleep_for(const chrono::duration<R, P>& d)
{
    const auto ns = chrono::duration_cast<chrono::nanoseconds>(d).count();
    ns <= 2000000 ? ::fast::idle() : ::fast::sleep_until_ns(::fast::now_ns() + ns);
}
template <class D>
void fast_sleep_until(const chrono::time_point<chrono::fast_steady_clock, D>& t)
{
    ::fast::sleep_until_ns(chrono::duration_cast<chrono::nanoseconds>(t.time_since_epoch()).count());
}
} // namespace this_thread
class fast_thread {
public:
    fast_thread() = default;
    template <class F>
    explicit fast_thread(F f) : id_(::fast::spawn(std::move(f))) {}
    fast_thread(const fast_thread&) = delete;
    fast_thread(fast_thread&& o) noexcept : id_(o.id_) { o.id_ = -1; }
    fast_thread& operator=(fast_thread&& o) noexcept
    {
        id_ = o.id_;
        o.id_ = -1;
        return *this;
    }
    bool joinable() const { return id_ >= 0; }
    void join()
    {
        ::fast::join(id_);
        id_ = -1;
    }
    int native_handle() const { return 0; }

private:
    int id_ = -1;
};
} // namespace std

#ifndef FAST_SIM_ITSELF
#define steady_clock fast_steady_clock
#define sleep_for fast_sleep_for
#define sleep_until fast_sleep_until
#define thread fast_thread
#endif
