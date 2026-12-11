#!/usr/bin/env python3
"""FILL-GAP-SPLIT-REVIEW: each part of link-ceiling.md §7 recomputed without fill_gap.py or floor.py.

usage: python3 -I recompute.py   prints the floors, parts 1 and 2, the residual and its rate, and the model's misses
"""
FILL = 34_277_351          # dbts_b1 frames 0-15, bytes (link-ceiling.md §7, fixtures)
CAP = 53e6                 # the floor's rate, bit/s (HOST-CEILING's 52.95 rounded, as §7)
IW = 12_000                # cubic-restart's and nginx's initial window, bytes
DGRAM = 1200

# (row, run, arm, median ms, round trip ms): h3-fetch.md lines 22-25, 50 (claude/h3-host-build) and 176-191 (claude/tcp-ways)
CELLS = [
    ("H3-HOST-RUN", 1, "W", 6757, 128), ("H3-HOST-RUN", 2, "W", 6668, 117),
    ("H3-HOST-RUN", 1, "S", 6525, 128), ("H3-HOST-RUN", 2, "S", 6603, 117),
    ("TCP-WAYS-RUN", 1, "W", 6979, 188), ("TCP-WAYS-RUN", 2, "W", 6717, 146),
    ("TCP-WAYS-RUN", 1, "H2", 6587, 188), ("TCP-WAYS-RUN", 2, "H2", 6051, 146),
    ("TCP-WAYS-RUN", 1, "WS", 6764, 188), ("TCP-WAYS-RUN", 2, "WS", 6384, 146),
]
# fill-gap-1211.txt, model ms at queue 0.25, 0.5, 1 BDP, over its four header cases (min, max), per H3-HOST-RUN run
MODEL = {1: (6226, 6735), 2: (6068, 6545)}


def bytes_ms(rate):
    return FILL * 8 / rate * 1000


def headers_ms(overhead):
    """QUIC short header, AEAD tag and STREAM frame inside each 1 200 B datagram the cap counts."""
    return bytes_ms(CAP * (DGRAM - overhead) / DGRAM) - bytes_ms(CAP)


def slow_start_ms(rtt_ms, rate):
    """Rounds a doubling window spends under the bandwidth-delay product, less what those rounds carried."""
    bdp, window, cost = rate / 8 * rtt_ms / 1000, IW, 0.0
    while window < bdp:
        cost += rtt_ms - window * 8 / rate * 1000
        window *= 2
    return cost


def main():
    print("# derived from the medians and round trips above; parts 1 and 2 theory")
    print("row\trun\tarm\tmedian\trtt\tlink floor\tgap\t×\tpart1 (30-45 B)\tpart2\tresidual\tresidual rate Mbit/s\t÷ goodput cap")
    for row, run, arm, median, rtt in CELLS:
        floor = rtt + bytes_ms(CAP)
        gap = median - floor
        quic = arm in ("W", "S")
        p1 = (headers_ms(30), headers_ms(45)) if quic else (0, 0)
        p2 = slow_start_ms(rtt, CAP * 0.965)
        residual = gap - p1[1] - p2, gap - p1[0] - p2
        bytes_time = median - rtt - p2
        rate = FILL * 8 / bytes_time / 1000
        print(f"{row}\t{run}\t{arm}\t{median}\t{rtt}\t{floor:.0f}\t{gap:.0f}\t{median / floor:.2f}\t{p1[0]:.0f}-{p1[1]:.0f}\t"
              f"{p2:.0f}\t{residual[0]:.0f}-{residual[1]:.0f}\t{rate:.1f}\t{rate / (CAP * 0.965 / 1e6):.3f}")
    print("\n# the model's sum at a queue of 0.25-1 BDP (fill-gap-1211.txt) against W's and S's medians: what it leaves")
    for row, run, arm, median, rtt in CELLS:
        if row == "H3-HOST-RUN":
            lo, hi = MODEL[run]
            print(f"run {run} {arm}: measured {median}, model {lo}-{hi}, left {median - hi}-{median - lo} ms")


if __name__ == "__main__":
    main()
