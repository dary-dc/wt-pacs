import sys, json, statistics, collections
sys.path.insert(0, sys.argv[2]); import slow_sessions as ss
host = sys.argv[1]
T = collections.defaultdict(list)
for l in open(f"{host}/ticks.log"):
    u, late, k = l.split(); T[k].append((int(u), float(late)))
def union_past_due(w, x, y):
    iv = sorted((max(t - L, x), min(t, y)) for t, L in w if t > x and t - L < y)
    tot, cur = 0, None
    for s, e in iv:
        if cur and s <= cur[1]: cur[1] = max(cur[1], e)
        else:
            if cur: tot += cur[1] - cur[0]
            cur = [s, e]
    if cur: tot += cur[1] - cur[0]
    return tot
S = collections.defaultdict(list)
for l in open(f"{host}/path.jsonl"):
    r = json.loads(l); S[r["session_id"]].append(r)
for sid in sorted(S):
    s = sorted(S[sid], key=lambda r: r["t_ms"]); w = ss.slowest(s)
    if not w: continue
    a, b = w[2]["unix_ms"], w[3]["unix_ms"]
    gaps = [(s[i+1]["unix_ms"] - s[i]["unix_ms"], s[i]["unix_ms"], s[i+1]["unix_ms"]) for i in range(len(s)-1) if a <= s[i]["unix_ms"] < b]
    g, x, y = max(gaps)
    print(sid, g, {k: round(union_past_due(v, x, y) / g, 3) for k, v in T.items()},
          {k: max((L for t, L in v if x < t <= y + 11000), default=0) for k, v in T.items()})
for k, v in T.items():
    L = sorted(l for _, l in v); n = len(L)
    span = (v[-1][0] - v[0][0]) / 1000
    print(k, n, round(span), round(n / span, 2), "median", statistics.median(L), "p90", L[int(0.9 * n)], "under5", round(sum(l < 5 for l in L) / n, 4),
          "pastdue", round(union_past_due(v, v[0][0], v[-1][0]) / (span * 1000), 3), "max", max(v, key=lambda r: r[1]))
wins = []
for sid in S:
    s = sorted(S[sid], key=lambda r: r["t_ms"]); w = ss.slowest(s)
    if w: wins.append((w[2]["unix_ms"], w[3]["unix_ms"]))
t0, t1 = T["thread"][0][0], T["thread"][-1][0]
spans = [(x, x + 3000) for x in range(t0, t1 - 3000, 3000) if not any(x < b and x + 3000 > a for a, b in wins)]
print("spans", len(spans), {k: round(statistics.median(union_past_due(v, x, y) / 3000 for x, y in spans), 3) for k, v in T.items()})
