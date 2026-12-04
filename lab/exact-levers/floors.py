"""The press's wire floor, s, per lever and cell: lab/exact-levers/README.md §Floors. Derived, not measured: the model of
claude/work-ledger:docs/queue/EXACT-PATH-OPTIONS/floors.py (slow start doubling each round trip until the window
reaches the share's bandwidth-delay product, then the rest at the share's rate), with the view's download here a
window's refill of BACKLOG bytes, not a whole series.

usage: python3 floors.py EXACT_BYTES BACKLOG_BYTES [IN_FLIGHT_BYTES]
"""
import sys

IW, WIDE = 12_000, 38_400
CELLS = [(18, 46, 20), (18, 46, 800), (18, 46, 0)]


def transfer(f, rate, rtt, cwnd):
    sent, t = 0.0, 0.0
    while sent < f:
        if cwnd >= rate * rtt:
            return t + (f - sent) / rate
        sent += cwnd
        t += rtt
        cwnd *= 2
    return t


def during(f, backlog, rate, rtt, iw):
    """Fair share with the backlog until it drains, then the whole rate: one ask's trip, then the bytes."""
    t, sent, cwnd, share = 0.0, 0.0, iw, rate / 2
    while sent < f:
        left = max(0.0, backlog - share * t)
        r = share if left > 0 else rate
        step = min(cwnd, r * rtt)
        sent += step
        t += rtt if step == cwnd and cwnd < r * rtt else step / r
        cwnd *= 2
    return rtt + t


def row(f, backlog, in_flight, mbit, rtt_ms, queue_ms):
    rate, rtt, loaded = mbit * 1e6 / 8, rtt_ms / 1e3, (rtt_ms + queue_ms) / 1e3
    return {
        "rest, first": rtt + transfer(f, rate, rtt, IW),
        "rest, first, 38 400 B": rtt + transfer(f, rate, rtt, WIDE),
        "rest, grown": rtt + f / rate,
        "during, first": during(f, backlog, rate, loaded, IW),
        "during, first, 38 400 B": during(f, backlog, rate, loaded, WIDE),
        "during, paused": during(f, in_flight, rate, loaded, IW),
        "F / R": f / rate,
    }


if __name__ == "__main__":
    f, backlog = float(sys.argv[1]), float(sys.argv[2])
    in_flight = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    cols = list(row(f, backlog, in_flight, *CELLS[0]))
    print("| Mbit/s | RTT ms | queue ms | " + " | ".join(cols) + " |")
    print("|" + " ---: |" * (3 + len(cols)))
    for c in CELLS:
        v = row(f, backlog, in_flight, *c)
        print(f"| {c[0]} | {c[1]} | {c[2]} | " + " | ".join(f"{v[k]:.2f}" for k in cols) + " |")
