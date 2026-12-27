"""Recomputes the first-flight q10/q32 reads from the rows, independent of lab/release-whole/summary.py.
Usage: python3 recompute.py ROWS.jsonl ..."""
import json, statistics, sys

ARMS = ["iw12k", "iw38k", "iw240k", "bbr"]
PAIRS = [("iw38k", "iw12k"), ("iw240k", "iw12k"), ("bbr", "iw12k"), ("iw240k", "bbr")]
READS = {"firstMs": lambda r: r.get("firstMs"), "jumpMs": lambda r: r.get("jumpMs"), "askMs": lambda r: r.get("askMs"),
         "fill": lambda r: r["end"].get("fill"), "received": lambda r: r["end"].get("received"),
         "overflowed": lambda r: r["s2c"][2], "sentPerNeeded": lambda r: r.get("sentPerNeeded")}

def judge(read, d, base):
    """True when `d` (a worse-is-positive difference) passes the protocol's loss bar."""
    if read == "sentPerNeeded": return d > 0.05
    if read == "overflowed": return d > 0.05 * base  # base: the baseline visit's delivered packets
    return d > 50 and d > 0.10 * base

for f in sys.argv[1:]:
    rows = [json.loads(l) for l in open(f)]
    print(f"## {f}: {len(rows)} rows, {sum(r['void'] for r in rows)} void, queue {sorted({r['queue'] for r in rows})}")
    for cell in sorted({r["cell"] for r in rows}):
        by = {(r["arm"], r["round"]): r for r in rows if r["cell"] == cell and not r["void"]}
        for read, get in READS.items():
            vals = {a: [get(by[a, k]) for k in range(5) if (a, k) in by] for a in ARMS}
            if all(v is None for vs in vals.values() for v in vs): continue
            med = {a: (statistics.median([v for v in vs if v is not None]) if any(v is not None for v in vs) else None) for a, vs in vals.items()}
            cols = [f"{a}={med[a]:.4g}" if med[a] is not None else f"{a}=none({sum(v is None for v in vals[a])})" for a in ARMS]
            pairs = []
            for x, y in PAIRS:
                sign = -1 if read == "received" else 1
                ds = [(sign * (get(by[x, k]) - get(by[y, k])), get(by[y, k])) for k in range(5)
                      if (x, k) in by and (y, k) in by and get(by[x, k]) is not None and get(by[y, k]) is not None]
                if not ds: continue
                m = statistics.median(d for d, _ in ds); base = statistics.median(b for _, b in ds)
                if read == "overflowed": base = statistics.median(by[y, k]["s2c"][0] for k in range(5) if (y, k) in by)
                worse = sum(d > 0 for d, _ in ds)
                loss = "LOSS" if read != "received" and judge(read, m, base) and worse >= 4 else ""
                pairs.append(f"{x}-{y} {m:+.4g} ({worse}/{len(ds)} worse){' ' + loss if loss else ''}")
            print(f"{cell:7} {read:13} " + " ".join(cols) + " | " + "; ".join(pairs))
        bad = [(r["arm"], r["round"], r["end"]) for r in by.values() if r["end"]["inexact"] or r["end"]["errors"] or not r["firstShown"]]
        print(f"{cell:7} not exact / errors / never shown: {bad or 'none'}")
