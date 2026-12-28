import sys
rows = [(int(u), float(L), k) for u, L, k in (l.split() for l in open(sys.argv[1] + "/ticks.log"))]
th = [(t, L) for t, L, k in rows if k == "thread"]; tk = [(t, L) for t, L, k in rows if k == "task"]
un = sorted(((t - L - 50) - p, p, t - L - 50) for (p, _), (t, L) in zip(th, th[1:]))[::-1][:8]
for d, s, e in un:
    inside = [(t, L) for t, L in tk if s < t < e]
    print("thread outside its sleep %5d ms at %d: task wakes inside %d, their max lateness %s" % (d, s, len(inside), max((L for _, L in inside), default="-")))
