#!/usr/bin/env python3
"""WINDOW-V1-READER: where today's window runs dry, by a fluid model of answer.md §2 (derived, nothing measured)."""

# Series: bytes a coded frame (MB), frames, frames held ahead A at a steady scroll (W/2), decode a frame (s) on the phone.
SERIES = {
    "dbts_b1-q8-g8 view": (0.464, 50, 8, 0.045),
    "dbts_b1 exact": (2.148, 50, 7, 0.031),
    "dbts_c1-q8-g8-cut view": (0.090, 69, 27, 0.013),
}
# Links: goodput Mbit/s, RTT s.
LINKS = {
    "CLEAN 90": (90, 0.002),
    "LTE 50": (50, 0.038),
    "LTE 22": (22, 0.038),
    "LTE 6": (6, 0.038),
    "LOSS 20": (20, 0.040),
    "LOSS 6": (6, 0.040),
}
PACES = [3.3, 6, 9.4, 14, 25]


def mu(b, d, g):
    """Frames a second the pipeline delivers: the slower of the wire and the decode."""
    return 1 / max(8 * b / g, d)


def first_pass_wait(b, n, w, d, g, v):
    """Total wait of one forward pass from frame 0, starting with the opening window (2A frames) held."""
    held = min(n, 2 * w)
    return max(0.0, (n - held) / mu(b, d, g) - n / v)


print("series | link | mu (frames/s) | runs dry above | burst before a wait at 9.4 / 25 | first-pass wait at " + " / ".join(map(str, PACES)))
for s, (b, n, a, d) in SERIES.items():
    for link, (g, rtt) in LINKS.items():
        m = mu(b, d, g)
        lead = rtt + 8 * b / g + d
        dry = min(m, a / lead)
        burst = ["inf" if v <= m else f"{a / (v - m):.1f} s" for v in (9.4, 25)]
        waits = [f"{first_pass_wait(b, n, a, d, g, v):.1f}" for v in PACES]
        print(f"{s} | {link} | {m:.1f} | {dry:.1f} | {' / '.join(burst)} | {' / '.join(waits)}")
