#!/usr/bin/env python3
"""The floor of a timed transfer on a link: docs/transport/link-ceiling.md says what each term is and where it is from.

usage: floor.py [cells.tsv]   each measured cell beside its link's and a real sender's floor, in ms
       floor.py --grid          every relay form and host profile against the fixtures' standard transfers
"""
import math
import os
import sys

DATAGRAM = 1200  # bytes a packet carries in this model; headers are left out, which only lowers the floor
QUIC_IW = 12_000  # quinn's initial window: docs/transport/link-profiles.md §2
TCP_IW = 14_480  # Linux: 10 segments of 1 448 B

# name: (bottleneck bit/s, round trip at rest s, random loss on the data's way)
RELAY = {
    "CLEAN": (90e6, 0.002, 0.0),
    "LTE": (50e6, 0.038, 0.001),
    "LOSS": (20e6, 0.040, 0.01),
    "DEEP103": (103e6, 0.046, 0.0),
    "DEEP18": (18e6, 0.046, 0.0),
    "LONG": (50e6, 0.300, 0.001),
}
PATH_BPS = 53e6  # the lab host's path, UDP: docs/transport/evidence/host-ceiling.md
PATH_RTT = (0.114, 0.161)
# a host profile on the server's egress (lab/host/egress-profile): its rate, the delay it adds one way, its loss
PROFILES = {
    "clean-40": (40e6, 0.0, 0.0),
    "loss1-40": (40e6, 0.0, 0.01),
    "loss3-40": (40e6, 0.0, 0.03),
    "far-40": (40e6, 0.100, 0.0),
    "lte-40": (40e6, 0.019, 0.001),
    "deep-18": (18e6, 0.023, 0.0),
}
# dbts_b1: a view frame, a jump's coded group (two frames), the window (frames 0-15), an exact frame, the whole view
TRANSFERS = {"view frame": 464_166, "jump group": 928_332, "window": 7_378_024, "exact frame": 2_148_203,
             "view series": 23_208_339}


def form(name):
    """A relay form, `path@<ms>` (the lab host's path at that round trip) or `<profile>@<ms>` (a profile on that path)."""
    if "@" in name:
        profile, rtt = name.split("@")
        bps, delay, loss = PROFILES.get(profile, (PATH_BPS, 0.0, 0.0))
        return bps, int(rtt) / 1000 + delay, loss
    return RELAY[name]


def grid():
    names = list(RELAY) + [f"{p}@{int(r * 1000)}" for p in ["path", *PROFILES] for r in PATH_RTT]
    print("form\ttransfer\tbytes\tlink_ms\twarm_sender_ms\tnew_window_ms\tcold_ms")
    for name in names:
        bps, rtt, loss = form(name)
        for transfer, size in TRANSFERS.items():
            print("\t".join([name, transfer, str(size)] + [f"{f * 1000:.0f}" for f in (
                link_floor(size, bps, rtt, loss), *(sender_floor(size, bps, rtt, loss, s) for s in ("warm", "new", "cold")))]))


def link_floor(size, bps, rtt, loss):
    """The ask's round trip and the bytes at the rate the loss leaves; the queue stays empty."""
    return rtt + size * 8 / ((1 - loss) * bps)


def slow_start(size, bps, rtt, iw):
    """From the ask's send to the last byte, with the window doubling each round trip from `iw` until it holds the BDP."""
    bdp = bps * rtt / 8
    t, left, cwnd = rtt / 2, size, iw
    while left > 0:
        if cwnd >= bdp:
            return t + left * 8 / bps + rtt / 2
        sent = min(cwnd, left)
        left -= sent
        t += rtt if left > 0 else sent * 8 / bps + rtt / 2
        cwnd *= 2
    return t


def repair_rounds(packets, loss):
    """Expected extra round trips: one when any of the last flight is lost, again for its repairs' losses."""
    rounds, n = 0.0, packets
    while n * loss > 1e-6:
        rounds += 1 - (1 - loss) ** n
        n *= loss
    return rounds


def sender_floor(size, bps, rtt, loss, start="warm", iw=QUIC_IW, handshake_rtts=1):
    """`warm` or `idle`: the window is open; `new`: it grows from `iw`; `cold`: a handshake first, then as `new`."""
    last_flight = math.ceil(min(size, bps * rtt / 8) / DATAGRAM)
    if start in ("warm", "idle"):
        t = link_floor(size, bps, rtt, loss)
    else:
        t = slow_start(size / (1 - loss), bps, rtt, iw) + (handshake_rtts * rtt if start == "cold" else 0)
    return t + rtt * repair_rounds(last_flight, loss)


def ratio(measured, floor):
    return "-" if measured == "-" else f"{float(measured) / floor:.1f}"


def main(path):
    print("row\tcell\tform\tstart\tlink_ms\tsender_ms\tif_restarted_ms\tbefore_ms\tafter_ms\tbefore/sender\tafter/sender")
    with open(path) as rows:
        for line in rows:
            if line.startswith("#") or not line.strip():
                continue
            row, cell, name, size, start, before, after, _ = line.rstrip("\n").split("\t")
            bps, rtt, loss = form(name)
            link = link_floor(int(size), bps, rtt, loss)
            sender = sender_floor(int(size), bps, rtt, loss, start)
            restart = sender_floor(int(size), bps, rtt, loss, "new") if start == "idle" else None
            print("\t".join([row, cell, name, start, f"{link * 1000:.0f}", f"{sender * 1000:.0f}",
                             "-" if restart is None else f"{restart * 1000:.0f}", before, after,
                             ratio(before, sender * 1000), ratio(after, sender * 1000)]))


if __name__ == "__main__":
    if sys.argv[1:] == ["--grid"]:
        sys.exit(grid())
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "cells.tsv"))
