"""Does this PC compute and remember correctly? (problem S9)   python tools/pc_check.py cores|memory|both [--minutes M] [--gb G]

Nothing is changed on the PC; it only works and checks its own answers. A wrong answer is a hardware fault: the same sum, on
the same data, must always come out the same.
  cores   one processor core at a time (each runs at its highest speed then): packs and unpacks known data and multiplies
          known matrices, and compares with the reference. Wrong answers on some cores only point at the processor.
  memory  fills G GB with known random numbers, waits, reads them back, then the same inverted. Wrong numbers point at the
          memory (or the processor's path to it).
  both    the memory test while every other core is busy.
Every result goes to tools/audit/results/pc_check/<time>.json as it comes, so a stop of the PC leaves the last step on disk.
"""
import argparse
import ctypes
import hashlib
import json
import lzma
import multiprocessing as mp
import os
import time
import zlib
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "tools" / "audit" / "results" / "pc_check"


def pin(cpu):
    k = ctypes.windll.kernel32
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)              # below normal: the desktop stays usable
    if cpu is not None and not k.SetProcessAffinityMask(k.GetCurrentProcess(), 1 << cpu):
        raise OSError("affinity")


def data():
    r = np.random.Generator(np.random.PCG64(7))
    a = r.integers(0, 256, 1 << 20, dtype=np.uint8)
    b = np.repeat(r.integers(0, 20, 1 << 17, dtype=np.uint8), 16)   # easily packed, so both kinds of work are there
    return a.tobytes() + b.tobytes()


def work(D, A, B):
    z = zlib.compress(D, 6)
    x = lzma.compress(D[1 << 20:], preset=1)
    ok = zlib.decompress(z) == D and lzma.decompress(x) == D[1 << 20:]
    return ok, hashlib.sha256(z + x).hexdigest()[:16], hashlib.sha256((A @ B).tobytes()).hexdigest()[:16]


def core_worker(cpu, secs, q):
    try:
        pin(cpu)
        D, r = data(), np.random.Generator(np.random.PCG64(8))
        A, B = r.random((700, 700)), r.random((700, 700))
        n, seen, bad, t = 0, {}, [], time.time()
        while time.time() - t < secs:
            try:
                w = work(D, A, B)
            except Exception as e:  # noqa: BLE001      (a damaged stream raises)
                w = (False, type(e).__name__, "")
            seen[str(w)] = seen.get(str(w), 0) + 1
            n += 1
        q.put(dict(cpu=cpu, rounds=n, answers=seen))
    except BaseException as e:  # noqa: BLE001
        q.put(dict(cpu=cpu, rounds=0, answers={f"died: {e!r}": 1}))


def mem_worker(k, gb, until, q):
    pin(None)
    block, n = 1 << 25, int(gb * (1 << 30) // (1 << 28))            # 256 MB blocks of 64-bit words
    passes, bad = 0, []
    while time.time() < until:
        bufs = []
        for i in range(n):
            bufs.append(np.random.Generator(np.random.PCG64([k, passes, i])).integers(0, 2 ** 64, block, dtype=np.uint64))
        for flip in (False, True):
            if flip:
                for b in bufs:
                    np.bitwise_not(b, out=b)
            time.sleep(3)
            for i, b in enumerate(bufs):
                want = np.random.Generator(np.random.PCG64([k, passes, i])).integers(0, 2 ** 64, block, dtype=np.uint64)
                if flip:
                    np.bitwise_not(want, out=want)
                w = np.flatnonzero(b != want)
                if len(w):
                    x = [f"{int(b[j]) ^ int(want[j]):016x}" for j in w[:5]]
                    again = int((b != want).sum())                   # still wrong when read again: in the memory, not on the way
                    bad.append(dict(worker=k, passno=passes, block=i, words=len(w), words_second_read=again, flipped_bits=x))
        passes += 1
        q.put(dict(worker=k, passes=passes, gb=round(n / 4, 2), bad=bad))
        if len(bad) > 20:
            break


def save(f, res):
    f.write_text(json.dumps(res, indent=1), encoding="utf-8")
    with open(f, "r+b") as h:
        os.fsync(h.fileno())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("cores", "memory", "both"))
    ap.add_argument("--minutes", type=float, default=10)
    ap.add_argument("--gb", type=float, default=14)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"{time.strftime('%Y-%m-%d_%H%M%S')}_{a.what}.json"
    n = os.cpu_count()
    res = dict(what=a.what, started=time.strftime("%Y-%m-%d %H:%M:%S"), logical_processors=n, finished=None)
    q = mp.Queue()
    if a.what == "cores":
        secs, res["cores"] = a.minutes * 60 / n, []
        for c in range(n):
            res["now"] = f"processor {c}"
            save(f, res)
            p = mp.Process(target=core_worker, args=(c, secs, q))
            p.start()
            p.join(secs + 60)
            res["cores"].append(q.get(timeout=5) if not q.empty() or p.exitcode == 0 else dict(cpu=c, rounds=0, answers={f"exit {p.exitcode}": 1}))
        allk = {}
        for c in res["cores"]:
            for k, v in c["answers"].items():
                allk[k] = allk.get(k, 0) + v
        right = max(allk, key=allk.get)
        res["rounds"] = sum(allk.values())
        res["wrong"] = {c["cpu"]: {k: v for k, v in c["answers"].items() if k != right} for c in res["cores"] if set(c["answers"]) - {right}}
        print(f"{res['rounds']} rounds on {n} logical processors; wrong answers: {res['wrong'] or 'none'}")
    else:
        until, W = time.time() + a.minutes * 60, 4
        ps = [mp.Process(target=mem_worker, args=(k, a.gb / W, until, q)) for k in range(W)]
        cq = mp.Queue()
        if a.what == "both":
            ps += [mp.Process(target=core_worker, args=(c, a.minutes * 60, cq)) for c in range(0, n, 2)]
        [p.start() for p in ps]
        res["memory"], res["cores"] = {}, []
        save(f, res)
        while any(p.is_alive() for p in ps):
            time.sleep(5)
            while not q.empty():
                r = q.get()
                res["memory"][r["worker"]] = r
            while not cq.empty():
                res["cores"].append(cq.get())
            save(f, res)
        M = res["memory"].values()
        print(f"memory: {sum(r['passes'] * r['gb'] for r in M):.0f} GB written and checked twice; faults: {[b for r in M for b in r['bad']][:6] or 'none'}; "
              f"workers that ended badly: {[p.exitcode for p in ps if p.exitcode]}")
        if res["cores"]:
            allk = {}
            for c in res["cores"]:
                for k, v in c["answers"].items():
                    allk[k] = allk.get(k, 0) + v
            right = max(allk, key=allk.get)
            res["wrong"] = {c["cpu"]: {k: v for k, v in c["answers"].items() if k != right} for c in res["cores"] if set(c["answers"]) - {right}}
            print(f"cores beside it: {sum(allk.values())} rounds, wrong answers: {res['wrong'] or 'none'}")
    res["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    res.pop("now", None)
    save(f, res)


if __name__ == "__main__":
    main()
