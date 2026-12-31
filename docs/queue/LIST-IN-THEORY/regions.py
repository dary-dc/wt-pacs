#!/usr/bin/env python3
"""LIST-IN-THEORY §3: the formulas of page.md §2 over a grid of links and frames. Arithmetic only, no model, no rows.

Ahead of the list's new frame: half a frame, then L in the QUIC send buffer or, under a controller that fills the
network queue, that queue (bytes leave the buffer at once), whichever is more."""
import sys
MB = 1e6
W_TODAY = 10 * MB          # quinn-proto 0.11.19 default send_window: 8 * STREAM_RWND, STREAM_RWND = 1.25 MB
W_LIST = 2 * 1024 * 1024   # the build's UNDER_WAY
L = PIECE = 64 * 1024      # the build's SHALLOW_SEND_BUFFER and PIECE
K = 4                      # today's askDepth
A = 0.025                  # RFC 9000 max_ack_delay default, an upper bound on the acknowledgement delay
T_R = 0.001                # the server's wake and read of the next frame: the build's 1 ms poll, the read assumed ahead
RATES = [5, 10, 20, 50, 100, 200, 500, 1000]        # Mbit/s
RTTS = [0.010, 0.020, 0.050, 0.100, 0.200]          # s
FRAMES = [50e3, 200e3, 500e3, 1 * MB, 2 * MB, 5 * MB]

def rate_today(R, m):  # a fill or one frame, under today's send window
    return min(R, W_TODAY / (m + A))
def rate_list(R, m):
    return min(R, (W_LIST - PIECE - L) / (m + A), L / T_R)
def queue(R, m, W, b):  # the network queue a queue-filling controller builds: b seconds of buffer, or what W leaves
    return 0.0 if b == 0 else min(b * R, max(0.0, W - R * m))

def jump_after_move(R, m, F, b):
    """Today: four asks owed, served in ask order; the new frame asked when the first lands. The list: one frame finishing."""
    rt, rl = rate_today(R, m), rate_list(R, m)
    today = F / 2 / rt + max((K - 1) * F / rt, m + T_R) + F / rt
    lst = m + T_R + (F / 2 + max(L, queue(R, m, W_LIST, b))) / rl + F / rl
    return today, lst

def jump_during_fill(R, m, F, b):
    """Today: the ask outranks every unsent fill byte (link.rs take_ask_priority), so only the network queue is ahead."""
    rt, rl = rate_today(R, m), rate_list(R, m)
    today = m + T_R + queue(R, m, W_TODAY, b) / rt + F / rt
    lst = m + T_R + (F / 2 + max(L, queue(R, m, W_LIST, b))) / rl + F / rl
    return today, lst

def verdict(today, lst):
    d = lst - today
    if abs(d) <= max(0.020, 0.10 * today):
        return "="
    return "+" if d < 0 else "-"

def grid(case, b):
    out = []
    for F in FRAMES:
        out.append(f"F = {F / MB:g} MB" + " " * 3 + "  ".join(f"{int(m * 1000):>3}" for m in RTTS))
        for R in RATES:
            Rb = R * 1e6 / 8
            cells = []
            for m in RTTS:
                t, l = case(Rb, m, F, b)
                cells.append(f"{verdict(t, l)} {(l - t) * 1000:+.0f}".rjust(9))
            out.append(f"  {R:>5} Mbit/s " + "".join(cells))
    return "\n".join(out)

def idle():
    out = ["rate ceilings, Mbit/s: today's asks K F/(F/R + m + t_r) at F, today's fill W/(m + a), the list (W - 2 x 64 KiB)/(m + a)"]
    for m in RTTS:
        fill = W_TODAY / (m + A) * 8 / 1e6
        lst = (W_LIST - PIECE - L) / (m + A) * 8 / 1e6
        out.append(f"  m = {int(m * 1000):>3} ms: fill {fill:7.0f}, list {lst:6.0f}, L/t_r {L / T_R * 8 / 1e6:.0f}")
    return "\n".join(out)

if __name__ == "__main__":
    print("cell: sign (+ the list faster, - slower, = within 10 % or 20 ms) and list - today in ms; rows rate, columns m in ms")
    for name, case in (("jump after a move", jump_after_move), ("jump during a fill", jump_during_fill)):
        for label, b in (("a controller that keeps no queue", 0), ("Cubic, a 725 ms network buffer", 0.725)):
            print(f"\n## {name}, {label}\n" + grid(case, b))
    print("\n" + idle())
