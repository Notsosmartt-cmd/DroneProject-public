"""Small web proxy so the Pi on the direct Ethernet cable can reach the internet through this PC.

Listens only on this PC's address on the Pi's cable (default 192.168.50.1:3128) and serves only that subnet.
Handles HTTPS (CONNECT tunnels: pip, git, curl https) and plain HTTP (absolute-URI requests: apt).
No admin rights and no Windows network settings are changed; stop it with Ctrl-C.

    python -I tools/pi_proxy.py [--listen 192.168.50.1] [--port 3128] [--allow 192.168.50.0/24]

On the Pi (set up once): /etc/apt/apt.conf.d/80pc-proxy and /etc/environment point at http://192.168.50.1:3128.
"""
import argparse
import asyncio
import ipaddress
import time

READ_LIMIT = 64 * 1024


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


async def pipe(reader, writer):
    try:
        while True:
            data = await reader.read(READ_LIMIT)
            if not data:
                break
            writer.write(data)
            await writer.drain()
    except (ConnectionError, asyncio.CancelledError, OSError):
        pass
    finally:
        try:
            writer.close()
        except OSError:
            pass


async def tunnel(cr, cw, sr, sw, head_to_server=b""):
    if head_to_server:
        sw.write(head_to_server)
        await sw.drain()
    await asyncio.gather(pipe(cr, sw), pipe(sr, cw))


async def handle(cr, cw, allow):
    peer = cw.get_extra_info("peername")[0]
    if ipaddress.ip_address(peer) not in allow:
        cw.close()
        return
    try:
        head = await asyncio.wait_for(cr.readuntil(b"\r\n\r\n"), 30)
    except (asyncio.IncompleteReadError, asyncio.LimitOverrunError, asyncio.TimeoutError, ConnectionError):
        cw.close()
        return
    lines = head.decode("latin-1").split("\r\n")
    try:
        method, target, version = lines[0].split(" ", 2)
    except ValueError:
        cw.close()
        return

    if method == "CONNECT":
        host, _, port = target.rpartition(":")
        try:
            sr, sw = await asyncio.wait_for(asyncio.open_connection(host.strip("[]"), int(port)), 20)
        except (OSError, ValueError, asyncio.TimeoutError) as e:
            log(f"{peer} CONNECT {target} failed: {e}")
            cw.write(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
            await cw.drain()
            cw.close()
            return
        log(f"{peer} CONNECT {target}")
        cw.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
        await cw.drain()
        await tunnel(cr, cw, sr, sw)
        return

    # Plain HTTP: "GET http://host[:port]/path HTTP/1.1". One request per connection (Connection: close).
    if not target.startswith("http://"):
        cw.write(b"HTTP/1.1 400 Bad Request\r\n\r\n")
        await cw.drain()
        cw.close()
        return
    rest = target[len("http://"):]
    hostport, _, path = rest.partition("/")
    host, _, port = hostport.partition(":")
    port = int(port or 80)
    headers = [h for h in lines[1:] if h and not h.lower().startswith(("proxy-connection:", "connection:", "keep-alive:"))]
    new_head = f"{method} /{path} {version}\r\n" + "\r\n".join(headers) + "\r\nConnection: close\r\n\r\n"
    try:
        sr, sw = await asyncio.wait_for(asyncio.open_connection(host, port), 20)
    except (OSError, asyncio.TimeoutError) as e:
        log(f"{peer} {method} {target} failed: {e}")
        cw.write(b"HTTP/1.1 502 Bad Gateway\r\nConnection: close\r\n\r\n")
        await cw.drain()
        cw.close()
        return
    log(f"{peer} {method} {target}")
    await tunnel(cr, cw, sr, sw, new_head.encode("latin-1"))


async def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--listen", default="192.168.50.1")
    ap.add_argument("--port", type=int, default=3128)
    ap.add_argument("--allow", default="192.168.50.0/24")
    a = ap.parse_args()
    allow = ipaddress.ip_network(a.allow)
    server = await asyncio.start_server(lambda r, w: handle(r, w, allow), a.listen, a.port)
    log(f"proxy for the Pi listening on {a.listen}:{a.port}, serving {allow}; Ctrl-C to stop")
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
