#!/usr/bin/env python3
"""FRAME-SIZE-SCALE-REVIEW: each arm's path at the first ask against at the session's end, from the rows alone.

    git show origin/claude/frame-size-scale:lab/frame-size-scale/rows-1211.jsonl > rows.jsonl; python3 path-end.py rows.jsonl
"""
import json, statistics as st, sys

med = st.median
R = [json.loads(l) for l in open(sys.argv[1])]
print(len(R), "visits;", sum(1 for r in R if r.get("void")), "void;", sum(1 for r in R if r.get("error")), "failed")
print("fixture    form arm  n  ask cwnd KB [range]  end cwnd KB [range]  end rtt ms  end cwnd/rtt Mbit/s  sent/(ask+fill) Mbit/s  congestion events  lost MB")
for fx in ("usb_cine-q8-g8", "dbts_b1-q8-g8", "dbts_b_max-q8-g8"):
    for form in ("LOSS", "LONG"):
        for arm in ("P", "AA", "AB"):
            v = [r["server"] for r in R if (r["id"], r["form"], r["label"]) == (fx, form, arm) and not r.get("error")]
            t = [r for r in R if (r["id"], r["form"], r["label"]) == (fx, form, arm) and not r.get("error")]
            ask = [s["askCwnd"] for s in v if "askCwnd" in s] or [float("nan")]
            end = [s["cwnd"] for s in v]
            rate = [r["server"]["udp_tx_bytes"] * 8 / ((r["issuedAt"] + r["fillMs"]) / 1e3) / 1e6 for r in t]
            print(f"{fx[:10]:10} {form:4} {arm:3} {len(v):2}  {med(ask)/1e3:6.0f} [{min(ask)/1e3:.0f}-{max(ask)/1e3:.0f}]"
                  f"  {med(end)/1e3:7.0f} [{min(end)/1e3:.0f}-{max(end)/1e3:.0f}]  {med(s['rtt_us'] for s in v)/1e3:5.0f}"
                  f"  {med(c * 8 / s['rtt_us'] for c, s in zip(end, v)):6.1f}  {med(rate):5.1f} [{min(rate):.1f}-{max(rate):.1f}]"
                  f"  {med(s['congestion_events'] for s in v):7.1f}  {med(s['lost_bytes'] for s in v)/1e6:5.2f}")
