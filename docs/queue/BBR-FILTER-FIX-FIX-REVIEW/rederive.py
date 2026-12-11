#!/usr/bin/env python3
"""BBR-FILTER-FIX-FIX-REVIEW: the initial-window arms re-derived from rows-iw-1211.jsonl, written without verdict.py."""
import json, random, re, sys
from math import comb
from statistics import median

rows = [json.loads(l) for l in open(sys.argv[1])]
ok = [r for r in rows if "error" not in r and r["server"].get("ended")]
print(len(rows), "visits,", len(ok), "with an ended session,", sum(r["void"] for r in ok), "void")
W0 = {"AB": 240000, "AA": 240000, "I12": 12000, "I38": 38400}
print("\n# firm: first window in [W0, 2 W0] where the first batch lost nothing")
for a, w in W0.items():
    v = [r["trace"][0] for r in ok if r["label"] == a]
    read = [t["windowFirst"] for t in v if t["lostFirst"] == 0]
    print(a, len(v), "visits", len(read), "read", sum(not (w <= x <= 2 * w) for x in read), "outside", min(read), max(read),
          "| lostFirst>0:", len(v) - len(read))

def hyper(k, n, K, N):
    return comb(K, k) * comb(N - K, n - k) / comb(N, n)

def tails(ka, na, kb, nb):
    K, N = ka + kb, na + nb
    lo = sum(hyper(x, na, K, N) for x in range(max(0, na - (N - K)), ka + 1))
    hi = sum(hyper(x, na, K, N) for x in range(ka, min(K, na) + 1))
    return lo, hi

print("\n# wire: blown = server lost_bytes > 1e6, every ended visit")
for f in ("LOSS", "DEEP18", "JIT"):
    g = {a: [r for r in ok if r["form"] == f and r["label"] == a] for a in W0}
    b = {a: sum(r["server"]["lost_bytes"] > 1e6 for r in v) for a, v in g.items()}
    line = f"{f:6} " + " ".join(f"{a} {b[a]}/{len(g[a])}" for a in W0)
    for a in ("I12", "I38"):
        lo, hi = tails(b[a], len(g[a]), b["AB"] + b["AA"], len(g["AB"]) + len(g["AA"]))
        line += f" | {a} p_fewer {lo:.4f} p_more {hi:.4f}"
    print(line)
    for a, v in g.items():
        ov = [int(re.search(r"server->client sent \d+ lost \d+ overflowed (\d+)", r["udp"][0])[1]) for r in v]
        fl = [r["trace"][0]["firstLossMs"] for r in v if r["trace"][0]["firstLossMs"] is not None]
        print(f"   {a:3} lostMB {median(r['server']['lost_bytes'] for r in v)/1e6:.2f} txMB {median(r['server']['udp_tx_bytes'] for r in v)/1e6:.2f}"
              f" overflow {median(ov):.0f} firstLoss {median(fl) if fl else float('nan'):.0f} (n {len(fl)})")

KEYS = {"J1": ("firstShown", "fillMs", "jumpMs"), "J3": ("firstShown", "fillMs", "jumpMs"),
        "K": ("firstShown", "fillMs", "jumpMs", "refillMs"), "X": ("firstShown", "fillMs", "exactMs")}
rng = random.Random(20261211)

def ci(a, b, n=5000):
    s = sorted(median([rng.choice(a) for _ in a]) / median([rng.choice(b) for _ in b]) for _ in range(n))
    return s[int(.025 * n)], s[int(.975 * n)]

print("\n# time, kept (not void) visits; floor max(30/AB, 5 %, |AA/AB-1|)")
tally = {}
for t in ("I12", "I38"):
    for f in ("LOSS", "DEEP18", "JIT"):
        for c, ks in KEYS.items():
            for k in ks:
                pick = lambda a: [r[k] for r in ok if r["form"] == f and r["cell"] == c and r["label"] == a and not r["void"] and r.get(k) is not None]
                x, ab, aa = pick(t), pick("AB"), pick("AA")
                if not x or not ab:
                    w = "unreadable"; print(t, f, c, k, w, len(x), len(ab)); tally[t, w] = tally.get((t, w), 0) + 1; continue
                r = median(x) / median(ab)
                lo, hi = ci(x, ab)
                fl = max(30 / median(ab), .05, abs(median(aa) / median(ab) - 1) if len(aa) >= 2 else 0)
                w = "helps" if r < 1 - fl and hi < 1 else "costs" if r > 1 + fl and lo > 1 else "tie"
                n = min(len(x), len(ab))
                tag = w + ("/1" if n == 1 else "/prov" if n < 4 else "")
                tally[t, k == "firstShown", w] = tally.get((t, k == "firstShown", w), 0) + 1
                print(f"{t} {f:6} {c:2} {k:10} {r:.3f} [{lo:.3f}-{hi:.3f}] floor {fl:.3f} {tag} ({len(x)},{len(ab)}) AB {median(ab):.0f}")
print()
for k, v in sorted(tally.items(), key=str):
    print(k, v)
