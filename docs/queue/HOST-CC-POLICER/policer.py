#!/usr/bin/env python3
"""The policer reading per arm: each fill's first loss, and whether its RTT then sat within 20 % of min RTT (a policer) or above
it (a queue or shaper); the protocol's rule, written before rows.   policer.py FILES_DIR"""
import json, pathlib, sys

kinds = {}
for d in sorted(pathlib.Path(sys.argv[1]).glob("slot-*")):
    arm = d.name.split("-", 2)[2]
    rows = {}
    for line in (d / "server.jsonl").read_text().splitlines():
        r = json.loads(line)
        rows.setdefault(r["session_id"], []).append(r)
    for rs in rows.values():
        rs.sort(key=lambda r: r["unix_ms"])
        if rs[-1]["sent_packets"] <= 1000:
            continue
        k = kinds.setdefault(arm, {"fills": 0, "lossless": 0, "policer": 0, "queue": 0, "loss_pct": []})
        k["fills"] += 1
        k["loss_pct"].append(100 * rs[-1]["lost_packets"] / rs[-1]["sent_packets"])
        first = next((r for r in rs if r["lost_packets"] > 0), None)
        if first is None:
            k["lossless"] += 1
        else:
            k["policer" if first["rtt_us"] <= 1.2 * first["min_rtt_us"] else "queue"] += 1
for arm, k in kinds.items():
    lp = sorted(k["loss_pct"])
    print(f"{arm}: {k['fills']} fills; lossless {k['lossless']}, first loss at RTT within 20 % of min (policer) {k['policer']}, "
          f"above (queue) {k['queue']}; loss median {lp[len(lp) // 2]:.2f} %, max {lp[-1]:.2f} %")
