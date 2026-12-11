#!/usr/bin/env python3
"""FRAME-SIZE-SCALE-FIX, M1: per DBT LOSS cell, bytes on the wire against frame bytes written, and lost, P and AB.

    git show origin/claude/frame-size-scale:lab/frame-size-scale/rows-1211.jsonl > rows.jsonl; python3 loss-bytes.py rows.jsonl
"""
import json, statistics as st, sys

R = [json.loads(l) for l in open(sys.argv[1])]
for fx in ("dbts_b1-q8-g8", "dbts_b_max-q8-g8"):
    for cell in ("J1", "J3"):
        for arm in ("P", "AB"):
            v = [r["server"] for r in R if (r["id"], r["form"], r["cell"], r["label"]) == (fx, "LOSS", cell, arm)
                 and not r.get("error") and not r.get("void")]
            m = lambda k: st.median(s[k] for s in v) / 1e6
            print(f"{fx[:10]:10} {cell} {arm:2} n {len(v)}  sent {m('udp_tx_bytes'):5.1f} MB  written {m('bytes'):5.1f} MB"
                  f"  lost {m('lost_bytes'):5.1f} MB  sent/written {st.median(s['udp_tx_bytes'] / s['bytes'] for s in v):.2f}"
                  f"  lost/sent {st.median(s['lost_bytes'] / s['udp_tx_bytes'] for s in v):.2f}")
