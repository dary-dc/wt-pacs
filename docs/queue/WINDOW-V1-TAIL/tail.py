"""WINDOW-V1-TAIL: decoded frames a turn needs behind a moving reader (theory; inputs labelled in answer.md)."""
from math import ceil, floor

PACES = (5, 9.4, 25)                       # slices a second: S-A/S-W means, S-Z derived DBT, S4/S1 bursts
DEVICES = {                                # L: one decode's latency (s); N decoders; R = N / L at most
    "phone": dict(L=0.134, N=3),           # M: 133-135 ms a dbts_b1 view frame, one phone
    "desktop": dict(L=0.097, N=3),         # M: 97 ms WebCodecs, one cloud host at 1x (the only desktop-class figure)
}
SLOTS = {"idle": 0, "one in flight": 1, "today (perDecoder 2)": 2}   # T: delta = k * L before a decoder is free
G8 = 8 * 1.06                              # M: a G 8 frame costs ~6 % more than G 1 on WebCodecs; a group's chain
B_MAX = 13.63 / 8.52                       # A: decode time scales with pixels, dbts_b_max over dbts_b1

def tail_g1(v, L, k):
    return ceil(v * L * (1 + k) - 1e-9)

def tail_g8(v, L, k):
    return ceil(v * (G8 * L + k * L) - 1e-9)

def wait_g1(v, L, k, H):
    return max(0.0, L * (1 + k) - H / v)

print("rate R = N/L (frames/s): " + ", ".join(f"{d} {p['N'] / p['L']:.1f}" for d, p in DEVICES.items()))
for series, scale, W in (("dbts_b1", 1, 15), ("dbts_b_max", B_MAX, 9)):
    print(f"\n== {series}: W {W}; 0.3 share {ceil(0.3 * W)}, centred {floor((W - 1) / 2)}")
    for dev, p in DEVICES.items():
        L = p["L"] * scale
        R = p["N"] / L
        for slot, k in SLOTS.items():
            g1 = [tail_g1(v, L, k) for v in PACES]
            g8 = [tail_g8(v, L, k) for v in PACES]
            w5 = [round(wait_g1(v, L, k, ceil(0.3 * W)) * 1000) for v in PACES]
            print(f"{dev:8} L {L * 1000:4.0f} ms R {R:4.1f}  {slot:22} G1 tail {g1}  G8 tail {g8} frames "
                  f"({[ceil(h / 8) for h in g8]} groups)  wait at 0.3W: {w5} ms")
        held = [v for v in PACES if v > R]
        if held:
            print(f"{'':8} paces above R ({held}): held at R under O1 (d); no tail covers a long leg past R")

print("\n== ahead from the wire, a link that keeps up: frames = ceil(v * (RTT + 8b/G + L)), dbts_b1 view b 0.464 MB")
for link, G, rtt in (("CLEAN 90", 90, 0.002), ("LTE 50", 50, 0.038)):
    for dev, p in DEVICES.items():
        lead = rtt + 8 * 0.464 / G + p["L"]
        print(f"{link:8} {dev:8} lead {lead * 1000:.0f} ms: ahead {[ceil(v * lead) for v in PACES]}")

print("\n== a link that does not keep up: each frame moved from ahead to tail shortens a burst after a rest by 1/(v - mu)")
for link, mu in (("LTE 22", 5.9), ("LOSS 20", 5.4)):
    print(f"{link:8} mu {mu}: " + ", ".join(f"v {v}: {1 / (v - mu):.2f} s" for v in PACES if v > mu))
