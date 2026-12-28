"""Slow windows against the runner's ps sampler (a `sleep 1` loop, independent of the server): its gaps over 8 s."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slow_sessions as ss
host = sys.argv[1]
ts = [int(l.split()[0]) for l in open(f"{host}/cpu.log") if " total " in l]
gaps = [(a, b) for a, b in zip(ts, ts[1:])]
d = sorted(b - a for a, b in gaps)
print(f"ps samples {len(ts)}, gaps median {d[len(d)//2]} s, over 8 s: {sum(1 for x in d if x > 8)}, time in them {sum(x for x in d if x > 8)} of {ts[-1]-ts[0]} s")
hit = 0
for sid, s in ss.sessions(f"{host}/path.jsonl", 0).items():
    w = ss.slowest(s)
    if not w:
        continue
    a, b = w[2]["unix_ms"] / 1000, w[3]["unix_ms"] / 1000
    cover = max((min(b, y) - max(a, x) for x, y in gaps if y - x > 8), default=0)
    g = max((y - x for x, y in gaps if x <= b and y >= a), default=0)
    hit += cover > 0
    print(f"path {sid}: window {a:.1f}..{b:.1f}; longest ps gap overlapping {g} s, overlap with a gap over 8 s {max(cover, 0):.1f} s")
print("windows overlapping a ps gap over 8 s:", hit)
big = [(x, y) for x, y in gaps if y - x > 8]
ps_ = []
for sid, s in ss.sessions(f"{host}/path.jsonl", 0).items():
    w = ss.slowest(s)
    if not w:
        continue
    L = w[0] / 1000
    pos = [ts[0] + k * 0.5 for k in range(int((ts[-1] - ts[0] - L) / 0.5))]
    ps_.append(sum(1 for t in pos if any(min(t + L, y) - max(t, x) > 0 for x, y in big)) / len(pos))
dist = [1.0]
for p in ps_:
    dist = [a * (1 - p) + b * p for a, b in zip(dist + [0], [0] + dist)]
print(f"chance per window {min(ps_):.2f} to {max(ps_):.2f}, expected {sum(ps_):.1f}, P(at least {hit}) {sum(dist[hit:]):.4f}")
