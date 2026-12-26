#!/usr/bin/env python3
"""The derived prediction for run.sh: a round-by-round model of RFC 9438's Cubic (C = 0.4,
β = 0.7, Reno-friendly region) on one tail-drop FIFO, with iid loss each round, against the same with
`cubic-classify-bound`'s rule (a random loss skips the cut unless the round lost over 2 % of its window), and a
variant not built (`one-packet-floor`: the bound never under one packet).
Theory only: no slow start, no recovery epoch, one cut a round. docs/transport/evidence/candidate-on-a-relay.md

    python3 lab/candidate-relay/round_model.py [RATE_KBIT RTT_MS QUEUE_PKTS]
"""
import math
import random
import sys

MSS = 1452
C, BETA = 0.4, 0.7


def run(rule, loss, rate_kbit, rtt_ms, queue, rounds=40_000, seed=1):
    rng = random.Random(seed)
    rtt = rtt_ms / 1000
    bdp = rate_kbit * 1000 * rtt / 8 / MSS
    w = w_max = bdp
    t = 0.0
    delivered = 0.0
    queue_sum = 0.0
    for _ in range(rounds):
        sent = int(w)
        lost = sum(rng.random() < loss for _ in range(sent))
        overflow = w > bdp + queue
        delivered += min(w, bdp) - lost
        queue_sum += min(max(w - bdp, 0), queue)
        bound = max(0.02 * sent, 1) if rule == "one-packet-floor" else 0.02 * sent
        cut = overflow or (lost > 0 and (rule == "cubic-restart" or lost > bound))
        if cut:
            w_max, w, t = w, max(w * BETA, 2), 0.0
            continue
        t += rtt
        k = (w_max * (1 - BETA) / C) ** (1 / 3)
        cubic = C * (t - k) ** 3 + w_max
        reno = w_max * BETA + 3 * (1 - BETA) / (1 + BETA) * t / rtt
        w = max(cubic, reno, w + 1 / w)
    mbit = delivered * MSS * 8 / (rounds * rtt) / 1e6
    return mbit, queue_sum / rounds * MSS * 8 / (rate_kbit * 1000) * 1000


if __name__ == "__main__":
    rate, rtt, queue = (float(a) for a in sys.argv[1:4]) if len(sys.argv) > 3 else (20000, 50, 50)
    print("loss_pct\tarm\tmbit_s\tmean_queue_ms\tmathis_mbit_s")
    for loss in (0.0, 0.001, 0.01, 0.03):
        mathis = 1.22 * MSS * 8 / (rtt / 1000 * math.sqrt(loss)) / 1e6 if loss else float("nan")
        for rule in ("cubic-restart", "cubic-classify-bound", "one-packet-floor"):
            mbit, q = run(rule, loss, rate, rtt, queue)
            print("%g\t%s\t%.2f\t%.1f\t%.2f" % (loss * 100, rule, mbit, q, mathis))
