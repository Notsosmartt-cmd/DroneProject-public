// The fast simulator's clock and threads (prelude.hpp).
#define FAST_SIM_ITSELF
#include "prelude.hpp"

#include <cstdio>
#include <cstdlib>
#include <vector>

namespace fast {
namespace {
struct Thread {
    std::int64_t due = 0;
    int waits_for = -1;      // joins this one
    bool idle = false;       // only looks for work; woken 1 ms after another thread did something
    bool worked = true;      // did something itself since it last looked
    bool ended = false;
    std::condition_variable go;
};
std::mutex m;
std::vector<std::unique_ptr<Thread>> all;
std::int64_t clock_ns = 0;
int running = 0;
thread_local int me = 0;

struct First {
    First()
    {
        all.reserve(64);
        all.push_back(std::make_unique<Thread>());   // the main thread
    }
} first;

void wake_idle()
{
    for (auto& t : all) {
        if (t->idle) {
            t->idle = false;
            t->due = clock_ns + 1000000;
        }
    }
}

// the one due first goes on; of two due together the one that has waited longer, by its number
void next()
{
    int best = -1;
    for (int i = 0; i < int(all.size()); ++i) {
        const Thread& t = *all[i];
        if (!t.ended && !t.idle && t.waits_for < 0 && (best < 0 || t.due < all[best]->due)) {
            best = i;
        }
    }
    if (best < 0) {
        std::fprintf(stderr, "fast simulator: every thread waits for another\n");
        std::abort();
    }
    clock_ns = std::max(clock_ns, all[best]->due);
    running = best;
    all[best]->go.notify_one();
}

void wait_for_turn(std::unique_lock<std::mutex>& lk)
{
    all[me]->go.wait(lk, [] { return running == me; });
}
} // namespace

std::int64_t now_ns() { return clock_ns; }        // only the running thread asks

void sleep_until_ns(std::int64_t t)
{
    std::unique_lock<std::mutex> lk(m);
    all[me]->due = std::max(t, clock_ns);
    wake_idle();
    all[me]->worked = true;
    next();
    wait_for_turn(lk);
}

void idle()
{
    std::unique_lock<std::mutex> lk(m);
    if (all[me]->worked) {
        wake_idle();
        all[me]->worked = false;
    }
    all[me]->idle = true;
    next();
    wait_for_turn(lk);
}

int spawn(std::function<void()> f)
{
    std::unique_lock<std::mutex> lk(m);
    const int id = int(all.size());
    all.push_back(std::make_unique<Thread>());
    all[id]->due = clock_ns;
    std::thread([id, f = std::move(f)] {
        me = id;
        {
            std::unique_lock<std::mutex> l(m);
            wait_for_turn(l);
        }
        f();
        std::unique_lock<std::mutex> l(m);
        all[id]->ended = true;
        wake_idle();
        for (auto& t : all) {
            if (t->waits_for == id) {
                t->waits_for = -1;
                t->due = clock_ns;
            }
        }
        next();
    }).detach();
    return id;
}

void join(int id)
{
    std::unique_lock<std::mutex> lk(m);
    if (id < 0 || all[id]->ended) {
        return;
    }
    all[me]->waits_for = id;
    next();
    wait_for_turn(lk);
}
} // namespace fast
