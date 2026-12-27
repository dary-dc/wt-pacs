#!/usr/bin/env python3
"""Round-by-round fluid model of the capped cubic-restart with a drain round (cubic-on-a-deep-queue.md §1). Theory."""
import random

MTU, G, PROBE_EVERY, PASS, ALARM, FILTER, SECONDS = 1452, 2.0, 2.0, 1.25, 3.0, 10, 30.0
LINKS = {  # rate bit/s, base RTT s, buffer s (a time, as link-conditions.md gives the loaded RTT)
    "cellular median": (103e6, 0.026, 0.725),
    "cellular slow tail": (18e6, 0.052, 0.725),
    "Wi-Fi median": (218e6, 0.010, 0.240),
    "wired": (50e6, 0.020, 0.100),
}


def run(link, noise=0.0, jitter=0.0, seed=0, fall_at=None, base_step_at=None, neighbour=None):
    rate, base, buf = LINKS[link]
    rate /= 8
    rnd = random.Random(seed)
    samples, least = [rate], base
    mode, since_probe, probe_round, srtt = "hold", 0.0, 0, base
    t = sent = queued_time = link_time = 0.0
    let_go_at = None
    while t < SECONDS:
        r = rate / 2 if fall_at is not None and t >= fall_at else rate
        b = base * 3 if base_step_at is not None and t >= base_step_at else base
        top = max(samples[-FILTER:])
        if mode == "free":
            w = float("inf")
        elif probe_round:
            w = max(top * least, 4 * MTU)
        else:
            w = max(G * top * least, 4 * MTU)
        path = b + jitter / 2
        if neighbour is not None:
            rtt = path + min(neighbour, buf)
            w = min(w, r * rtt / 2)  # two Cubic flows behind one full buffer: half each
            own_queue = 0.0
        else:
            own_queue = min(max(0.0, w - r * path) / r, buf)
            w = min(w, r * (path + own_queue))
            rtt = path + own_queue
        delivered = min(w, r * rtt)
        least_sample = rtt - jitter / 2 + jitter * min(rnd.random() for _ in range(8))
        least = min(least, least_sample)
        sample = delivered / rtt * (1 + rnd.uniform(-noise, noise))
        if not probe_round or sample > top:
            samples.append(sample)
        srtt = rtt  # quinn's 1/8 per ack settles within a round of 16 or more acks
        sent += delivered
        link_time += (r / 2 if neighbour is not None else r) * rtt
        queued_time += own_queue * rtt
        t += rtt
        if mode != "hold":
            continue
        if probe_round == 0:
            since_probe += rtt
            if since_probe >= PROBE_EVERY or srtt > ALARM * least:
                probe_round, since_probe = 1, 0.0
        elif least_sample <= PASS * least:
            probe_round = 0 if probe_round >= 2 else 2
        elif probe_round == 2:
            probe_round, samples = 3, [sample]
        elif probe_round == 3:
            mode, let_go_at = "free", t
        else:
            probe_round = 2
    return {
        "let go at s": None if let_go_at is None else round(let_go_at, 2),
        "own queue ms (time-mean)": round(1000 * queued_time / t, 1),
        "fill vs link": round(sent / link_time, 4),
    }


if __name__ == "__main__":
    print("own queue, whole 30 s fill, from the cap's steady state:")
    for link in LINKS:
        for noise, jit in [(0, 0), (0.05, 0), (0, 0.005), (0.10, 0.008)]:
            rows = [run(link, noise, jit, s) for s in range(3)]
            print(f"  {link}, rate noise ±{noise:.0%}, RTT jitter 0–{jit * 1000:.0f} ms:", rows)
    print("rate halves at 10 s (own queue, median, ±5 %, 0–5 ms):", [run("cellular median", 0.05, 0.005, s, fall_at=10) for s in range(3)])
    print("base RTT ×3 at 10 s (stale least, median):", [run("cellular median", 0.05, 0.005, s, base_step_at=10) for s in range(3)])
    for link in ("cellular median", "Wi-Fi median"):
        buf = LINKS[link][2]
        for held in (buf, 1.5 * LINKS[link][1]):
            print(f"{link}, a Cubic neighbour holding {held * 1000:.0f} ms of queue from 0 s:",
                  [run(link, 0.05, 0.005, s, neighbour=held) for s in range(3)])
