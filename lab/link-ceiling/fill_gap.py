#!/usr/bin/env python3
"""The whole-series fill's gap to its link floor, split into parts: docs/transport/link-ceiling.md §7 says what each is.

usage: fill_gap.py   the parts for the measured fills, with the unknown queue depth and header size swept
"""
import math

from floor import link_floor, sender_floor

UDP_TOOL = 52.95e6  # HOST-CEILING's UDP ceiling: payload of 1 200 B datagrams at the receiver, bit/s
TOOL_DATAGRAM = 1200
IP_UDP = 28  # IPv4 and UDP headers, bytes
FILL = 34_277_351  # dbts_b1 frames 0-15, C2r's one range
# quinn-proto 0.11.19 src/congestion/cubic.rs and nginx 1.29.8 ngx_event_quic_ack.c: both 0.7 and 0.4, no HyStart
BETA, C = 0.7, 0.4


def goodput(datagram, overhead, shaper_counts_ip):
    """Application bytes a QUIC flow carries under the cap the UDP tool read, bit/s."""
    cap = UDP_TOOL * (TOOL_DATAGRAM + IP_UDP) / TOOL_DATAGRAM if shaper_counts_ip else UDP_TOOL
    on_wire = datagram + IP_UDP if shaper_counts_ip else datagram
    return cap * (datagram - overhead) / on_wire


def cubic_fill(size, bps, rtt, queue, iw, mss=1200):
    """A round-by-round fluid Cubic sender with no HyStart on a cap of `bps` with `queue` bytes of buffer.

    Returns {part: seconds}; the parts sum to the fill's time from the ask to the last byte."""
    rate, bdp = bps / 8, bps * rtt / 8
    cwnd, ssthresh, w_max, k, since_cut = float(iw), math.inf, 0.0, 0.0, 0.0
    left, parts, cut = float(size), dict(bytes=size / rate, rtt=rtt, start=0.0, below=0.0, repair=0.0, tail=0.0), False
    while left > 0:
        sent = min(cwnd, left)
        lost = max(0.0, sent - bdp - queue)
        delivered = sent - lost
        last = sent >= left
        parts["below" if cut else "start"] += 0.0 if last else max(0.0, rtt - delivered / rate)
        parts["repair"] += lost / rate
        parts["tail"] += rtt if last and lost else 0.0
        left -= delivered
        if lost:
            if cwnd < ssthresh:
                cwnd += delivered  # the acknowledgements that come back before the first loss is declared
            w_max = cwnd * (1 + BETA) / 2 if cwnd < w_max else cwnd
            ssthresh = cwnd = max(cwnd * BETA, 2 * mss)
            k, since_cut, cut = (w_max / mss * (1 - BETA) / C) ** (1 / 3), 0.0, True
        elif cwnd < ssthresh:
            cwnd += delivered
        else:
            since_cut += max(rtt, delivered / rate)
            target = (C * (since_cut + rtt - k) ** 3 + w_max / mss) * mss
            reno = (w_max / mss * BETA + 3 * (1 - BETA) / (1 + BETA) * since_cut / rtt) * mss
            cwnd = min(max(cwnd, target, reno), 2 * cwnd)
    return parts


def main():
    print("# theory: a model, not a measurement; queue depth and the shaper's byte count are not known, so swept")
    cases = [("W run 1 / nginx run 1", 0.128, (6757, 6525)), ("W run 2 / nginx run 2", 0.117, (6668, 6603))]
    for label, rtt, measured in cases:
        floor = link_floor(FILL, 53e6, rtt, 0) * 1000
        print(f"\n{label}: round trip {rtt * 1000:.0f} ms, link floor {floor:.0f} ms, measured {measured[0]} / {measured[1]} ms")
        print("datagram\tshaper counts\tgoodput Mbit/s\theaders ms\tqueue\tstart ms\texit repair ms\tbelow ms\ttail ms\tmodel ms")
        for datagram, overhead in ((1200, 40), (1452, 30)):
            for counts_ip in (False, True):
                bps = goodput(datagram, overhead, counts_ip)
                headers = (FILL * 8 / bps - FILL * 8 / 53e6) * 1000
                bdp = bps * rtt / 8
                for share in (0.0, 0.25, 0.5, 1.0):
                    p = cubic_fill(FILL, bps, rtt, share * bdp, 12_000)
                    total = sum(p.values()) * 1000
                    print("\t".join([str(datagram), "IP" if counts_ip else "payload", f"{bps / 1e6:.2f}", f"{headers:.0f}",
                                     f"{share:.2f} BDP", f"{p['start'] * 1000:.0f}", f"{p['repair'] * 1000:.0f}",
                                     f"{p['below'] * 1000:.0f}", f"{p['tail'] * 1000:.0f}", f"{total:.0f}"]))
        new = sender_floor(FILL, 53e6, rtt, 0, "new", 12_000) * 1000
        print(f"floor.py's new-window floor at 53 Mbit/s, no loss: {new:.0f} ms")


if __name__ == "__main__":
    main()
