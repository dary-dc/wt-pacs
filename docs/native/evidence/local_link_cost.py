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


def chunks(size, grain):
    return -(-size // grain)


def links(size, frames, end, socket_read):
    """Seconds to move `size` bytes in `frames` frames at the fast (end 0) or slow (end 1) end of every term;
    `socket_read` is the Android WebSocket's read size in bytes (§2.1: 1000 at reading pace, 32 KiB in a fill)."""
    m, call, ipc, hop, req, b64 = (t[end] for t in (MEMCPY, CALL, IPC, HOP, REQUEST, BASE64))
    copies = (4, 6)[end], (4, 5)[end], (3, 4)[end]
    return {
        "Android loopback WebSocket": size * copies[0] / m
        + chunks(size, socket_read) * ipc + chunks(size, 64 * KIB) * ipc + frames * 3 * hop,
        "Android app scheme": size * copies[1] / m + chunks(size, 4 * KIB) * call
        + chunks(size, 64 * KIB) * 2 * hop + frames * req,
        "Android message channel": size * copies[2] / m + frames * (3 * hop + ipc),
        "iOS loopback WebSocket": size * (4, 5)[end] / m + chunks(size, 64 * KIB) * 2 * ipc + frames * 4 * hop,
        "iOS app scheme": size * (3, 4)[end] / m + frames * (2 * hop + ipc + req),
        "iOS message channel": size * 2 / b64 + size * (4 / 3 + 1) / m + frames * (2 * hop + ipc),
    }


if __name__ == "__main__":
    fast_frame, slow_frame = links(FRAME, 1, 0, 32 * KIB), links(FRAME, 1, 1, 1000)
    fast_fill, slow_fill = links(FILL, FILL_FRAMES, 0, 32 * KIB), links(FILL, FILL_FRAMES, 1, 32 * KIB)
    print(f"{'link':28} {'frame ms':>14} {'fill ms':>14} {'binds above, Mbit/s':>20}")
    for name in fast_frame:
        rate = FILL * 8 / slow_fill[name] / 1e6
        print(f"{name:28} {fast_frame[name]*1e3:6.2f}-{slow_frame[name]*1e3:6.2f}"
              f" {fast_fill[name]*1e3:6.1f}-{slow_fill[name]*1e3:6.1f} {rate:20.0f}")
    for mbps in (32.5, 39.4):
        print(f"network at {mbps} Mbit/s: frame {FRAME*8/mbps/1e3:.1f} ms, fill {FILL*8/mbps/1e6:.2f} s")
