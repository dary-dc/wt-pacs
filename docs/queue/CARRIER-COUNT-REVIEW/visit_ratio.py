"""Ranges per arm on LOSS, blown (lost >= 1 MB) and calm: lost over the visit's own frame bytes, wire over frame bytes."""
import json, sys
from collections import defaultdict
g = defaultdict(list)
for path, arms in (("levers", {"AB", "PB", "A", "P"}), ("adopt", {"A"})):
    for line in open(f"{sys.argv[1]}/{path}.jsonl"):
        r = json.loads(line); s = r.get("server") or {}
        if r.get("form") != "LOSS" or "lost_bytes" not in s or r.get("label") not in arms or not s.get("bytes"): continue
        k = (path, r["label"], "blown" if s["lost_bytes"] >= 1e6 else "calm")
        g[k].append((s["lost_bytes"], s["lost_bytes"] / s["bytes"], s["udp_tx_bytes"] / s["bytes"], s["bytes"]))
for k, v in sorted(g.items()):
    lo = lambda i: min(x[i] for x in v); hi = lambda i: max(x[i] for x in v)
    print(*k, len(v), f"lost {lo(0)/1e6:.2f}-{hi(0)/1e6:.2f} MB  lost/own {lo(1):.3f}-{hi(1):.3f}  wire/own {lo(2):.2f}-{hi(2):.2f}  own {lo(3)/1e6:.2f}-{hi(3)/1e6:.2f} MB")
