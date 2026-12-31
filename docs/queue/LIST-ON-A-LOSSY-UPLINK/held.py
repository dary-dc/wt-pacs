#!/usr/bin/env python3
"""How long the newest message waits behind a lost older one on one ordered stream (derived, Monte Carlo).
Input: kept rows (field `up`, every page->server message with its time). Model and constants: page.md §1-§2."""
import json, random, statistics as st, sys, collections

PTO_ACK_DELAY = 25.0  # ms, quinn's advertised max_ack_delay, which Chromium adds to its PTO
BASE = {"r40": 40.0, "r150": 150.0, "c725": 26.0}  # link round trip, empty queue
RATE = {"r40": 20000, "r150": 20000, "c725": 103000}  # kbit/s down, lab/want-message/run.mjs
# The browser acks every 10th packet once decimating (quinn's 1452-byte packets); the third ACK after a lost list
# comes 2.5 of those intervals later on average. page.md §1.
ACKED = {k: 2.5 * 10 * 1452 * 8 / r for k, r in RATE.items()}  # ms

def packets(up, since):
    ts = sorted(u[0] for u in up if u[0] >= since)
    out = []
    for t in ts:
        if not out or t - out[-1] >= 1.0: out.append(t)  # messages under 1 ms apart share a packet
    return out

def recovery(busy, srtt, n, acked):
    """ms from a lost send to its resend: busy, three later ACK-only packets acked (packet threshold);
    idle, Chromium's PTO, doubled each time it repeats."""
    if busy: return srtt + acked
    return max(srtt + max(srtt, 1.0) + PTO_ACK_DELAY, 1.5 * srtt) * 2 ** n

def wait_of_last(ts, srtt, busy, acked, lost):
    """Extra ms before the last message is delivered; lost(t) says whether a packet sent at t is lost."""
    done = []
    for t in ts:
        s, n = t, 0
        while lost(s):
            s += recovery(busy, srtt, n, acked); n += 1
        done.append(s)
    return max(done) - ts[-1], done[-1] - ts[-1]  # ordered stream: after every earlier one; a stream of its own: alone

def episodes(rng, p, d, t0, t1):
    out, t = [], t0 - d
    while t < t1:
        t += rng.expovariate(p / d) if p > 0 else 1e18
        out.append((t, t + d))
    return out

def cell(waits, trials):
    hit = [w for w in waits if w > 0.5]
    return f"{len(hit)/trials*100:.2f}%, {st.mean(hit):.0f}" if hit else "0, -"

def run(rows, trials, seed):
    rng = random.Random(seed)
    cells = collections.defaultdict(list)
    for x in rows:
        if x.get("void") or not x.get("up"): continue
        opening = x["cell"] == "JUMP"
        ts = packets(x["up"], x["gesturesAt"] - 1)
        if not ts: continue
        srtt = BASE[x["link"]] if opening else (x.get("path") or {}).get("rtt_us", 0) / 1000 or BASE[x["link"]]
        cells[(x["cell"], x["link"], x["arm"])].append((ts, srtt, not opening, ACKED[x["link"]]))
    models = [("iid", p, 0) for p in (0.001, 0.01, 0.03)] + [("burst", p, d) for p in (0.01, 0.03) for d in (50, 200)]
    print("cell link arm | visits | packets | in last srtt (med) | " + " | ".join(f"{m}{p*100:g}%{'/'+str(d)+'ms' if d else ''} one stream; own stream (P, mean ms)" for m, p, d in models))
    for k in sorted(cells):
        v = cells[k]
        inwin = st.median(sum(1 for t in ts if ts[-1] - t <= srtt + a) for ts, srtt, _, a in v)
        row = [f"{k[0]} {k[1]} {k[2]}", str(len(v)), str(st.median(len(ts) for ts, *_ in v)), f"{inwin:g}"]
        for m, p, d in models:
            waits, own = [], []
            for _ in range(trials):
                ts, srtt, busy, acked = v[rng.randrange(len(v))]
                if m == "iid":
                    w, last_alone = wait_of_last(ts, srtt, busy, acked, lambda t: rng.random() < p)
                else:
                    ep = episodes(rng, p, d, ts[0], ts[-1] + 10 * srtt)
                    done = []
                    for t in ts:
                        s, n = t, 0
                        while (end := next((b for a, b in ep if a <= s < b), None)) is not None:
                            s = end + recovery(busy, srtt, n, acked); n += 1  # in a burst, detection starts at its end
                        done.append(s)
                    w, last_alone = max(done) - ts[-1], done[-1] - ts[-1]
                waits.append(w)
                own.append(last_alone)
            row.append(cell(waits, trials))
            row.append(cell(own, trials))
        print(" | ".join(row))

if __name__ == "__main__":
    trials = int(sys.argv.pop(1)) if sys.argv[1].isdigit() else 20000
    run([json.loads(l) for f in sys.argv[1:] for l in open(f)], trials, 20261231)
