#!/usr/bin/env python3
"""Re-derive TCP-IDLE-CHECK's reading from its rule alone: rederive.py ROWS LOG."""
import json, random, statistics as st, sys

rows_path, log_path = sys.argv[1], sys.argv[2]
MARGIN = 5000

switches, reads = [], {}
for line in open(log_path):
    at, k, v, values = line.strip().split(",", 3)
    if not at.isdigit() or k == "end":
        if k == "end" and at.isdigit():
            switches.append((int(at), "end", v, True))
        continue
    ok = all(p.split("=")[1] == v for p in values.split())
    if k.endswith("-read"):
        reads[k[:-5]] = ok
    else:
        switches.append((int(at), k, v, ok))
blocks = []
for (t, k, v, ok), (t_next, *_ ) in zip(switches, switches[1:]):
    if k == "end":
        continue
    keep = ok and reads.get(k, False)
    blocks.append((k, v, t, t_next, keep))
for b in blocks:
    print("block %s set %s %d..%d %.1f s %s" % (b[0], b[1], b[2], b[3], (b[3] - b[2]) / 1e3, "kept" if b[4] else "dropped"))

checks = {}
for line in open(rows_path):
    if line.startswith("h3 {"):
        c = json.loads(line[3:])
        checks.setdefault(c["round"], {})[c["arm"]] = c
setting, dropped = {}, []
for r, arms in sorted(checks.items()):
    t0 = min(c["t0"] for c in arms.values()); t1 = max(c["t1"] for c in arms.values())
    home = [b for b in blocks if b[4] and b[2] + MARGIN <= t0 and t1 <= b[3] - MARGIN]
    if r == 0 or not home or len(arms) != 4:
        dropped.append(r)
    else:
        setting[r] = home[0][1]
print("kept at 0:", sorted(r for r, v in setting.items() if v == "0"))
print("kept at 1:", sorted(r for r, v in setting.items() if v == "1"))
print("dropped:", dropped)

def ratios(x, c, v):
    return [checks[r][x][c]["ms"] / checks[r]["W"][c]["ms"] for r, s in setting.items() if s == v]

def boot(f, groups, n=10000, seed=1):
    rng = random.Random(seed); out = []
    for _ in range(n):
        out.append(f(*[[g[rng.randrange(len(g))] for _ in g] for g in groups]))
    out.sort()
    return out[int(0.025 * n)], out[int(0.975 * n) - 1]

E = lambda a, b: st.median(a) / st.median(b) - 1
for c in ("C2r", "C2a", "C2a5"):
    p0, p1 = ratios("WW", c, "0"), ratios("WW", c, "1")
    lo, hi = boot(E, [p0, p1])
    m = max(0.02, abs(lo), abs(hi))
    print(f"\n{c}: WW E {E(p0, p1):+.1%} [{lo:+.1%}, {hi:+.1%}]  m {m:.1%}")
    for x in ("WS", "H2"):
        a, b = ratios(x, c, "0"), ratios(x, c, "1")
        lo, hi = boot(E, [a, b])
        verdict = "lower" if hi < -m else "higher" if lo > m else "no change" if -m <= lo and hi <= m else "not decided"
        print(f"  {x}: E {E(a, b):+.1%} [{lo:+.1%}, {hi:+.1%}] -> {verdict}  (n0 {len(a)}, n1 {len(b)})")
        for v, rs in (("0", a), ("1", b)):
            l2, h2 = boot(lambda g: st.median(g) - 1, [rs])
            print(f"     {x}/W at {v}: {st.median(rs) - 1:+.1%} [{l2:+.1%}, {h2:+.1%}]")
    for v, rs in (("0", p0), ("1", p1)):
        l2, h2 = boot(lambda g: st.median(g) - 1, [rs])
        print(f"     WW/W at {v}: {st.median(rs) - 1:+.1%} [{l2:+.1%}, {h2:+.1%}]")
