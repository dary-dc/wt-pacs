#!/usr/bin/env python3
"""LIST-IN-THEORY §3: the formulas of page.md §2 over a grid of links and frames. Arithmetic only, no model, no rows.

Ahead of the list's new frame: half a frame, then L in the QUIC send buffer or, under a controller that fills the
network queue, that queue (bytes leave the buffer at once), whichever is more. Fixed 2026-12-31 (LIST-IN-THEORY-FIX):
today's ceiling counts its whole-frame chunks (W_t - F, m1); a fill at rest writes at most the window, D frames (m2);
the W table of page.md section 4 (B2)."""
import sys
MB = 1e6
W_TODAY = 10 * MB          # quinn-proto 0.11.19 default send_window: 8 * STREAM_RWND, STREAM_RWND = 1.25 MB
W_LIST = 2 * 1024 * 1024   # the build's UNDER_WAY
L = PIECE = 64 * 1024      # the build's SHALLOW_SEND_BUFFER and PIECE
K = 4                      # today's askDepth
D = 15                     # the window the page keeps decoded, frames: an input (spec section 6, dbts_b1)
A = 0.025                  # RFC 9000 max_ack_delay default, an upper bound on the acknowledgement delay
T_R = 0.001                # the server's wake and read of the next frame: the build's 1 ms poll, the read assumed ahead
RATES = [5, 10, 20, 50, 100, 200, 500, 1000]        # Mbit/s
RTTS = [0.010, 0.020, 0.050, 0.100, 0.200]          # s
FRAMES = [50e3, 200e3, 500e3, 1 * MB, 2 * MB, 5 * MB]

def rate_today(R, m, F):  # each body is one chunk, freed only when acknowledged whole: as little as W_t - F in flight
    return min(R, (W_TODAY - F) / (m + A))
def rate_list(R, m, W=W_LIST):
    return min(R, (W - PIECE - L) / (m + A), L / T_R)
def queue(R, m, W, b):  # the network queue a queue-filling controller builds: b seconds of buffer, or what W leaves
    return 0.0 if b == 0 else min(b * R, max(0.0, W - R * m))

def jump_after_move(R, m, F, b):
    """Today: four asks owed, served in ask order; the new frame asked when the first lands. The list: one frame finishing."""
    rt, rl = rate_today(R, m, F), rate_list(R, m)
    today = F / 2 / rt + max((K - 1) * F / rt, m + T_R) + F / rt
    lst = m + T_R + (F / 2 + max(L, queue(R, m, W_LIST, b))) / rl + F / rl
    return today, lst

def jump_during_fill(R, m, F, b):
    """Today: the ask outranks every unsent fill byte (link.rs take_ask_priority), so only the network queue is ahead.
    At rest both have written at most the window's D frames (serveWant fills unsent.slice(0, inRun))."""
    rt, rl = rate_today(R, m, F), rate_list(R, m)
    today = m + T_R + queue(R, m, min(W_TODAY, D * F), b) / rt + F / rt
    lst = m + T_R + (F / 2 + max(L, queue(R, m, min(W_LIST, D * F), b))) / rl + F / rl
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
    out = ["rate ceilings, Mbit/s: today's fill (W_t - F)/(m + a) to W_t/(m + a), F = 2 MB; the list (W - 2 x 64 KiB)/(m + a)"]
    for m in RTTS:
        lo, hi = (W_TODAY - 2 * MB) / (m + A) * 8 / 1e6, W_TODAY / (m + A) * 8 / 1e6
        lst = (W_LIST - PIECE - L) / (m + A) * 8 / 1e6
        out.append(f"  m = {int(m * 1000):>3} ms: fill {lo:5.0f} to {hi:4.0f}, list {lst:6.0f}, L/t_r {L / T_R * 8 / 1e6:.0f}")
    return "\n".join(out)

W_CANDIDATES = (("2 MiB (the build)", W_LIST), ("4 MiB", 4 * 1024 * 1024), ("10 MB (today's)", W_TODAY))

def w_table():
    """Page section 4: each W's ceiling, its memory at a thousand full sessions, the opening fill of D frames of 2 MB."""
    F, sessions = 2 * MB, 1000
    out = ["W: ceiling (W - 2 x 64 KiB)/(m + a) in Mbit/s at m = " + ", ".join(f"{int(m * 1000)}" for m in RTTS) + " ms;"
           " a thousand full sessions, GB (W + two frames of 2 MB); opening fill of 15 x 2 MB at 1 000 Mbit/s, 200 ms, s"]
    Rb, m = 1000e6 / 8, 0.200
    for name, W in W_CANDIDATES:
        ceil = ", ".join(f"{(W - PIECE - L) / (mm + A) * 8 / 1e6:.0f}" for mm in RTTS)
        mem = sessions * (W + 2 * F) / 1e9
        fill = m + D * F / rate_list(Rb, m, W)
        out.append(f"  {name:<18} ceiling {ceil}; memory {mem:.1f}; fill {fill:.2f}")
    lo, hi = m + D * F / rate_today(Rb, m, F), m + D * F / min(Rb, W_TODAY / (m + A))
    out.append(f"  today, W_t = 10 MB  memory {sessions * (W_TODAY + 4 * F) / 1e9:.1f} (W_t + TILE_SLOTS 4 reads); fill {hi:.2f} to {lo:.2f}")
    return "\n".join(out)

if __name__ == "__main__":
    print("cell: sign (+ the list faster, - slower, = within 10 % or 20 ms) and list - today in ms; rows rate, columns m in ms")
    for name, case in (("jump after a move", jump_after_move), ("jump during a fill", jump_during_fill)):
        for label, b in (("a controller that keeps no queue", 0), ("Cubic, a 725 ms network buffer", 0.725)):
            print(f"\n## {name}, {label}\n" + grid(case, b))
    print("\n" + idle())
    print("\n" + w_table())
