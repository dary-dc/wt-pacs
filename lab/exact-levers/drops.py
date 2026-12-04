"""The relay's drops while each exact frame was on the wire, from its ask to its last byte: lab/exact-levers/README.md.

usage: python3 drops.py ROWS.jsonl DROPS.log    the rows and the drop log of one `run.mjs --drops` run
"""
import bisect
import json
import sys

rows = [json.loads(line) for line in open(sys.argv[1])]
drops = sorted(int(line.split()[0]) / 1e6 for line in open(sys.argv[2]) if line.strip())
for r in rows:
    if "stamps" not in r:
        continue
    lo, hi = (r["stamps"][k] - r["monoToEpochMs"] for k in ("ask", "lastByte"))
    n = bisect.bisect_right(drops, hi) - bisect.bisect_left(drops, lo)
    print(f'{r["arm"]:8} {r["when"]:6} press {r["order"]}  wire {hi - lo:7.0f} ms  drops {n}')
