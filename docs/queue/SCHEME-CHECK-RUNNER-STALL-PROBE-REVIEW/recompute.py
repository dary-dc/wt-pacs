import json, sys, statistics as st, collections
sys.path.insert(0, sys.argv[2]); import slow_sessions as ss
H = sys.argv[1]
P = [(int(a), float(b)) for a, b in (l.split() for l in open(H + "/probe.log") if len(l.split()) == 2)]
# probe: intervals [due, wake] in wall ms
iv = [(t - late, t, late) for t, late in P]
print("wakes", len(P), "span s", (P[-1][0] - P[0][0]) / 1000, "per s", len(P) / ((P[-1][0] - P[0][0]) / 1000))
L = sorted(l for _, l in P); print("late median", st.median(L), "p90", L[int(.9 * len(L))], "max", L[-1])
def past_due(x, y): return sum(max(0, min(b, y) - max(a, x)) for a, b, _ in iv)
print("past due share of run", past_due(P[0][0], P[-1][0]) / (P[-1][0] - P[0][0]))
by = collections.defaultdict(list)
for l in open(H + "/path.jsonl"):
    r = json.loads(l); by[r["session_id"]].append(r)
wins = []
for sid in sorted(by):
    s = sorted(by[sid], key=lambda r: r["t_ms"]); w = ss.slowest(s)
    if not w: continue
    a, b = w[2]["unix_ms"], w[3]["unix_ms"]; wins.append((a, b))
    gaps = [(q["unix_ms"] - p["unix_ms"], p["unix_ms"], q["unix_ms"]) for p, q in zip(s, s[1:]) if a <= p["unix_ms"] < b]
    g, x, y = max(gaps)
    # probe: any interval [due,wake] overlapping [a-250, b]
    pl = max((late for d, t, late in iv if d <= b and t >= a - 250), default=None)
    # alt: probe longest lateness overlapping the server's own longest gap
    pg = max((late for d, t, late in iv if d < y and t > x), default=None)
    sl = g - 250
    rule = "server on time" if sl <= 250 else "server" if (pl <= 100 or sl > pl + 500) else "runner" if pl > 500 else "unsettled"
    rule_g = "server" if (pg <= 100 or sl > pg + 500) else "runner" if pg > 500 else "unsettled"
    print(f"path {sid} gap {g} late {sl} probe {pl:.0f} {rule} | over the gap: probe max {pg:.0f} {rule_g}, past due {past_due(x, y) / g:.0%}")
# server sample gaps outside windows
og = []
for sid in by:
    s = sorted(by[sid], key=lambda r: r["t_ms"])
    og += [q["unix_ms"] - p["unix_ms"] for p, q in zip(s, s[1:]) if not any(a <= p["unix_ms"] < b for a, b in wins)]
og.sort(); print("server gaps outside windows n", len(og), "median", st.median(og), "p90", og[int(.9 * len(og))])
