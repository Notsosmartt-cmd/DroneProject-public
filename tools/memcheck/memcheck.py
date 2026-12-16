"""A memory check that runs inside Windows: writes known numbers into free memory, reads them back, again and again.

    python -I tools/memcheck/memcheck.py [--gb 16] [--minutes 5] [--threads 8]

Any mismatch is a fault of the memory, the processor or the board: no program may change another's memory. No mismatch proves
little, since Windows holds the rest of the memory and a short run misses rare faults: the real test is the BIOS setting back to
standard and MemTest86 or Windows Memory Diagnostic overnight (wiki problem S9).
"""
import argparse
import threading
import time

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--gb", type=float, default=16)
ap.add_argument("--minutes", type=float, default=5)
ap.add_argument("--threads", type=int, default=8)
a = ap.parse_args()
WORDS = int(a.gb * 2 ** 30 / a.threads / 8)
end, faults, passes, lock = time.time() + a.minutes * 60, [], [0] * a.threads, threading.Lock()


def work(k):
    rng = np.random.default_rng(k)
    block = rng.integers(0, 2 ** 63, 2 ** 20, dtype=np.uint64)               # 8 MB of random words, laid down over and over
    n = WORDS // len(block)
    mem = np.empty((n, len(block)), np.uint64)
    while time.time() < end:
        for mask in (np.uint64(0), np.uint64(0xFFFFFFFFFFFFFFFF)):           # the words, then every bit turned over
            for i in range(n):
                np.bitwise_xor(block, mask ^ np.uint64(i), out=mem[i])
            for i in range(n):
                want = block ^ (mask ^ np.uint64(i))
                if not np.array_equal(mem[i], want):
                    for w in np.where(mem[i] != want)[0]:
                        again = int(mem[i][w])
                        with lock:
                            faults.append((k, i, int(w), hex(int(want[w])), hex(again), bin(int(want[w]) ^ again).count("1")))
            passes[k] += 1


T = [threading.Thread(target=work, args=(k,)) for k in range(a.threads)]
t0 = time.time()
[t.start() for t in T]
[t.join() for t in T]
print(f"{a.gb:g} GB, {a.threads} threads, {(time.time() - t0) / 60:.1f} min, {min(passes)} to {max(passes)} passes: {len(faults)} wrong words")
for f in faults[:20]:
    print("  thread %d block %d word %d: wrote %s, read %s, %d bits differ" % f)
