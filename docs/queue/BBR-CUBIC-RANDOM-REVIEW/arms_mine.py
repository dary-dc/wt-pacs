"""Independent re-derivation of BBR-CUBIC-RANDOM step 3 from the raw rows: per form and cell, median fill and second
time per arm, C/R and C/B median ratios with a percentile bootstrap (own seed, 5000 draws), lost MB median/max,
overflowed packets, C's skipped opening events, and the verdict rule's terms."""
import json, sys, re, random, statistics as st
rows = [json.loads(l) for l in open(sys.argv[1])]
bad = [r for r in rows if r.get("error") or not r["server"].get("ended")]
print("visits", len(rows), "errored/unended", len(bad), "void", sum(r["void"] for r in rows))
rows = [r for r in rows if r not in bad]
def fill(r, k_refill=True): return r["refillMs"] if (r["cell"] == "K" and k_refill) else r["fillMs"]
def sec(r): return r["exactMs"] if r["cell"] == "X" else r["jumpMs"]
def ovf(r): return int(re.search(r"server->client sent \d+ lost \d+ overflowed (\d+)", r["udp"][0]).group(1))
def opens(ev):
    rec, o = -1, []
    for e in sorted((x for x in ev if not x["persistent"]), key=lambda x: x["now_ns"]):
        if e["sent_ns"] > rec: rec = e["now_ns"]; o.append(e)
    return o
rnd = random.Random(20261211)
def ci(a, b, n=5000):
    rs = sorted(st.median(rnd.choices(a, k=len(a))) / st.median(rnd.choices(b, k=len(b))) for _ in range(n))
    return st.median(a) / st.median(b), rs[int(.025 * n)], rs[int(.975 * n)]
g = lambda f, c, a: [r for r in rows if (r["form"], r["cell"], r["label"]) == (f, c, a)]
verdict = []
for f in ("LOSS", "DEEP18", "JIT20"):
    for c in ("J1", "J3", "K", "X"):
        B, R, C = g(f, c, "B"), g(f, c, "R"), g(f, c, "C")
        cr = ci([fill(x) for x in C], [fill(x) for x in R]); cb = ci([fill(x) for x in C], [fill(x) for x in B])
        sr = st.median([sec(x) for x in C]) / st.median([sec(x) for x in R]); sb = st.median([sec(x) for x in C]) / st.median([sec(x) for x in B])
        lost = lambda A: (st.median([x["server"]["lost_bytes"] / 1e6 for x in A]), max(x["server"]["lost_bytes"] / 1e6 for x in A))
        sk = [sum(e["window_after"] >= e["window_before"] for e in opens(x["losses"])) for x in C]
        skR = [sum(e["window_after"] >= e["window_before"] for e in opens(x["losses"])) for x in R]
        nC = sum(len(opens(x["losses"])) for x in C)
        kr = ci([fill(x, False) for x in C], [fill(x, False) for x in R]) if c == "K" else None
        print(f"{f:6} {c:2} n={len(B)},{len(R)},{len(C)}  C/R fill {cr[0]:.2f} [{cr[1]:.2f}-{cr[2]:.2f}] sec {sr:.2f} | C/B fill {cb[0]:.2f} [{cb[1]:.2f}-{cb[2]:.2f}] sec {sb:.2f} | lost B {lost(B)[0]:.2f}({lost(B)[1]:.2f}) R {lost(R)[0]:.2f}({lost(R)[1]:.2f}) C {lost(C)[0]:.2f}({lost(C)[1]:.2f}) | ovf med B {st.median(map(ovf,B))} R {st.median(map(ovf,R))} C {st.median(map(ovf,C))} | C skip {sum(sk)}/{nC} visits>0 {sum(s>0 for s in sk)} R skip {sum(skR)}" + (f" | K by fillMs C/R {kr[0]:.2f} [{kr[1]:.2f}-{kr[2]:.2f}]" if kr else ""))
        if f == "LOSS": verdict.append(cr[0] <= .75 and cr[2] < 1 and lost(C)[1] <= 1)
        else: verdict.append(cr[0] <= 1.10 and sr <= 1.10)
print("rule terms all held:", all(verdict), verdict)
