#!/usr/bin/env python3
"""BBR-FILTER-FIX-REVIEW: the rows re-derived without lab/bbr-filter/verdict.py."""
import json, random, statistics as st, sys
from math import comb
LINK = {"LOSS": 2_500_000, "DEEP18": 2_250_000, "JIT": 2_500_000}
rows = [json.loads(l) for l in open(sys.argv[1])]
print(len(rows), "visits; void", sum(r["void"] for r in rows))
blown = lambda r: r["server"]["lost_bytes"] > 1_000_000
def fisher_less(a, n1, b, n2):  # P(X <= a), X ~ hypergeom: a blown of n1 AF, b of n2 others
    K, N = a + b, n1 + n2
    return sum(comb(K, k) * comb(N - K, n1 - k) for k in range(0, a + 1)) / comb(N, n1)
print("\n-- check 1 (AB+AA), est = max over the visit's first trace")
for f in LINK:
    v = [r for r in rows if r["form"] == f and r["label"] in ("AB", "AA")]
    b = [r for r in v if blown(r)]; c = [r for r in v if not blown(r)]
    over = lambda r: r["trace"][0]["estMax"] > 2 * LINK[f]
    print(f, "blown", len(b), "over2x", sum(map(over, b)), "| calm", len(c), "over2x", sum(map(over, c)))
print("\n-- falls (decreases field, and recounted from series)")
for f in LINK:
    for a in ("AB", "AA", "AF"):
        v = [r for r in rows if r["form"] == f and r["label"] == a]
        dec = [r["trace"][0]["decreases"] for r in v]
        ser = [sum(e < p for (_, e), (_, p) in zip(r["trace"][0]["series"][1:], r["trace"][0]["series"])) for r in v]
        print(f, a, "decreases sum", sum(dec), "series-falls sum", sum(ser), "visits with none", sum(d == 0 for d in dec))
print("\n-- firm difference: AF, fill > 1500 ms, no fall")
bad = [r for r in rows if r["label"] == "AF" and r["fillMs"] and r["fillMs"] > 1500 and r["trace"][0]["decreases"] == 0]
print(len(bad), {f: sum(r["form"] == f for r in bad) for f in LINK})
for r in bad:
    s = r["trace"][0]["series"]
    ups = [t for (t, e), (_, p) in zip(s[1:], s) if e > p]
    gaps = [b - a for a, b in zip(ups, ups[1:])]
    print(f'  {r["form"]:6} {r["cell"]:2} r{r["round"]} fill {r["fillMs"]:5.0f} rises {len(ups):2} last rise {ups[-1] if ups else None} '
          f'longest gap {max(gaps) if gaps else None} rtt_us {r["server"]["rtt_us"]} gap/10srtt {(max(gaps) if gaps else 0) / (10 * r["server"]["rtt_us"] / 1000):.2f} est/link {r["trace"][0]["estMax"]/LINK[r["form"]]:.1f}')
print("\n-- wire, per form")
for f in LINK:
    by = {a: [r for r in rows if r["form"] == f and r["label"] == a] for a in ("AB", "AA", "AF")}
    nb = {a: sum(map(blown, v)) for a, v in by.items()}
    p = fisher_less(nb["AF"], 20, nb["AB"] + nb["AA"], 40)
    med = {a: st.median(r["server"]["lost_bytes"] for r in v) / 1e6 for a, v in by.items()}
    tx = {a: st.median(r["server"]["udp_tx_bytes"] for r in v) / 1e6 for a, v in by.items()}
    print(f, "blown", nb, f"one-sided p(AF fewer) {p:.4f}", "lost MB med", {k: round(x, 2) for k, x in med.items()},
          "tx MB med", {k: round(x, 2) for k, x in tx.items()})
print("\n-- time, AF/AB of medians, kept visits, bootstrap 95% (seed 7, 4000)")
rnd = random.Random(7)
for f in LINK:
    for c in ("J1", "J3", "K", "X"):
        for m in ("fillMs", "jumpMs", "refillMs", "exactMs"):
            g = {a: [r[m] for r in rows if r["form"] == f and r["cell"] == c and r["label"] == a and not r["void"] and r.get(m) is not None]
                 for a in ("AB", "AA", "AF")}
            if not g["AB"] or not g["AF"]:
                if any(r.get(m) is not None for r in rows if r["cell"] == c):
                    print(f, c, m, "kept", {a: len(x) for a, x in g.items()}, "no reading")
                continue
            ab, af = st.median(g["AB"]), st.median(g["AF"])
            boots = sorted(st.median(rnd.choices(g["AF"], k=len(g["AF"]))) / st.median(rnd.choices(g["AB"], k=len(g["AB"]))) for _ in range(4000))
            lo, hi = boots[100], boots[3899]
            floor = max(30 / ab, 0.05, abs(st.median(g["AA"]) / ab - 1) if g["AA"] else 0)
            ratio = af / ab
            v = "helps" if ratio < 1 - floor and hi < 1 else "costs" if ratio > 1 + floor and lo > 1 else "tie"
            prov = " (provisional)" if min(len(g["AB"]), len(g["AF"])) < 4 else ""
            print(f"{f:6} {c:2} {m:8} kept {[len(g[a]) for a in ('AB','AA','AF')]} AB {ab:6.0f} AF/AB {ratio:.3f} [{lo:.3f}-{hi:.3f}] floor {floor:.3f} {v}{prov}")
