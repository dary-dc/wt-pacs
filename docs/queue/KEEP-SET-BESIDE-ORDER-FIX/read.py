"""Medians (range) per arm and visit: the downloader's counts and busy samples, then first picture and fill, pair by pair."""
import json, statistics as st, sys
from pathlib import Path
R = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "rows")
IDLE = ("|(idle)", "|(program)", "|(root)")
def med(xs): return f"{st.median(xs):g} ({min(xs):g}–{max(xs):g})"
def count(row, fn):
    return sum(c["count"] for c in row["coverage"] if c["file"].endswith("transport/downloader.js") and c["fn"] == fn)
def samples(row):
    d = [s for s in row["samples"] if "downloader.js" in s["url"]]
    busy = sum(s["self"] for s in d if s["fn"] not in IDLE)
    kept = sum(s["inclusive"] for s in d if s["fn"].endswith("downloader.js|serveKept"))
    return busy, kept
def total(row, key):
    return sum(c["count"] for c in row["coverage"] if c["file"].endswith("transport/downloader.js") and c["fn"] == key)
for label in ("cold", "reopen"):
    print(f"## {label}")
    for arm in ("parent", "change"):
        rows = [json.loads(l) for l in open(R / f"count-{arm}.jsonl") if json.loads(l)["label"] == label]
        b = [samples(r) for r in rows]
        print(f"{arm}: n {len(rows)}; serveKept calls {med([count(r,'serveKept') for r in rows])}; owed {med([count(r,'owed') for r in rows])};"
              f" dispatch {med([count(r,'dispatch') for r in rows])}; read {med([count(r,'read') for r in rows])}; arrived {med([count(r,'arrived') for r in rows])};"
              f" busy {med([x for x,_ in b])}; serveKept incl {med([y for _,y in b])}; share % {med([round(100*y/x,1) for x,y in b])}")
t = [json.loads(l) for l in open(R / "time.jsonl")]
for label in ("cold", "reopen"):
    for m in ("firstPictureMs", "fillMs"):
        p = {r["round"]: r[m] for r in t if r["arm"] == "parent" and r["label"] == label}
        c = {r["round"]: r[m] for r in t if r["arm"] == "change" and r["label"] == label}
        slower = sum(c[k] > p[k] for k in p)
        print(f"{label} {m}: parent {med(list(p.values()))}, change {med(list(c.values()))}; change slower in {slower} of {len(p)}; ratio {st.median(c.values())/st.median(p.values()):.3f}")
