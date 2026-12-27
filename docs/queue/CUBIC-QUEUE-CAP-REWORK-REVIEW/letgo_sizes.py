#!/usr/bin/env python3
"""The two reads before each let-go: the drain's size against the receiver's 10 packets, and the read under or over 1.45 x the least."""
import collections, json, re, sys
P = re.compile(r'(\w+)=("[^"]*"|[^ ]+)')
for link in ("K1", "R1D", "R2I", "WIFI-HELD"):
    kinds, causes = collections.Counter(), collections.Counter()
    for f in sys.argv[1:]:
        for line in open(f):
            r = json.loads(line)
            if (r.get("link") or r["cell"]) != link:
                continue
            ds = [d for d in ({k: v.strip('"') for k, v in P.findall(x)} for x in r["drain"]) if "read_least_ms" in d]
            for i, d in enumerate(ds):
                if d["verdict"] != "let-go":
                    continue
                pair = []
                for e in ds[i - 1:i + 1]:
                    least = float(e["least_ms"])
                    packets = float(e["rate_mbit_s"]) * 1e6 / 8 * least / 1e3 / 1452
                    pair.append(("<10" if packets < 10 else ">=10") + ("o" if float(e["read_least_ms"]) / least <= 1.45 else "Q"))
                kinds[" ".join(pair)] += 1
                causes[d["cause"]] += 1
    print(link, dict(kinds), dict(causes))
