#!/usr/bin/env python3
"""Floors for a fill, a jump and the gap per arm, link and round trip: docs/transport/evidence/fast-link.md §2."""
import itertools
import sys

MiB = 1 << 20
FRAME = 107_410_134 / 50
FILL_FRAMES = 16
PAYLOAD = {"QUIC": 1_420, "TCP": 1_448}
ETHERNET_PACKET = 1_538
IP_PACKET = 1_500
QUINN_SEND_WINDOW = 10_000_000
CHROME_STREAM_WINDOW = 6 * MiB
CHROME_SESSION_WINDOW = 15 * MiB
LINUX_DEFAULT_SNDBUF = 4 * MiB
QUINN_BBR_INITIAL_WINDOW = 200 * 1_200
TCP_INITIAL_WINDOW = 10 * 1_448
WT_AHEAD = {0.005: (2.0e6, 2.9e6), 0.040: (2.0e6, 2.9e6), 0.150: (4.6e6, 6.3e6)}
QUIC_RECEIVE = (478e6, 816e6)
TCP_RECEIVE = (900e6, 900e6)

# name: (transport, in-flight windows in bytes, browser receive range in bit/s, initial window in bytes,
#        round trips to the first byte as a range)
ARMS = {
    "WT": ("QUIC", (QUINN_SEND_WINDOW, CHROME_SESSION_WINDOW), QUIC_RECEIVE, QUINN_BBR_INITIAL_WINDOW, (2, 2.5)),
    "H3": ("QUIC", (QUINN_SEND_WINDOW, CHROME_STREAM_WINDOW), QUIC_RECEIVE, QUINN_BBR_INITIAL_WINDOW, (2, 2)),
    "H2": ("TCP", (CHROME_STREAM_WINDOW,), TCP_RECEIVE, TCP_INITIAL_WINDOW, (3, 3)),
    "WS": ("TCP", (), TCP_RECEIVE, TCP_INITIAL_WINDOW, (4, 4)),
    "H2 at Linux's default buffers": ("TCP", (CHROME_STREAM_WINDOW, LINUX_DEFAULT_SNDBUF), TCP_RECEIVE, TCP_INITIAL_WINDOW, (3, 3)),
    "WS at Linux's default buffers": ("TCP", (LINUX_DEFAULT_SNDBUF,), TCP_RECEIVE, TCP_INITIAL_WINDOW, (4, 4)),
}
LINKS = (100e6, 300e6, 1000e6)
RTTS = (0.005, 0.040, 0.150)


def receive_rate(ms_per_mb):
    """The browser's receive path in bit/s from its IO thread's CPU per MB (10^6 B) delivered."""
    return 8e6 / (ms_per_mb / 1e3)


def rate(transport, windows, receive, link, rtt, packet=ETHERNET_PACKET):
    """The arm's ceiling in bit/s and what sets it; `packet` is the bytes the link counts for a full packet."""
    limits = [(link * PAYLOAD[transport] / packet, "link"), (receive, "receive path")]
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


def floors(arm, link, rtt, receive, setup=None, packet=ETHERNET_PACKET, iw=None):
    transport, windows, _, arm_iw, setups = ARMS[arm]
    iw = arm_iw if iw is None else iw
    setup = setups[0] if setup is None else setup
    bps, why = rate(transport, windows, receive, link, rtt, packet)
    marks = [FRAME * (k + 1) for k in range(FILL_FRAMES)]
    done = arrivals(marks[-1], bps, rtt, iw, marks)
    fill = setup * rtt + done[-1]
    gap = max(b - a for a, b in zip(done, done[1:]))
    ahead = WT_AHEAD[rtt] if arm == "WT" else (0.0, 0.0)
    jump = tuple(rtt + (q + FRAME) / (bps / 8) for q in ahead)
    return bps, why, fill, jump, gap


def table(receive_ms_per_mb=None):
    """The floors per cell; `receive_ms_per_mb` maps an arm to its measured receive cost, in place of its range."""
    rows = ["| link, Mbit/s | RTT, ms | arm | ceiling, Mbit/s | set by | F, s | J, s | G, s |",
            "| ---: | ---: | --- | ---: | --- | ---: | ---: | ---: |"]
    for link in LINKS:
        for rtt in RTTS:
            for arm, (_, _, receive, _, setups) in ARMS.items():
                if receive_ms_per_mb and arm in receive_ms_per_mb:
                    receive = (receive_rate(receive_ms_per_mb[arm]),)
                out = [floors(arm, link, rtt, r, s) for r, s in itertools.product(receive, setups)]
                bps, why = sorted({o[0] for o in out}), sorted({o[1] for o in out}, key=str.lower)
                rows.append(f"| {link / 1e6:.0f} | {rtt * 1e3:.0f} | {arm} | {span(bps[0] / 1e6, bps[-1] / 1e6, 0)} "
                            f"| {' / '.join(why)} | {span(*minmax(o[2] for o in out))} "
                            f"| {span(*minmax(j for o in out for j in o[3]))} | {span(*minmax(o[4] for o in out))} |")
    return "\n".join(rows)


def minmax(xs):
    xs = list(xs)
    return min(xs), max(xs)


def span(a, b, digits=2):
    return f"{a:.{digits}f}" if round(a, digits) == round(b, digits) else f"{a:.{digits}f}–{b:.{digits}f}"


if __name__ == "__main__":
    measured = dict(a.split("=") for a in sys.argv[1:])
    sys.stdout.write(table({arm: float(ms) for arm, ms in measured.items()}) + "\n")
