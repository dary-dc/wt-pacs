"""Slow start over one bottleneck: unpaced burst against quinn's pacer. Theory only (derived), no loss, acks per packet."""
import heapq, sys

MTU = 1200

def run(size, rtt=0.140, mbit=50.0, iw=12000, pace_n=None, burst_min=10, burst_max=256):
    serve = MTU * 8 / (mbit * 1e6)
    owd = rtt / 2
    cwnd, inflight, sent, acked = float(iw), 0, 0, 0
    tokens = None
    t, last_refill, link_free = 0.0, 0.0, 0.0
    events = []  # (time, kind)
    timer = None
    npk = -(-size // MTU)
    done = None
    def capacity():
        return min(max(cwnd * 0.002 / rtt, burst_min * MTU), burst_max * MTU)
    if pace_n:
        tokens = capacity()
    while True:
        # send while allowed
        while sent < npk and inflight + MTU <= cwnd + 1e-9:
            if pace_n:
                tokens = min(capacity(), tokens + pace_n * cwnd / rtt * (t - last_refill))
                last_refill = t
                if tokens < MTU:
                    if timer is None:
                        timer = t + (MTU - tokens) / (pace_n * cwnd / rtt) + 1e-9
                        heapq.heappush(events, (timer, 'pace'))
                    break
                tokens -= MTU
            arrive = max(t + owd, link_free) + serve
            link_free = arrive
            heapq.heappush(events, (arrive + owd, 'ack'))
            sent += 1; inflight += MTU
        if not events:
            break
        t, kind = heapq.heappop(events)
        if kind == 'pace':
            timer = None
        if kind == 'ack':
            inflight -= MTU; acked += 1
            cwnd += MTU
            if acked == npk:
                return t - owd  # last byte at the receiver
    return done

if __name__ != "__main__":
    raise SystemExit
sizes = [("C1f frame 0", 16028), ("C1x frame", 77593), ("C1f fill", 466786), ("C2a frame", 2123432), ("C2r fill", 34277351)]
rtt = float(sys.argv[1]) if len(sys.argv) > 1 else 0.140
print(f"RTT {rtt*1000:.0f} ms, 50 Mbit/s, no loss, an ACK per packet; times in ms from the ask's first byte sent (no request leg)")
print(f"{'transfer':12} {'bytes':>9} | {'S unpaced 12k':>13} | {'W cubic 12k N1.25':>17} ratio | {'paced N2 12k':>12} ratio | {'W bbr 240k N1.25':>16} ratio")
for name, b in sizes:
    s = run(b, rtt)
    w = run(b, rtt, pace_n=1.25)
    l = run(b, rtt, pace_n=2.0)
    bb = run(b, rtt, iw=240000, pace_n=1.25)
    print(f"{name:12} {b:>9} | {s*1000:13.0f} | {w*1000:17.0f} {s/w:5.2f} | {l*1000:12.0f} {s/l:5.2f} | {bb*1000:16.0f} {s/bb:5.2f}")
