"""A packet-level model of draft-ietf-ccwg-bbr-07's ProbeBW under iid loss p: one flow, a fixed link of B packets' BDP.
inflight_longterm L persists across probes (StartProbeBW_REFILL does not reset it). CRUISE holds min(B, 0.85 L).
REFILL one round, in flight rising to min(L, B); UP rounds rise 0.25 B each, capped at L; L grows 1, 2, 4... packets a
round while it binds (ProbeInflightLongtermUpward). UP ends 3 rounds after it stops binding (full_bw_now); after a cut
probe, as soon as in flight reaches L (precautionary), then REFILL again at once if no cut. Each lost packet sent in
REFILL or UP tests lost > 2 % of the last tx_in_flight packets (HandleLostPacket); a cut sets
L = max(tx_in_flight, 0.7 B) and goes DOWN. Returns the share of the link's rate given up beyond the loss."""
import random

def run(B, p, cruise_rounds, cycles=2000, seed=1):
    r = random.Random(seed); L = float("inf"); prev_high = False; used = 0.0; rounds = 0
    def spend(inflight, k=1):
        nonlocal used, rounds
        used += k * min(inflight, B) / B; rounds += k
    def probe_round(start, end, hist):
        """Packets of one round, tx_in_flight from start to end; returns the tx_in_flight of a cut, or None."""
        n = max(1, int(end))
        for i in range(n):
            tx = start + (end - start) * i / n
            lost = r.random() < p
            hist.append(lost)
            if lost:
                w = int(tx)
                if sum(hist[-w:]) > tx * 0.02:
                    return tx
        return None
    for _ in range(cycles):
        cruise = min(B, 0.85 * L)
        spend(cruise, cruise_rounds)
        while True:
            hist = [r.random() < p for _ in range(int(cruise))]
            top = min(L, B); spend(top)
            probe_round(cruise, top, hist); cut = None
            inflight, unbound, grow, precaution = top, 0, 1, False
            while cut is None:
                nxt = min(L, inflight + 0.25 * B); spend(nxt)
                cut = probe_round(inflight, nxt, hist); inflight = nxt
                if cut is not None: break
                if prev_high and inflight >= L: precaution = True; prev_high = False; break
                if inflight >= L: L += grow; grow *= 2; unbound = 0
                else:
                    unbound += 1
                    if unbound >= 3: prev_high = False; break
            if cut is not None:
                L = max(cut, 0.7 * B); prev_high = True
            cruise = min(B, 0.85 * L); spend(cruise)  # DOWN, one round
            if precaution: continue  # Acceleration: REFILL again at once
            break
    return 1 - used / rounds

for name, B, cruise in (("cellular p50", 230, 62), ("cellular p10", 81, 38), ("Wi-Fi p50", 188, 62)):
    print(name, " ".join(f"{p:.1%}:{run(B, p, cruise):.3f}" for p in (0.001, 0.005, 0.01, 0.015)))
