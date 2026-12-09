#!/usr/bin/env python3
"""The server's path rows of one arms job, per arm: sessions, packets sent and lost, congestion events, min RTT.   paths.py FILES_DIR"""
import json, pathlib, statistics as st, sys

per = {}
for d in sorted(pathlib.Path(sys.argv[1]).glob("slot-*")):
    arm = d.name.split("-", 2)[2]
    sessions = {}
    for line in (d / "server.jsonl").read_text().splitlines():
        r = json.loads(line)
        s = sessions.setdefault(r["session_id"], r)
        if r["sent_packets"] >= s["sent_packets"]:
            sessions[r["session_id"]] = r
    for s in sessions.values():
        if s["sent_packets"] > 1000:  # a fill, not a probe
            per.setdefault(arm, []).append(s)
for arm, ss in per.items():
    sent, lost = sum(s["sent_packets"] for s in ss), sum(s["lost_packets"] for s in ss)
    print(f"{arm}: {len(ss)} fills, {sent} packets sent, {lost} lost ({100 * lost / sent:.2f} %), "
          f"congestion events in {sum(s['congestion_events'] > 0 for s in ss)} fills, min RTT median {st.median(s['min_rtt_us'] for s in ss) / 1000:.0f} ms")
