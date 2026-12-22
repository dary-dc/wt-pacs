#!/usr/bin/env python3
"""Floors for a fill, a jump and the gap per arm, link and round trip: docs/transport/evidence/fast-link.md §2."""
import sys

MiB = 1 << 20
FRAME = 107_410_134 / 50
FILL_FRAMES = 16
WIRE = 0.94
QUINN_SEND_WINDOW = 10_000_000
CHROME_STREAM_WINDOW = 6 * MiB
CHROME_SESSION_WINDOW = 15 * MiB
LINUX_DEFAULT_SNDBUF = 4 * MiB
WT_AHEAD = {0.005: (2.0e6, 2.9e6), 0.040: (2.0e6, 2.9e6), 0.150: (4.6e6, 6.3e6)}
QUIC_RECEIVE = (478e6, 816e6)
TCP_RECEIVE = (900e6, 900e6)

# name: (in-flight windows in bytes, browser receive range in bit/s, initial window in bytes, round trips to the first byte)
ARMS = {
    "WT": ((QUINN_SEND_WINDOW, CHROME_SESSION_WINDOW), QUIC_RECEIVE, 12_000, 2),
    "H3": ((QUINN_SEND_WINDOW, CHROME_STREAM_WINDOW), QUIC_RECEIVE, 12_000, 2),
    "H2": ((CHROME_STREAM_WINDOW,), TCP_RECEIVE, 14_480, 3),
    "WS": ((), TCP_RECEIVE, 14_480, 4),
    "H2 at Linux's default buffers": ((CHROME_STREAM_WINDOW, LINUX_DEFAULT_SNDBUF), TCP_RECEIVE, 14_480, 3),
    "WS at Linux's default buffers": ((LINUX_DEFAULT_SNDBUF,), TCP_RECEIVE, 14_480, 4),
}
LINKS = (100e6, 300e6, 1000e6)
RTTS = (0.005, 0.040, 0.150)


def rate(windows, receive, link, rtt):
    """The arm's ceiling in bit/s and what sets it."""
    limits = [(link * WIRE, "link"), (receive, "receive path")]
    limits += [(w * 8 / rtt, f"window {w / 1e6:.1f} MB") for w in windows]
    return min(limits)


def arrivals(total, bps, rtt, iw, marks):
    """Seconds from the first byte sent until each byte count in `marks` has arrived, slow start doubling from `iw`."""
    per_s, sent, t, w, out = bps / 8, 0.0, 0.0, iw, []
    for mark in marks:
        while sent + w < mark and w < per_s * rtt:
            sent, t, w = sent + w, t + rtt, w * 2
        out.append(t + max(0.0, mark - sent) / per_s)
    return out


def floors(arm, link, rtt, receive):
    windows, _, iw, setup = ARMS[arm]
    bps, why = rate(windows, receive, link, rtt)
    marks = [FRAME * (k + 1) for k in range(FILL_FRAMES)]
    done = arrivals(marks[-1], bps, rtt, iw, marks)
    fill = setup * rtt + done[-1]
    gap = max(b - a for a, b in zip(done, done[1:]))
    ahead = WT_AHEAD[rtt] if arm == "WT" else (0.0, 0.0)
    jump = tuple(rtt + (q + FRAME) / (bps / 8) for q in ahead)
    return bps, why, fill, jump, gap


def table():
    rows = ["| link, Mbit/s | RTT, ms | arm | ceiling, Mbit/s | set by | F, s | J, s | G, s |",
            "| ---: | ---: | --- | ---: | --- | ---: | ---: | ---: |"]
    for link in LINKS:
        for rtt in RTTS:
            for arm, (_, receive, _, _) in ARMS.items():
                lo, hi = (floors(arm, link, rtt, r) for r in receive)
                rows.append(f"| {link / 1e6:.0f} | {rtt * 1e3:.0f} | {arm} | {span(lo[0] / 1e6, hi[0] / 1e6, 0)} "
                            f"| {lo[1] if lo[1] == hi[1] else lo[1] + ' / ' + hi[1]} | {span(hi[2], lo[2])} "
                            f"| {span(min(hi[3]), max(lo[3]))} | {span(hi[4], lo[4])} |")
    return "\n".join(rows)


def span(a, b, digits=2):
    return f"{a:.{digits}f}" if round(a, digits) == round(b, digits) else f"{a:.{digits}f}–{b:.{digits}f}"


if __name__ == "__main__":
    sys.stdout.write(table() + "\n")
