"""Inside Ubuntu: joins each flight's program to the detector server on Windows (server.py, which says how it is started).
The flights, in slots without a network, reach the Unix socket SOCKET; the server calls in from Windows on 127.0.0.1:PORT (Ubuntu can be
called from Windows, the other way would need a hole in the firewall) and keeps some calls open; each flight gets one of them."""
import os
import queue
import socket
import sys
import threading

SOCKET, PORT = sys.argv[1], int(sys.argv[2])
free = queue.Queue()


def carry(a, b):
    buf = bytearray(1 << 20)
    try:
        while n := a.recv_into(buf):
            b.sendall(memoryview(buf)[:n])
    except OSError:
        pass
    for s in (a, b):
        try:
            s.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass


def calls():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", PORT))
    s.listen(64)
    while True:
        c, _ = s.accept()
        c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        free.put(c)


def alive(c):
    """False when the server has hung up on a call that was waiting."""
    try:
        return c.recv(1, socket.MSG_PEEK | socket.MSG_DONTWAIT) != b""
    except BlockingIOError:
        return True
    except OSError:
        return False


def join(u):
    try:
        while not alive(c := free.get(timeout=5)):
            c.close()
    except queue.Empty:
        u.close()
        return
    threading.Thread(target=carry, args=(u, c), daemon=True).start()
    carry(c, u)


def ends_with_the_server():
    sys.stdin.read()
    os.unlink(SOCKET)
    os._exit(0)


threading.Thread(target=calls, daemon=True).start()
if os.path.exists(SOCKET):
    os.unlink(SOCKET)
u = socket.socket(socket.AF_UNIX)
u.bind(SOCKET)
u.listen(64)
print("relay ready", flush=True)
threading.Thread(target=ends_with_the_server, daemon=True).start()
while True:
    threading.Thread(target=join, args=(u.accept()[0],), daemon=True).start()
