"""The bands of local-link-cost.md §3: each link's time for one frame and one fill, from its terms (theory)."""

FRAME = 262_144
FILL = 34_000_000
FILL_FRAMES = 16
KIB = 1024

MEMCPY = (20e9, 2e9)
CALL = (1e-6, 5e-6)
IPC = (10e-6, 50e-6)
HOP = (10e-6, 100e-6)
REQUEST = (0.1e-3, 1e-3)
BASE64 = (1e9, 0.1e9)


SMALL_READS = 100  # websocket_basic_stream.h:89, the window; :156-162 switches to 32 KiB once it ran above 1.2 MB/s


def chunks(size, grain):
    return -(-size // grain)


def socket_reads(size):
    """Android WebSocket reads after a gap: about the window's 100 reads of 1000 B, then 32 KiB (local-link-cost.md §2.1)."""
    small = min(size, SMALL_READS * 1000)
    return chunks(small, 1000) + chunks(size - small, 32 * KIB)


def links(size, frames, end):
    """Seconds to move `size` bytes in `frames` frames at the fast (end 0) or slow (end 1) end of every term."""
    m, call, ipc, hop, req, b64 = (t[end] for t in (MEMCPY, CALL, IPC, HOP, REQUEST, BASE64))
    copies = (4, 6)[end], (4, 5)[end], (3, 4)[end]
    return {
        "Android loopback WebSocket": size * copies[0] / m
        + socket_reads(size) * ipc + chunks(size, 64 * KIB) * ipc + frames * 3 * hop,
        "Android app scheme": size * copies[1] / m + chunks(size, 4 * KIB) * call
        + chunks(size, 64 * KIB) * 2 * hop + frames * req,
        "Android message channel": size * copies[2] / m + frames * (3 * hop + ipc),
        "iOS loopback WebSocket": size * (4, 5)[end] / m + chunks(size, 64 * KIB) * 2 * ipc + frames * 4 * hop,
        "iOS app scheme": size * (3, 4)[end] / m + frames * (2 * hop + ipc + req),
        "iOS message channel": size * 2 / b64 + size * (4 / 3 + 1) / m + frames * (2 * hop + ipc),
    }


if __name__ == "__main__":
    fast_frame, slow_frame = links(FRAME, 1, 0), links(FRAME, 1, 1)
    fast_fill, slow_fill = links(FILL, FILL_FRAMES, 0), links(FILL, FILL_FRAMES, 1)
    print(f"{'link':28} {'frame ms':>14} {'fill ms':>14} {'binds above, Mbit/s':>20}")
    for name in fast_frame:
        rate = FILL * 8 / slow_fill[name] / 1e6
        print(f"{name:28} {fast_frame[name]*1e3:6.2f}-{slow_frame[name]*1e3:6.2f}"
              f" {fast_fill[name]*1e3:6.1f}-{slow_fill[name]*1e3:6.1f} {rate:20.0f}")
    print(f"Android WebSocket reads: {socket_reads(FRAME)} a frame after a gap, {socket_reads(FILL)} a fill")
    for mbps in (32.5, 39.4):
        print(f"network at {mbps} Mbit/s: frame {FRAME*8/mbps/1e3:.1f} ms, fill {FILL*8/mbps/1e6:.2f} s")
