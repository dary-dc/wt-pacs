#!/usr/bin/env python3
"""WINDOW-ONE-PAGE: the page's derived numbers for dbts_b1 at 20, 100 and 300 Mbit/s (arithmetic only, nothing run).

Extended by WINDOW-ONE-PAGE-FIX: the first pass from the first picture, the start that leaves no wait, today's jump at G 8."""

VIEW_MB, EXACT_MB, N = 0.464, 2.148, 50  # coded MB a frame (measured, FIXTURES.md), frames
W = 15                                   # view frames decoded at G 1 (memoryWindow, ask-model.md §13.3)
DECODE_ONE, DECODE_RATE = 0.134, 22.0     # one view decode s, frames/s over three decoders (one phone, measured)
RTT, T = 0.040, 30.0                      # s, assumed; the keep part's horizon (READER §5)
PACE = 9.4                                # DBT reading pace, slices/s (READER, derived)
G8 = 8                                    # today's view group length (dbts_b1-q8-g8)


def wire(mb, mbit):
    return 8 * mb / mbit


for g in (20, 100, 300):
    mu = min(g / (8 * VIEW_MB), DECODE_RATE)
    first = RTT + wire(VIEW_MB, g) + DECODE_ONE
    opening = RTT + max(wire(W * VIEW_MB, g), W / DECODE_RATE)
    read_wait = max(0.0, (N - W) / mu - N / PACE)
    beyond = (N - W) * VIEW_MB
    held_by = opening + wire(beyond, g)
    exact_beyond = (N - W) * EXACT_MB
    print(f"{g} Mbit/s: first picture {first:.2f} s; opening window {opening:.2f} s; mu {mu:.1f} frames/s; "
          f"first-pass wait at {PACE} {read_wait:.1f} s; burst-free from cache after the view is held; "
          f"jump from the wire {first:.2f} s, from the cache ~{0.009 + DECODE_ONE:.2f} s; "
          f"view beyond memory {beyond:.1f} MB, held by {held_by:.1f} s; keep cap G*T {g * T / 8:.0f} MB; "
          f"exact beyond memory {exact_beyond:.0f} MB in {wire(exact_beyond, g):.1f} s after its window; "
          f"exact frame on request {RTT + wire(EXACT_MB, g):.2f} s on the wire")
    step = max(wire(VIEW_MB, g), DECODE_ONE)
    from_first = max(0.0, (N - 1) * (1 / mu - 1 / PACE))
    no_wait_start = first + from_first
    today_jump = {j: RTT + wire(VIEW_MB, g) + j * step + DECODE_ONE for j in (0, 3.5, G8 - 1)}
    print(f"  FIX: first-pass wait from the first picture {from_first:.1f} s; no wait from a start "
          f"{no_wait_start:.1f} s after the open; today's jump at G {G8}, the frame at place 0 / mean / last "
          f"of its group: {today_jump[0]:.2f} / {today_jump[3.5]:.2f} / {today_jump[G8 - 1]:.2f} s")
