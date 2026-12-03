"""Floors of the exact press's wire stage for options A/B (a session of its own) and C (one session, the frame ranked first).

Derived, not measured: slow start from quinn's 12 000 B doubling each round trip until the window reaches the share's
bandwidth-delay product, then the remainder at the share's rate; a fill on the other session keeps sending through the
exact frame's transfer (its 6 MiB written ahead outlasts a 2.15 MB frame at half the rate), so the share is one half.
"""

F = 107_410_134 / 50          # dbts_b1, one exact frame, bytes (docs/transport/link-profiles.md §2)
IW = 12_000                   # quinn's initial window, bytes


def transfer(rate_bps, rtt_s, cwnd, share):
    rate = rate_bps * share / 8
    sent, t = 0.0, 0.0
    while sent < F:
        if cwnd >= rate * rtt_s:
            return t + (F - sent) / rate
        sent += cwnd
        t += rtt_s
        cwnd *= 2
    return t


def row(rate_mbit, rtt0_ms, queue_ms):
    r, rtt0, loaded = rate_mbit * 1e6, rtt0_ms / 1e3, (rtt0_ms + queue_ms) / 1e3
    return {
        "A/B rest": rtt0 + transfer(r, rtt0, IW, 1.0),
        "C rest": rtt0 + F * 8 / r,
        "A/B fill": loaded + transfer(r, loaded, IW, 0.5),
        "A/B fill, 38 400 B start": loaded + transfer(r, loaded, 38_400, 0.5),
        "C fill, ranked": loaded + F * 8 / r,
        "C fill, equal rank": loaded + F * 8 / (r / 2),
        "line F/R": F * 8 / r,
    }


CELLS = [(18, 46, 20), (18, 46, 800), (103, 46, 5), (103, 46, 20), (103, 46, 360), (103, 92, 20),
         (218, 10, 5), (218, 10, 240), (600, 2, 5)]

if __name__ == "__main__":
    cols = list(row(*CELLS[0]))
    print("| Mbit/s | idle RTT ms | queue ms | " + " | ".join(cols) + " |")
    print("|" + " ---: |" * (3 + len(cols)))
    for c in CELLS:
        v = row(*c)
        print(f"| {c[0]} | {c[1]} | {c[2]} | " + " | ".join(f"{v[k]:.2f}" for k in cols) + " |")
