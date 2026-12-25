"""SERVER T1 recomputed from lab/ranked-adopt/rows.jsonl at 9c7399ff8: per form and cell, A (bbr, ranked) / P (cubic-restart, shared) medians of
the reader's times, and each arm's bytes sent and lost (medians, MB), void left out; the LOSS visits that lost over 1 MB.
    python3 t1.py <release-v0 tree>"""
import json, statistics as st, sys
rows = [json.loads(l) for l in open(sys.argv[1] + "/lab/ranked-adopt/rows.jsonl") if l.strip()]
print("visits", len(rows), "void", sum(1 for r in rows if r.get("void")), "error", sum(1 for r in rows if r.get("error")))
good = [r for r in rows if not r.get("void") and not r.get("error")]
med = lambda xs: st.median(xs) if xs else float("nan")
for form in ("CLEAN", "LTE", "LOSS", "DEEP103", "DEEP18"):
    for cell in ("J1", "J3", "K", "X"):
        g = {lab: [r for r in good if r["form"] == form and r["cell"] == cell and r["label"] == lab] for lab in ("P", "AA", "A")}
        out = []
        for key in ("jumpMs", "fillMs", "xMs"):
            p, a = med([r[key] for r in g["P"] if r.get(key)]), med([r[key] for r in g["A"] if r.get(key)])
            if p == p and a == a: out.append(f"{key} A/P {a / p:.2f}")
        mb = lambda lab, k: med([r["server"][k] / 1e6 for r in g[lab]])
        out.append("sent P %.1f A %.1f, lost P %.2f A %.2f MB; n P %d A %d" % (mb("P", "udp_tx_bytes"), mb("A", "udp_tx_bytes"), mb("P", "lost_bytes"), mb("A", "lost_bytes"), len(g["P"]), len(g["A"])))
        print(form, cell, "; ".join(out))
big = [(r["cell"], r["label"], round(r["server"]["lost_bytes"] / 1e6, 1)) for r in good if r["form"] == "LOSS" and r["server"]["lost_bytes"] > 1e6]
print("LOSS visits losing > 1 MB:", len(big), sorted(big))
