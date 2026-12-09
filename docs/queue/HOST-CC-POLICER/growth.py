#!/usr/bin/env python3
"""Per arm, over the fills (>1000 packets) of one stats job: bytes sent by 1, 2 and 3 s after the session's first row, the peak
cwnd, and the peak RTT over min RTT; how fast each controller opens on this path.   growth.py FILES_DIR"""
import json, pathlib, statistics as st, sys

per = {}
for d in sorted(pathlib.Path(sys.argv[1]).glob("slot-*")):
    arm = d.name.split("-", 2)[2]
    rows = {}
    for line in (d / "server.jsonl").read_text().splitlines():
        r = json.loads(line)
        rows.setdefault(r["session_id"], []).append(r)
    for rs in rows.values():
        rs.sort(key=lambda r: r["t_ms"])
        if rs[-1]["sent_packets"] <= 1000:
            continue
        t0 = rs[0]["t_ms"]
        by = [max([r["sent_bytes"] for r in rs if r["t_ms"] - t0 <= s * 1000] or [0]) for s in (1, 2, 3)]
        per.setdefault(arm, []).append((*by, max(r["cwnd"] for r in rs), max(r["rtt_us"] / r["min_rtt_us"] for r in rs),
                                        rs[-1]["sent_bytes"], rs[1]["t_ms"] - t0 if len(rs) > 1 else 0))
for arm, v in per.items():
    m = lambda i: st.median(x[i] for x in v)
    print(f"{arm}: {len(v)} fills; sent by 1 s {m(0) / 1e6:.2f} MB, 2 s {m(1) / 1e6:.2f}, 3 s {m(2) / 1e6:.2f}; total {m(5) / 1e6:.2f} MB; "
          f"peak cwnd {m(3) / 1e6:.2f} MB; peak RTT/min RTT {m(4):.2f}; row interval {m(6)} ms")
