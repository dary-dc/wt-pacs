"""Independent recheck of the thread ticker's share past due or outside its sleep: a 1 ms bitmap, not interval union.
usage: recheck.py <run>/host <dir of slow_sessions.py> [mutant]"""
import json, sys
host, libdir = sys.argv[1], sys.argv[2]
mut = sys.argv[3] if len(sys.argv) > 3 else ""
sys.path.insert(0, libdir)
import slow_sessions as ss
thr = []
for line in open(f"{host}/ticks.log"):
    f = line.split()
    if len(f) == 3 and f[2] == "thread":
        thr.append((int(f[0]), float(f[1])))
if mut == "on-time":
    thr = [(t, 0.0) for t, _ in thr]
lo, hi = thr[0][0], thr[-1][0]
bits = bytearray(hi - lo + 1)
for (p, _), (t, late) in zip(thr, thr[1:]):
    sleep_start = t - late - 50
    for ms in range(p, t):
        if mut == "past-due-only":
            if ms >= t - late: bits[ms - lo] = 1
        elif not (sleep_start <= ms < t - late):
            bits[ms - lo] = 1
def share(x, y):
    x0, y0 = max(x, lo), min(y, hi)
    return sum(bits[x0 - lo:y0 - lo]) / (y - x)
for sid, s in ss.sessions(f"{host}/path.jsonl", 0).items():
    w = ss.slowest(s)
    if not w: continue
    a, b = w[2]["unix_ms"], w[3]["unix_ms"]
    gaps = [(r["unix_ms"], q["unix_ms"]) for r, q in zip(s, s[1:]) if a <= r["unix_ms"] < b]
    x, y = max(gaps, key=lambda g: g[1] - g[0])
    print(f"path {sid}: gap {y - x} ms, thread past due or outside its sleep {share(x, y):.1%}")
print(f"run: {sum(bits) / (hi - lo):.1%} of {(hi - lo) / 1000:.0f} s, {len(thr)} wakes")
