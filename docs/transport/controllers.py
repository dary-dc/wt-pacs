#!/usr/bin/env python3
"""Each congestion controller from its specification, on the target's links: the derived numbers of controllers.md."""
import math
import random

MSS = 1452  # bytes of a packet's payload, as ../native/quic_grid.py
IW = 14_720  # bytes: RFC 9002 §7.2's initial window
CREDIT_CONN = 15 * 1024 * 1024  # bytes: Chromium's connection window, as ../native/quic_streams.py
SEND_WINDOW = 10_000_000  # bytes: quinn's default send window, which the server keeps
CAP = min(CREDIT_CONN, SEND_WINDOW)  # in flight over a stream per frame (../adr/stream-shape.md): no one stream's credit binds
FILL = 34_300_000  # bytes: the opening fill, frames 0–15 of evidence/sent-bytes.md §8's fixture
FRAME = 2_100_000  # bytes: frame 40 of that fixture, one jump's exact frame
SMALL = 250_000  # bytes: a small frame, as transport-conclusions.md §1 asks it
STEP = 4 * FRAME  # bytes: one scroll step of four frames
LINKS = [  # name, Mbit/s, idle RTT ms, buffer ms: link-conditions.md §Link profiles, as ../native/cc_next.py
    ("cellular p50", 103, 26, 725.0),
    ("cellular p10", 18, 52, 725.0),
    ("Wi-Fi p50", 218, 10, 240.0),
]
LOSSES = [1e-4, 1e-3, 1e-2, 3e-2]
BETA_RENO, BETA_CUBIC, C_CUBIC = 0.5, 0.7, 0.4  # RFC 9002 kLossReductionFactor; RFC 9438 §4.6, §5.1
BBR3_LOSS_THRESH = 0.02  # draft-ietf-ccwg-bbr-07 §2.8
BBR3_HEADROOM = 0.15  # draft-ietf-ccwg-bbr-07 §2.8
CSS_GROWTH_DIVISOR, CSS_ROUNDS = 4, 5  # RFC 9406 §4.3
COPA_DELTA = 0.5  # Copa §2, the default mode


def pps(mbps):
    return mbps * 1e6 / 8 / MSS


def bdp_bytes(mbps, rtt_ms):
    return mbps * 1e6 / 8 * rtt_ms / 1e3


def mbps_of(window_pkts, rtt_ms):
    return window_pkts * MSS * 8 / (rtt_ms / 1e3) / 1e6


def reno_window(p):
    """Packets: AIMD(1, 0.5)'s mean window, RFC 9438 Figure 3."""
    return math.sqrt(1 * (1 + BETA_RENO) / (2 * (1 - BETA_RENO) * p))


def cubic_window(p, rtt_ms):
    """Packets: the larger of RFC 9438 Figure 6 and its Reno-friendly AIMD(3(1-β)/(1+β), β), as §4.3 picks."""
    rtt = rtt_ms / 1e3
    concave = (C_CUBIC * (3 + BETA_CUBIC) / (4 * (1 - BETA_CUBIC))) ** 0.25 * rtt ** 0.75 / p ** 0.75
    alpha = 3 * (1 - BETA_CUBIC) / (1 + BETA_CUBIC)
    friendly = math.sqrt(alpha * (1 + BETA_CUBIC) / (2 * (1 - BETA_CUBIC) * p))
    return max(concave, friendly), concave >= friendly


def settled_rate(name, mbps, rtt_ms, p):
    """Mbit/s each settles at under iid random loss p with no queue of its own."""
    if name == "NewReno":
        return min(mbps, mbps_of(reno_window(p), rtt_ms))
    if name == "CUBIC":
        return min(mbps, mbps_of(cubic_window(p, rtt_ms)[0], rtt_ms))
    if name == "BBRv3" and p > BBR3_LOSS_THRESH:
        return float("nan")  # no closed form: every probe is cut and bw_shortterm falls by 0.7 a lossy round
    return mbps * (1 - p)  # BBRv1, BBRv3 under its threshold, Copa: no term for random loss in their models


def loss_queue_ms(mbps, rtt_ms, buf_ms, beta):
    """A loss-based window filling the buffer: (lowest, highest) standing queue, ms, CAP binding if it is below."""
    rate = mbps * 1e6 / 8
    bdp = bdp_bytes(mbps, rtt_ms)
    full = bdp + rate * buf_ms / 1e3
    top = min(full, CAP)
    low = top if CAP < full else beta * top  # CAP binding first, nothing overflows and nothing is cut
    return max(0.0, low - bdp) / rate * 1e3, max(0.0, top - bdp) / rate * 1e3


def slow_start_time_ms(size, mbps, rtt_ms, window=IW):
    """A doubling window from `window` bytes, then the line rate: ms to deliver `size` bytes, a last RTT included."""
    rate, bdp, t, left = mbps * 1e6 / 8, bdp_bytes(mbps, rtt_ms), 0.0, size
    while left > 0 and window < bdp:
        left -= window
        t += rtt_ms
        window *= 2
    return t + max(0.0, left) / rate * 1e3 + (rtt_ms if left > 0 else 0.0)


def line_rate_time_ms(size, mbps, rtt_ms):
    return size / (mbps * 1e6 / 8) * 1e3 + rtt_ms


def rounds_to_bdp(mbps, rtt_ms):
    return math.ceil(math.log2(bdp_bytes(mbps, rtt_ms) / IW))


def hystart_thresh_ms(rtt_ms):
    """RFC 9406 §4.2: max(MIN_RTT_THRESH, min(lastRoundMinRTT / MIN_RTT_DIVISOR, MAX_RTT_THRESH))."""
    return max(4.0, min(rtt_ms / 8, 16.0))


def bbr1_fall(mbps, rtt_ms, buf_ms, k):
    """The link falls k-fold: BBRv1 keeps the old max for 10 rounds, in flight capped at 2 old BDPs.
    Returns (queue ms at the new rate, seconds of those 10 rounds, whether the buffer overflows)."""
    new = mbps / k
    queue = (2 * bdp_bytes(mbps, rtt_ms) - bdp_bytes(new, rtt_ms)) / (new * 1e6 / 8) * 1e3
    held = min(queue, buf_ms)
    return held, 10 * (rtt_ms + held) / 1e3, queue > buf_ms


def cubic_grow_s(from_bytes, to_bytes):
    """Seconds of window-limited sending for W_cubic to grow between two windows, Figure 1 with K = 0 (RFC 9438 §4.10)."""
    return ((to_bytes - from_bytes) / MSS / C_CUBIC) ** (1 / 3)


def cubic_rise_s(mbps, rtt_ms, k):
    """The link rises k-fold from a window at its BDP: seconds for W_cubic to add the new BDP's bytes."""
    return cubic_grow_s(bdp_bytes(mbps, rtt_ms), bdp_bytes(mbps * k, rtt_ms))


def css_exit_window(mbps, rtt_ms):
    """Bytes, (lowest, highest): slow start's exit seen at the first doubling past BDP plus the threshold's queue,
    then CSS_ROUNDS paced rounds of 1 + 1/CSS_GROWTH_DIVISOR each (RFC 9406 §4.2)."""
    seen = bdp_bytes(mbps, rtt_ms) + mbps * 1e6 / 8 * hystart_thresh_ms(rtt_ms) / 1e3
    css = (1 + 1 / CSS_GROWTH_DIVISOR) ** CSS_ROUNDS
    return seen * css, 2 * seen * css


def queue_ms(window, mbps, rtt_ms):
    return max(0.0, window - bdp_bytes(mbps, rtt_ms)) / (mbps * 1e6 / 8) * 1e3


def bbr1_rise_s(rtt_ms, k):
    """Each 8-phase gain cycle raises the max by at most 5/4: seconds of cycles to reach k times the rate."""
    return math.ceil(math.log(k) / math.log(1.25)) * 8 * rtt_ms / 1e3


def bbr3_rise_rounds(k):
    """Within ProbeBW_UP the pacing gain 1.25 compounds once a round: rounds to reach k times the rate."""
    return math.ceil(math.log(k) / math.log(1.25))


def inflight_too_high(lost, n):
    """Whether IsInflightTooHigh() fires on some ACK, each ACK's rate sample covering the last n packets of `lost`
    (draft-ietf-ccwg-bbr-07 §5.5.10.2): n·LossThresh crossed by a window sliding a packet at a time."""
    window = sum(lost[:n])
    for i in range(n, len(lost)):
        if window > n * BBR3_LOSS_THRESH:
            return True
        window += lost[i] - lost[i - n]
    return False


def bbr3_probe_cut(n, p, rounds, trials=4000, seed=1):
    """Chance random loss p alone cuts a probe of `rounds` rounds of n packets each: seeded Monte Carlo."""
    rng = random.Random(seed)
    return sum(inflight_too_high([rng.random() < p for _ in range(n * (rounds + 1))], n) for _ in range(trials)) / trials


def copa_queue_ms(mbps):
    """Copa §2.2: the queue cycles between 0 and 2.5/δ packets, mean 1.25/δ; returned at the link's rate, ms."""
    per_pkt = MSS / (mbps * 1e6 / 8) * 1e3
    return 1.25 / COPA_DELTA * per_pkt, 2.5 / COPA_DELTA * per_pkt


def near(a, b):
    return abs(a - b) < 1e-9 * max(1.0, abs(b))


def check():
    """Each function against the sources' own figures or arithmetic done by hand; each term's mutation fails one."""
    assert CAP == SEND_WINDOW == 10_000_000 and CREDIT_CONN == 15_728_640
    assert BBR3_LOSS_THRESH == 0.02 and BBR3_HEADROOM == 0.15 and COPA_DELTA == 0.5
    assert near(pps(116.16), 10_000) and bdp_bytes(100, 10) == 125_000 and near(mbps_of(1000, 116.16), 100)
    assert round(reno_window(1e-2)) == 12 and round(reno_window(1e-4)) == 122  # RFC 9438 Table 1: 12, 120
    assert round(cubic_window(1e-6, 100)[0]) == 5926 and round(cubic_window(1e-3, 100)[0]) == 39  # Table 1: 5926, 38
    assert round(cubic_window(1e-5, 10)[0]) == 387 and not cubic_window(1e-5, 10)[1]  # Table 2: 379, Reno-friendly
    assert settled_rate("BBRv1", 100, 10, 0.01) == 99 and settled_rate("BBRv3", 100, 10, 0.01) == 99
    assert math.isnan(settled_rate("BBRv3", 100, 10, 0.03)) and settled_rate("NewReno", 100, 10, 1e-6) == 100
    assert near(settled_rate("NewReno", 100, 100, 0.01), mbps_of(math.sqrt(150), 100))
    assert round(2 / math.log(2), 2) == 2.89 and round(4 * math.log(2), 2) == 2.77  # draft-00 §2, draft-07 §2.5
    assert hystart_thresh_ms(26) == 4.0 and hystart_thresh_ms(52) == 6.5 and hystart_thresh_ms(200) == 16.0
    assert rounds_to_bdp(103, 26) == 5 and slow_start_time_ms(IW, 103, 26) == 26
    assert slow_start_time_ms(4 * IW, 103, 26) == 3 * 26  # 1, 2, then 4 windows of 14 720 B
    assert near(line_rate_time_ms(1_250_000, 100, 10), 110)
    assert all(near(q, w) for q, w in zip(loss_queue_ms(100, 10, 100, 0.5), (45, 100)))  # 0.5 × 1.375 MB − 125 kB, under CAP
    assert all(near(q, 700) for q in loss_queue_ms(100, 100, 1000, 0.5))  # 1.25 + 12.5 MB, over CAP: CAP holds 8.75 MB queued
    assert near(queue_ms(225_000, 100, 10), 8) and queue_ms(0, 100, 10) == 0.0
    lo, hi = css_exit_window(100, 80)  # 1 MB BDP + 10 ms of 12.5 MB/s, × 1.25^5
    assert near(lo, 1_125_000 * 1.25 ** 5) and hi == 2 * lo
    assert near(cubic_grow_s(0, 0.4 * 1000 * MSS), 10) and near(cubic_rise_s(100, 10, 2), cubic_grow_s(0, 125_000))
    q, held_s, over = bbr1_fall(100, 10, 1000, 4)  # 2 × 125 kB − 31.25 kB at 3.125 MB/s; 10 × (10 + 70) ms
    assert near(q, 70) and near(held_s, 0.8) and not over
    assert bbr1_fall(100, 10, 50, 4)[:3:2] == (50, True) and near(bbr1_rise_s(10, 2), 0.32) and bbr3_rise_rounds(2) == 4  # 1.25^4 > 2 > 1.25^3
    spread = [i % 60 == 59 for i in range(300)]  # one loss in 60: never more than 2 in a window of 100
    assert not inflight_too_high([i < 2 for i in range(200)], 100) and inflight_too_high([i < 3 for i in range(200)], 100)
    assert not inflight_too_high(spread, 100) and sum(spread) > 100 * BBR3_LOSS_THRESH
    assert bbr3_probe_cut(100, 0.0, 2) == 0.0 and bbr3_probe_cut(100, 1.0, 2) == 1.0
    assert bbr3_probe_cut(50, 0.02, 1, trials=400) < bbr3_probe_cut(50, 0.02, 2, trials=400)  # more ACKs, more chances
    assert bbr3_probe_cut(100, 0.01, 1, trials=400) > 0.0794  # at least one fixed window's binomial tail
    mean, top = copa_queue_ms(116.16)  # a packet is 0.1 ms at 116.16 Mbit/s
    assert near(mean, 0.25) and near(top, 0.5)


def main():
    check()
    names = ["NewReno", "CUBIC", "BBRv1", "BBRv3", "Copa"]
    print("## Settled rate under random loss, Mbit/s (D)\n")
    print("| link | loss | " + " | ".join(names) + " |")
    print("| --- | --- |" + " ---: |" * len(names))
    for link, mbps, rtt, _ in LINKS:
        for p in LOSSES:
            cells = [f"{r:.1f}" if r == r else "—" for r in (settled_rate(n, mbps, rtt, p) for n in names)]
            print(f"| {link} | {p:.2%} | " + " | ".join(cells) + " |")
    print("\n## The opening fill under random loss, s (D)\n")
    print("| link | loss | NewReno and CUBIC | BBRv1, BBRv3 under 2 %, Copa |")
    print("| --- | --- | ---: | ---: |")
    for link, mbps, rtt, _ in LINKS:
        for p in LOSSES[:3]:
            loss_based, model = (FILL * 8 / (settled_rate(n, mbps, rtt, p) * 1e6) for n in ("CUBIC", "BBRv3"))
            print(f"| {link} | {p:.2%} | {loss_based:.1f} | {model:.1f} |")
    print("\n## BBRv3: chance random loss alone cuts a probe, checked on every ACK of REFILL and UP (D, simulated)\n")
    print("| link | 1.25 BDP packets | 0.1 % | 0.5 % | 1 % | 1.5 % | 1 %, one round only | rate given up at 1 %, at most |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for link, mbps, rtt, _ in LINKS:
        n = round(1.25 * bdp_bytes(mbps, rtt) / MSS)
        cut = [bbr3_probe_cut(n, p, 2) for p in (1e-3, 5e-3, 1e-2, 1.5e-2)]
        cells = " | ".join(f"{c:.3f}" for c in cut)
        print(f"| {link} | {n} | {cells} | {bbr3_probe_cut(n, 1e-2, 1):.3f} | {cut[2] * BBR3_HEADROOM:.1%} |")
    print("\n## Standing queue with nothing lost, ms (D)\n")
    print("| link | BDP kB | BDP + buffer MB | NewReno | CUBIC | CUBIC after HyStart++ and CSS | s to the buffer's top "
          "| BBRv1 cap | BBRv1 probe | Copa mean · top |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for link, mbps, rtt, buf in LINKS:
        r = loss_queue_ms(mbps, rtt, buf, BETA_RENO)
        c = loss_queue_ms(mbps, rtt, buf, BETA_CUBIC)
        full = bdp_bytes(mbps, rtt) + mbps * 1e6 / 8 * buf / 1e3
        lo, hi = css_exit_window(mbps, rtt)
        cm, ct = copa_queue_ms(mbps)
        print(f"| {link} | {bdp_bytes(mbps, rtt) / 1e3:.0f} | {full / 1e6:.2f} | {r[0]:.0f}–{r[1]:.0f} | {c[0]:.0f}–{c[1]:.0f} | "
              f"{queue_ms(lo, mbps, rtt):.0f}–{queue_ms(hi, mbps, rtt):.0f} | "
              f"{cubic_grow_s(hi, min(full, CAP)):.0f}–{cubic_grow_s(lo, min(full, CAP)):.0f} | "
              f"{rtt:.0f} | {0.25 * rtt:.1f} | {cm:.2f} · {ct:.2f} |")
    print("\n## From a start: ms to deliver, slow start from 14 720 B against the line rate (D)\n")
    print("| link | rounds to BDP | fill ss · line | step ss · line | frame ss · line | 250 kB ss · line |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    for link, mbps, rtt, _ in LINKS:
        cells = [f"{slow_start_time_ms(s, mbps, rtt):.0f} · {line_rate_time_ms(s, mbps, rtt):.0f}"
                 for s in (FILL, STEP, FRAME, SMALL)]
        print(f"| {link} | {rounds_to_bdp(mbps, rtt)} | " + " | ".join(cells) + " |")
    print("\n## A jump during a fill: ms for the exact frame, ranked first, behind each standing queue (D)\n")
    print("| link | frame | at the buffer's top | CUBIC after CSS | window-bound (≤ 1 BDP) | pacer-bound (~0) |")
    print("| --- | --- | ---: | ---: | ---: | ---: |")
    for link, mbps, rtt, buf in LINKS:
        lo, hi = css_exit_window(mbps, rtt)
        for size, label in ((FRAME, "2.1 MB"), (SMALL, "250 kB")):
            base = line_rate_time_ms(size, mbps, rtt)
            print(f"| {link} | {label} | {base + loss_queue_ms(mbps, rtt, buf, BETA_CUBIC)[1]:.0f} | "
                  f"{base + queue_ms(lo, mbps, rtt):.0f}–{base + queue_ms(hi, mbps, rtt):.0f} | {base + rtt:.0f} | {base:.0f} |")
    print("\n## A sudden change of the link (D)\n")
    print("| link | fall ×4: BBRv1 queue ms · s held · overflows | rise ×4: CUBIC s · BBRv1 s · BBRv3 rounds |")
    print("| --- | --- | --- |")
    for link, mbps, rtt, buf in LINKS:
        q, s, over = bbr1_fall(mbps, rtt, buf, 4)
        print(f"| {link} | {q:.0f} · {s:.1f} · {'yes' if over else 'no'} | "
              f"{cubic_rise_s(mbps / 4, rtt, 4):.1f} · {bbr1_rise_s(rtt, 4):.2f} · {bbr3_rise_rounds(4)} |")


if __name__ == "__main__":
    main()
