#!/usr/bin/env python3
"""Round-by-round fluid model of the capped cubic-restart with a drain round (cubic-on-a-deep-queue.md §1). Theory."""
import math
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


# The shared queue with the flows' own start (§7): two Cubics' windows in one tail-drop FIFO, a drop at overflow
# landing on a flow with its share of the in-flight; `rule` is cubic, built (§1), A (no cap until a read passes),
# B (the drain sized from the last round's rate) or AB.
class Cubic:
    def __init__(self):
        self.w, self.ssthresh, self.wmax, self.k, self.epoch, self.last_cut = 10 * MTU, math.inf, 0.0, 0.0, 0.0, -1.0

    def grow(self, acked, now):
        if self.w < self.ssthresh:
            self.w += acked
            return
        target = 0.4 * MTU * (now - self.epoch - self.k) ** 3 + self.wmax
        self.w += max(target - self.w, MTU / 100) * acked / self.w

    def cut(self, now, rtt):
        if now - self.last_cut < rtt:
            return
        self.wmax, self.last_cut, self.epoch = self.w, now, now
        self.w = self.ssthresh = max(0.7 * self.w, 2 * MTU)
        self.k = (self.wmax * 0.3 / (0.4 * MTU)) ** (1 / 3)


def shared(rule, seed=0, rate_bps=5e6, base=0.056, buf_s=0.96, g=2.0, seconds=30.0, dt=0.001):
    rnd = random.Random(seed)
    c, buf = rate_bps / 8, rate_bps / 8 * buf_s
    ours, theirs = Cubic(), Cubic()
    mode = "free" if rule == "cubic" else ("pending" if "A" in rule else "hold")
    samples, least, last_sample = [], base, None
    round_start, round_len, round_bytes, round_least = 0.0, base, 0.0, math.inf
    since, phase, let_go, t, got, total = 0.0, 0, None, 0.0, 0.0, 0.0
    while t < seconds:
        top = max(samples[-FILTER:]) if samples else None
        size = last_sample if ("B" in rule and phase == 1) else top
        if mode == "free" or top is None or (mode == "pending" and not phase):
            w0 = ours.w
        elif phase:
            w0 = min(ours.w, max(size * least, 4 * MTU))
        else:
            w0 = min(ours.w, max(g * top * least, 4 * MTU))
        capped = w0 < ours.w
        inflight = w0 + theirs.w
        q = min(max(0.0, inflight - c * base), buf)
        rtt = base + q / c
        if inflight - c * base > buf:
            if rnd.random() < w0 / inflight:
                ours.cut(t, rtt)
            else:
                theirs.cut(t, rtt)
        share0 = w0 / inflight if q > 0 else None
        d0 = c * dt * share0 if share0 is not None else w0 / rtt * dt
        d1 = c * dt * (1 - share0) if share0 is not None else theirs.w / rtt * dt
        theirs.grow(d1, t)
        if not capped:
            ours.grow(d0, t)
        least, round_least = min(least, rtt), min(round_least, rtt)
        round_bytes += d0
        if t >= 2.0:
            got, total = got + d0, total + d0 + d1
        t += dt
        if t - round_start < round_len:
            continue
        sample = round_bytes / (t - round_start)
        samples.append(sample)
        last_sample = sample
        read = round_least
        round_start, round_len, round_bytes, round_least = t, rtt, 0.0, math.inf
        if mode == "free":
            continue
        if phase == 0:
            since += round_len
            if since >= PROBE_EVERY or rtt > (g + 1) * least:
                phase, since = 1, 0.0
        elif phase == 1:
            phase = 2
        elif read <= PASS * least:
            phase, mode = 0, "hold"
        elif phase == 2:
            phase, samples = 3, [sample]
        else:
            mode, phase, let_go = "free", 0, t
    return {"share %": round(100 * got / total, 1), "let go at s": let_go and round(let_go, 2)}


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
    print("a Cubic neighbour from the same start, 5 Mbit/s, 56 ms, 500 · 20 packets (share of the line after 2 s, let-go):")
    for rule in ("cubic", "built", "A", "B", "AB"):
        for buf_s in (0.96, 20 * MTU * 8 / 5e6):
            rows = [shared(rule, seed, buf_s=buf_s) for seed in range(6)]
            print(f"  {rule}, {buf_s * 1000:.0f} ms:", [r["share %"] for r in rows], [r["let go at s"] for r in rows])
