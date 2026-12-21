"""Simulate Chromium 153's WebSocketBasicStream read-size switch (websocket_basic_stream.cc:77-89, :137-164) for
262 144-byte frames every 0.937 s, the relay writing 64 KiB (+ header) blocks at `rate` bytes/s; reads return what is
buffered up to the read size, or wait for the next block."""
from collections import deque
import sys
SMALL, LARGE, THRESH, WIN = 1000, 32 * 1024, 1.2e6, 100
def run(rate, frames=20, pace=0.937, frame=262_144, block=65_536 + 10):
    arrivals = []  # (time, bytes)
    for f in range(frames):
        t0, left, t = f * pace, frame + 4 * 10, f * pace
        while left > 0:
            b = min(block, left); t += b / rate; arrivals.append((t, b)); left -= b
    starts, sizes, total, large = deque(), deque(), 0, False
    now, buf, i, log = 0.0, 0, 0, []
    while i < len(arrivals) or buf:
        size = LARGE if large else SMALL
        starts.append(now)
        if buf == 0:
            now = max(now, arrivals[i][0]); buf += arrivals[i][1]; i += 1
        while i < len(arrivals) and arrivals[i][0] <= now:
            buf += arrivals[i][1]; i += 1
        got = min(size, buf); buf -= got
        total += got; sizes.append(got); log.append((now, got))
        if len(starts) == WIN:
            dur = now - starts[0]; thr = total / THRESH
            starts.popleft(); total -= sizes.popleft()
            large = not (thr < dur)
    return log
for rate in (4.4e6, 1e9):
    log = run(rate)
    last = [g for t, g in log if t >= 10 * 0.937]  # frames 10..19, steady state
    n = len(last) / 10; small = sum(1 for g in last if g <= SMALL) / 10
    print(f"relay at {rate/1e6:g} MB/s: {n:.0f} reads a frame, {small:.0f} of them 1000 B, "
          f"{sum(g for g in last if g > SMALL)/10/262144:.0%} of bytes in larger reads")
