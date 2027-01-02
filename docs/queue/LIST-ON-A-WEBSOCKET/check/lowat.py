# Loopback behaviour check: unsent and in-flight bytes at each frame boundary, with and without TCP_NOTSENT_LOWAT.
import fcntl, random, select, socket, struct, sys, threading, time
SIOCOUTQ, SIOCOUTQNSD, TCP_NOTSENT_LOWAT = 0x5411, 0x894B, 25
FRAME, WRITE, FRAMES = 1_640_000, 64 * 1024, 6

def q(s, op):
    return struct.unpack('i', fcntl.ioctl(s.fileno(), op, b'\0' * 4))[0]

def receiver(srv, rate, stop):
    c, _ = srv.accept()
    t0, got = time.monotonic(), 0
    while not stop.is_set():
        b = c.recv(16 * 1024)
        if not b:
            break
        got += len(b)
        ahead = got * 8 / rate - (time.monotonic() - t0)
        if ahead > 0:
            time.sleep(ahead)
    c.close()

def run(lowat, rate):
    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 128 * 1024)
    srv.bind(('127.0.0.1', 0)); srv.listen(1)
    stop = threading.Event(); th = threading.Thread(target=receiver, args=(srv, rate, stop)); th.start()
    s = socket.create_connection(srv.getsockname()); s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    if lowat:
        s.setsockopt(socket.IPPROTO_TCP, TCP_NOTSENT_LOWAT, lowat)
    s.setblocking(False)
    body, rows, peak = b'\0' * WRITE, [], 0
    for _ in range(FRAMES):
        left = FRAME
        while left:
            try:
                left -= s.send(body[:min(WRITE, left)])
            except BlockingIOError:
                select.select([], [s], [])
            peak = max(peak, q(s, SIOCOUTQNSD))
        unsent = q(s, SIOCOUTQNSD)
        rows.append((unsent, q(s, SIOCOUTQ) - unsent))
    sndbuf = s.getsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF)
    stop.set(); s.close(); th.join(); srv.close()
    return rows[1:], peak, sndbuf

rate = float(sys.argv[1]) if len(sys.argv) > 1 else 20e6
arms = [0, 64 * 1024, 128 * 1024] * 3
random.Random(20270102).shuffle(arms)
print('arm_lowat rate_bps frame_boundaries(unsent,in_flight) peak_unsent sndbuf')
for lowat in arms:
    rows, peak, sndbuf = run(lowat, rate)
    print(lowat, int(rate), ' '.join(f'{u},{f}' for u, f in rows), peak, sndbuf, flush=True)
