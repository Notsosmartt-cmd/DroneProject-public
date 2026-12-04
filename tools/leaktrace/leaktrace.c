// leaktrace: attribute a process's live heap memory to the library that asked for it.
//
// Preloaded into a program (LD_PRELOAD), it wraps malloc, calloc, realloc, free, the aligned allocators and
// anonymous mmap/munmap. For every allocation it walks a few stack frames and charges the bytes to the first
// library that is not libc, libstdc++, libgcc or this tracer (so C++ "new" is charged to its caller). Every
// LEAKTRACE_PERIOD seconds (default 10) it appends one line per library to LEAKTRACE_OUT
// (default /tmp/leaktrace.txt): live bytes, live allocations, bytes allocated since start.
// A library whose live bytes keep rising while the program is in a steady state is where the leak is.
//
// Build (WSL):  gcc -O2 -shared -fPIC -o /tmp/leaktrace.so tools/leaktrace/leaktrace.c -ldl -lpthread
// Use:          LD_PRELOAD=/tmp/leaktrace.so <program>
// It slows the program (a stack walk per allocation) and holds a table of live allocations; for tests only.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <execinfo.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

#define MAX_LIBS 256
#define PTR_SLOTS (1u << 23) /* live-allocation table: 8M slots */
#define ADDR_SLOTS (1u << 16) /* return-address -> library cache */

typedef struct { uintptr_t ptr; size_t size; int lib; } slot_t;  /* ptr 0 = empty, 1 = deleted */
typedef struct { uintptr_t addr; int lib; } aslot_t;

static void *(*real_malloc)(size_t);
static void *(*real_calloc)(size_t, size_t);
static void *(*real_realloc)(void *, size_t);
static void (*real_free)(void *);
static int (*real_posix_memalign)(void **, size_t, size_t);
static void *(*real_aligned_alloc)(size_t, size_t);
static void *(*real_memalign)(size_t, size_t);
static void *(*real_mmap)(void *, size_t, int, int, int, off_t);
static int (*real_munmap)(void *, size_t);

static slot_t *table;
static aslot_t *acache;
static char lib_names[MAX_LIBS][96];
static int n_libs;
static long long live_bytes[MAX_LIBS], live_count[MAX_LIBS], total_bytes[MAX_LIBS];
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
/* initial-exec: reading it never calls __tls_get_addr, which can itself call malloc (infinite recursion) */
static __thread int in_hook __attribute__((tls_model("initial-exec")));
static int ready;
static char boot_buf[1 << 16];
static size_t boot_used;

static int lib_index(const char *path) {
    const char *base = strrchr(path, '/');
    base = base ? base + 1 : path;
    for (int i = 0; i < n_libs; i++)
        if (strcmp(lib_names[i], base) == 0) return i;
    if (n_libs >= MAX_LIBS) return MAX_LIBS - 1;
    snprintf(lib_names[n_libs], sizeof lib_names[0], "%s", base);
    return n_libs++;
}

static int skip_lib(const char *base) {
    return strstr(base, "libc.so") || strstr(base, "libstdc++") || strstr(base, "libgcc") ||
           strstr(base, "leaktrace") || strstr(base, "ld-linux");
}

/* Never call backtrace() or dladdr() while holding `lock`: both take the dynamic loader's lock, and a thread
   inside dlopen holds that lock while it allocates, which would deadlock. */
static int addr_lib(uintptr_t addr) {
    unsigned h = (unsigned)((addr >> 4) * 2654435761u) & (ADDR_SLOTS - 1);
    pthread_mutex_lock(&lock);
    for (unsigned i = 0; i < 16; i++) {
        aslot_t *s = &acache[(h + i) & (ADDR_SLOTS - 1)];
        if (s->addr == addr) { int lib = s->lib; pthread_mutex_unlock(&lock); return lib; }
        if (s->addr == 0) break;
    }
    pthread_mutex_unlock(&lock);
    Dl_info info;
    char name[96];
    int skip = 0;
    if (dladdr((void *)addr, &info) && info.dli_fname) {
        const char *base = strrchr(info.dli_fname, '/');
        base = base ? base + 1 : info.dli_fname;
        skip = skip_lib(base);
        snprintf(name, sizeof name, "%s", info.dli_fname[0] ? base : "(main program)");
    } else {
        snprintf(name, sizeof name, "(unknown)");
    }
    pthread_mutex_lock(&lock);
    int lib = skip ? -2 : lib_index(name);
    for (unsigned i = 0; i < 16; i++) {
        aslot_t *s = &acache[(h + i) & (ADDR_SLOTS - 1)];
        if (s->addr == 0 || s->addr == addr) { s->addr = addr; s->lib = lib; break; }
    }
    pthread_mutex_unlock(&lock);
    return lib;
}

static int caller_lib(void) {
    void *frames[10];
    int n = backtrace(frames, 10);
    for (int i = 1; i < n; i++) {
        int lib = addr_lib((uintptr_t)frames[i]);
        if (lib != -2) return lib;
    }
    pthread_mutex_lock(&lock);
    int lib = lib_index("(libc or libstdc++ only)");
    pthread_mutex_unlock(&lock);
    return lib;
}

static void record(void *p, size_t size) {
    if (!p || !ready || in_hook) return;
    in_hook = 1;
    int lib = caller_lib();
    pthread_mutex_lock(&lock);
    unsigned h = (unsigned)(((uintptr_t)p >> 4) * 2654435761u) & (PTR_SLOTS - 1);
    for (unsigned i = 0; i < 64; i++) {
        slot_t *s = &table[(h + i) & (PTR_SLOTS - 1)];
        if (s->ptr <= 1) {
            s->ptr = (uintptr_t)p; s->size = size; s->lib = lib;
            live_bytes[lib] += size; live_count[lib]++;
            break;
        }
    }
    total_bytes[lib] += size;
    pthread_mutex_unlock(&lock);
    in_hook = 0;
}

static void forget(void *p) {
    if (!p || !ready) return;
    pthread_mutex_lock(&lock);
    unsigned h = (unsigned)(((uintptr_t)p >> 4) * 2654435761u) & (PTR_SLOTS - 1);
    for (unsigned i = 0; i < 64; i++) {
        slot_t *s = &table[(h + i) & (PTR_SLOTS - 1)];
        if (s->ptr == (uintptr_t)p) {
            live_bytes[s->lib] -= s->size; live_count[s->lib]--;
            s->ptr = 1;
            break;
        }
        if (s->ptr == 0) break;
    }
    pthread_mutex_unlock(&lock);
}

static void *reporter(void *arg) {
    (void)arg;
    in_hook = 1; /* this thread's own allocations are not counted */
    const char *out = getenv("LEAKTRACE_OUT");
    const char *per = getenv("LEAKTRACE_PERIOD");
    int period = per ? atoi(per) : 10;
    if (period < 1) period = 10;
    for (;;) {
        sleep(period);
        FILE *f = fopen(out ? out : "/tmp/leaktrace.txt", "a");
        if (!f) continue;
        time_t t = time(NULL);
        pthread_mutex_lock(&lock);
        for (int i = 0; i < n_libs; i++)
            if (live_bytes[i] > (1 << 20) || total_bytes[i] > (64 << 20))
                fprintf(f, "%ld pid %d live_MB %.1f live_n %lld alloc_MB %.1f %s\n", (long)t, getpid(),
                        live_bytes[i] / 1048576.0, live_count[i], total_bytes[i] / 1048576.0, lib_names[i]);
        pthread_mutex_unlock(&lock);
        fclose(f);
    }
    return NULL;
}

static int resolving;
/* Find the real allocator. Other libraries' constructors can allocate before ours runs, so every wrapper calls
   this; while dlsym itself allocates, a small static buffer answers. */
static void resolve(void) {
    if (real_malloc || resolving) return;
    resolving = 1;
    real_calloc = dlsym(RTLD_NEXT, "calloc");
    real_realloc = dlsym(RTLD_NEXT, "realloc");
    real_free = dlsym(RTLD_NEXT, "free");
    real_posix_memalign = dlsym(RTLD_NEXT, "posix_memalign");
    real_aligned_alloc = dlsym(RTLD_NEXT, "aligned_alloc");
    real_memalign = dlsym(RTLD_NEXT, "memalign");
    real_mmap = dlsym(RTLD_NEXT, "mmap");
    real_munmap = dlsym(RTLD_NEXT, "munmap");
    real_malloc = dlsym(RTLD_NEXT, "malloc");
    resolving = 0;
}

static void *boot_alloc(size_t n) {
    size_t need = (n + 15) & ~15UL;
    if (boot_used + need > sizeof boot_buf) return NULL;
    void *p = boot_buf + boot_used;
    boot_used += need;
    return p;
}

__attribute__((constructor)) static void init(void) {
    in_hook = 1;
    resolve();
    table = real_mmap(NULL, sizeof(slot_t) * PTR_SLOTS, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    acache = real_mmap(NULL, sizeof(aslot_t) * ADDR_SLOTS, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    void *warm[2];
    backtrace(warm, 2); /* loads libgcc's unwinder now, not inside a hook */
    pthread_t th;
    pthread_create(&th, NULL, reporter, NULL);
    pthread_detach(th);
    ready = 1;
    in_hook = 0;
}

static int in_boot(void *p) { return (char *)p >= boot_buf && (char *)p < boot_buf + sizeof boot_buf; }

void *malloc(size_t n) {
    if (!real_malloc) { resolve(); if (!real_malloc) return boot_alloc(n); }
    void *p = real_malloc(n);
    record(p, n);
    return p;
}
void *calloc(size_t a, size_t b) {
    if (!real_malloc) { resolve(); if (!real_malloc) { void *p = boot_alloc(a * b); if (p) memset(p, 0, a * b); return p; } }
    void *p = real_calloc(a, b);
    record(p, a * b);
    return p;
}
void *realloc(void *old, size_t n) {
    if (!real_malloc) resolve();
    if (in_boot(old)) {
        void *p = malloc(n);
        size_t avail = (size_t)(boot_buf + sizeof boot_buf - (char *)old);
        if (p && old) memcpy(p, old, n < avail ? n : avail);
        return p;
    }
    if (!real_realloc) return boot_alloc(n);
    forget(old);
    void *p = real_realloc(old, n);
    record(p, n);
    return p;
}
void free(void *p) {
    if (!p || in_boot(p)) return;
    if (!real_free) resolve();
    forget(p);
    real_free(p);
}
int posix_memalign(void **out, size_t al, size_t n) {
    if (!real_malloc) resolve();
    int r = real_posix_memalign(out, al, n);
    if (r == 0) record(*out, n);
    return r;
}
void *aligned_alloc(size_t al, size_t n) { if (!real_malloc) resolve(); void *p = real_aligned_alloc(al, n); record(p, n); return p; }
void *memalign(size_t al, size_t n) { if (!real_malloc) resolve(); void *p = real_memalign(al, n); record(p, n); return p; }
void *mmap(void *addr, size_t len, int prot, int flags, int fd, off_t off) {
    if (!real_mmap) resolve();
    void *p = real_mmap(addr, len, prot, flags, fd, off);
    /* only anonymous private maps made directly by a library; malloc's own arenas come from libc and are skipped */
    if (p != MAP_FAILED && (flags & MAP_ANONYMOUS) && fd == -1) record(p, len);
    return p;
}
int munmap(void *addr, size_t len) {
    if (!real_munmap) resolve();
    forget(addr);
    return real_munmap(addr, len);
}