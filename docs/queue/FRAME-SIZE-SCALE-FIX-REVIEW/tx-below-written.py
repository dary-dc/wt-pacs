#!/usr/bin/env python3
"""FRAME-SIZE-SCALE-FIX-REVIEW: visits whose UDP bytes sent read below the frame bytes written (no reset, no stop).

    git show origin/claude/frame-size-scale:lab/frame-size-scale/rows-1211.jsonl > rows.jsonl; python3 tx-below-written.py rows.jsonl
"""
import json, sys

R = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
kept = [r for r in R if not r.get("void") and not r.get("error")]
low = [r for r in kept if r["server"]["udp_tx_bytes"] < r["server"]["bytes"]]
for r in low:
    s = r["server"]
    print(f"{r['id'][:10]:10} {r['form']:4} {r['cell']} {r['label']:2} round {r['round']}  sent {s['udp_tx_bytes'] / 1e6:5.1f} MB"
          f"  written {s['bytes'] / 1e6:5.1f} MB  reset {s['reset_stream_tx']}  stop {s['stop_sending_rx']}  fill {r['fillMs'] / 1e3:5.1f} s")
print(f"{len(low)} of {len(kept)} kept visits")
