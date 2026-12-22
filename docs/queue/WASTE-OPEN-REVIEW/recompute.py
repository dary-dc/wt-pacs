#!/usr/bin/env python3
"""Recompute WASTE-OPEN's table from its rows: python3 -I recompute.py ROWS.json INDEX_HTML."""
import gzip, json, sys
rows = json.load(open(sys.argv[1]))
page = open(sys.argv[2], "rb").read()
for r in rows:
    files = r["toFirst"]
    js = [f for f in files if f["path"].endswith(".js") and "/built/" not in f["path"]]
    wasm = [f for f in files if "/built/" in f["path"]]
    other = [f for f in files if f not in js and f not in wasm and f["gzip"]]
    gz = sum(f["gzip"] or 0 for f in files) + len(gzip.compress(page, 6))
    raw = sum(f["bytes"] or 0 for f in files) + len(page)
    print(f'{r["round"]} {r["variant"]}: host to first {len(r["hostToFirst"])} '
          f'(visit-report inside: {"GET /visit-report" in r["hostToFirst"]}), '
          f'raw {raw/1e3:.1f} KB, gz {gz/1e3:.1f} KB (js {sum(f["gzip"] for f in js)/1e3:.1f}, '
          f'built {sum(f["gzip"] for f in wasm)/1e3:.1f}, other {sum(f["gzip"] for f in other)/1e3:.1f}, '
          f'page {len(gzip.compress(page, 6))/1e3:.1f}), '
          f'js ran {sum(f["usedBytes"] or 0 for f in js)/1e3:.1f} of {sum(f["bytes"] for f in js)/1e3:.1f} KB')
