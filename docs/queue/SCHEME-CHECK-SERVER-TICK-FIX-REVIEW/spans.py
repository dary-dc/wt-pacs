"""Outside-sleep spans of the thread: count over 100 ms, the longest, each unsettled gap's sum, the task inside the 8 longest,
and the new share over 3 s spans outside the slow windows. usage: spans.py <run>/host <libdir>"""
import sys, statistics
host, lib = sys.argv[1:3]; sys.path.insert(0, lib)
import slow_sessions as ss
rows = {"thread": [], "task": []}
for l in open(f"{host}/ticks.log"):
    f = l.split()
    if len(f) == 3 and f[2] in rows: rows[f[2]].append((int(f[0]), float(f[1])))
thr, task = rows["thread"], rows["task"]
sp = [(p, t - late - 50) for (p, _), (t, late) in zip(thr, thr[1:])]
d = [b - a for a, b in sp]
print("median", statistics.median(d), "over100", sum(x > 100 for x in d), "max", max(d))
wins = {}
for sid, s in ss.sessions(f"{host}/path.jsonl", 0).items():
    w = ss.slowest(s)
    if not w: continue
    a, b = w[2]["unix_ms"], w[3]["unix_ms"]
    x, y = max(((r["unix_ms"], q["unix_ms"]) for r, q in zip(s, s[1:]) if a <= r["unix_ms"] < b), key=lambda g: g[1] - g[0])
    wins[sid] = (a, b, x, y)
    o = sum(max(0, min(B, y) - max(A, x)) for A, B in sp)
    print(f"path {sid}: outside-sleep ms in gap {o:.0f}")
top = sorted(sp, key=lambda s: s[0] - s[1])[:8]
for a, b in top:
    inside = [(t, l) for t, l in task if a < t < b]
    print(f"span {b - a:.0f} ms at {a}: task wakes inside {len(inside)}, max late {max((l for _, l in inside), default=0):.0f}")
# new share on 3 s spans outside any window
def share(x, y):
    m = 0
    for (p, _), (t, late) in zip(thr, thr[1:]):
        for A, B in ((p, t - late - 50), (t - late, t)):
            m += max(0, min(B, y) - max(A, x))
    return m / (y - x)
lo, hi = thr[0][0], thr[-1][0]
out = []
for x in range(lo, hi - 3000, 3000):
    if any(not (x + 3000 <= a or x >= b) for a, b, _, _ in wins.values()): continue
    out.append(share(x, x + 3000))
print(f"outside windows: {len(out)} spans, median {statistics.median(out):.0%}, >=50% {sum(v >= .5 for v in out)}, >=80% {sum(v >= .8 for v in out)}, >=87% {sum(v >= .87 for v in out)}")
