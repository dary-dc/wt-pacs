"""The review's own count of runs 52228379303 (setup) and 52233365271 (counted) from ticks.log and path.jsonl.
Usage: recount.py <setup host dir> <counted host dir> <lab/viewer-shell/ios dir>"""
import json, statistics, sys
sys.path.insert(0, sys.argv[3])
import slow_sessions as ss  # the windows only: each session's slowest sample pair, as every earlier reading

def rows(path):
    out = {}
    for line in open(path):
        t, v, k = line.split()
        out.setdefault(k, []).append((float(t), float(v)))
    return out

def ov(a, b, x, y):
    return max(0.0, min(b, y) - max(a, x))

def not_asleep(wakes, x, y):
    return 1 - sum(ov(t - l - 50, t - l, x, y) for t, l in wakes) / (y - x)

def pct(v, q):
    v = sorted(v); return v[min(len(v) - 1, int(q * len(v)))]

def ticker(name, w):
    late = [l for _, l in w]
    print(f"  {name}: {len(w)} wakes, median {statistics.median(late):.1f} ms, on time (<5 ms) {sum(l < 5 for l in late)/len(late):.1%},"
          f" not asleep {not_asleep(w, w[0][0], w[-1][0]):.1%}")

S = rows(f"{sys.argv[1]}/ticks.log")
print("setup 52228379303:")
for k in ("reference", "thread", "task"):
    ticker(k, S[k])
print("  qos", S["qos"])

C = rows(f"{sys.argv[2]}/ticks.log")
st = C["stall"]; x0, x1 = C["busy0"][0][0], C["busy0"][-1][0]
cov = sum(ov(t - m, t, x0, x1) for t, m in st) / (x1 - x0)
ms = [m for _, m in st]
print("counted 52233365271:")
print(f"  reference: {len(st)} stalls, median {statistics.median(ms):.1f}, p90 {pct(ms, .9):.0f}, max {max(ms):.0f} ms,"
      f" 10-15 ms {sum(10 <= m < 15 for m in ms)}, covering {cov:.1%} of [{x0:.0f}, {x1:.0f}]")
# stalls are measured between successive clock reads, so they must not overlap; their sum against the span checks the log
print(f"  stalls' sum {sum(ms)/1000:.1f} s of a {(x1-x0)/1000:.1f} s span")
for k in ("thread", "task"):
    ticker(k, C[k])
w = [m for _, m in C["append_row"]]
print(f"  append_row: {len(w)} rows, median {statistics.median(w):.1f}, >=100 ms {sum(m >= 100 for m in w)}, p99 {pct(w, .99):.0f},"
      f" max {max(w):.0f} ms")
busy = {k: v for k, v in C.items() if k.startswith("busy")}
for k, v in sorted(busy.items()):
    print(f"  {k}: busy {sum(m for _, m in v)/(v[-1][0]-v[0][0]):.1%} of the run")
reads = C["busy0"]
iv = [b[0] - a[0] for a, b in zip(reads, reads[1:])]
print(f"  busy reads: {len(reads)}, interval median {statistics.median(iv):.0f} ms, p90 {pct(iv, .9):.0f}, max {max(iv):.0f};"
      f" over 300 ms: {sum(i > 300 for i in iv)}")

def busiest(x, y, spread_since_last):
    best = 0
    for k, v in busy.items():
        s = 0.0
        for (tp, _), (t, m) in zip([(t0 - 250, 0)] + v[:-1], v) if (t0 := v[0][0]) else []:
            start = tp if spread_since_last else t - 250
            s += m * ov(start, t, x, y) / (t - start)
        best = max(best, s / (y - x))
    return best

def windows(path):
    for sid, s in ss.sessions(path, 0).items():
        win = ss.slowest(s)
        if not win:
            continue
        a, b = win[2]["unix_ms"], win[3]["unix_ms"]
        x, y = max(((p["unix_ms"], q["unix_ms"]) for p, q in zip(s, s[1:]) if a <= p["unix_ms"] < b), key=lambda g: g[1] - g[0])
        yield sid, x, y

def call(gap, ref, task):
    if gap - 250 <= 500: return "server on time"
    if ref >= .5: return "runner"
    if ref < .2 and task >= .5: return "runtime"
    if ref < .2 and task < .2: return "sampler"
    return "unsettled"

print("  per slow window (reference stalled | thread, task not asleep | longest write | busiest worker 250 ms spread, since-last spread):")
calls, mut = [], []
for sid, x, y in windows(f"{sys.argv[2]}/path.jsonl"):
    ref = sum(ov(t - m, t, x, y) for t, m in st) / (y - x)
    th, ta = not_asleep(C["thread"], x, y), not_asleep(C["task"], x, y)
    lw = max((ov(t - m, t, x, y) for t, m in C["append_row"]), default=0)
    print(f"   path {sid}: gap {y-x:.0f} ms; ref {ref:.0%} | {th:.0%}, {ta:.0%} | {lw:.0f} ms | {busiest(x, y, False):.0%}, {busiest(x, y, True):.0%}"
          f" -> {call(y-x, ref, ta)}; reference always on time -> {call(y-x, 0, ta)}")
    calls.append(call(y - x, ref, ta)); mut.append(call(y - x, 0, ta))
print("  calls", calls, "| mutated", mut)
