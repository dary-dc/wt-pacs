import sys, collections
sys.path.insert(0, sys.argv[2]); import slow_sessions as ss, json
host = sys.argv[1]
th = [(int(u), float(L)) for u, L, k in (l.split() for l in open(f"{host}/ticks.log")) if k == "thread"]
un = [(t, t - p - 50 - L) for (p, _), (t, L) in zip(th, th[1:])]
v = sorted(x for _, x in un); n = len(v)
print("thread: wake gap less 50 ms less its lateness: median %.1f p99 %.1f max %.1f, over 100 ms: %d" % (v[n//2], v[int(.99*n)], v[-1], sum(x > 100 for x in v)))
S = collections.defaultdict(list)
for l in open(f"{host}/path.jsonl"):
    r = json.loads(l); S[r["session_id"]].append(r)
for sid in sorted(S):
    s = sorted(S[sid], key=lambda r: r["t_ms"]); w = ss.slowest(s)
    if not w: continue
    a, b = w[2]["unix_ms"], w[3]["unix_ms"]
    g, x, y = max((s[i+1]["unix_ms"] - s[i]["unix_ms"], s[i]["unix_ms"], s[i+1]["unix_ms"]) for i in range(len(s)-1) if a <= s[i]["unix_ms"] < b)
    print(sid, g, "unaccounted ms in gap:", round(sum(max(0, x2) for t, x2 in un if x < t <= y)), "longest:", round(max((x2 for t, x2 in un if x < t <= y), default=0)))
def busy(x, y):
    iv = []
    for (p, _), (t, L) in zip(th, th[1:]):
        iv += [(p, t - L - 50), (t - L, t)]
    iv = sorted((max(s, x), min(e, y)) for s, e in iv if e > x and s < y and e > s)
    tot, cur = 0, None
    for s, e in iv:
        if cur and s <= cur[1]: cur[1] = max(cur[1], e)
        else:
            if cur: tot += cur[1] - cur[0]
            cur = [s, e]
    return tot + (cur[1] - cur[0] if cur else 0)
print("thread not in its sleep, whole run: %.3f" % (busy(th[0][0], th[-1][0]) / (th[-1][0] - th[0][0])))
for sid in sorted(S):
    s = sorted(S[sid], key=lambda r: r["t_ms"]); w = ss.slowest(s)
    if not w: continue
    a, b = w[2]["unix_ms"], w[3]["unix_ms"]
    g, x, y = max((s[i+1]["unix_ms"] - s[i]["unix_ms"], s[i]["unix_ms"], s[i+1]["unix_ms"]) for i in range(len(s)-1) if a <= s[i]["unix_ms"] < b)
    print(sid, "thread past due or outside its sleep: %.0f%%" % (100 * busy(x, y) / g))
