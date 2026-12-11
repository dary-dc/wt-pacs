#!/usr/bin/env python3
"""H2-ARM-RUN-REVIEW: SC1, SC3, SC4 (drop share, K3's goodput) and SC6 read from a job's files and its rows, by §8.1.1's text.
usage: setup_checks.py ROWS JOBDIR"""
import collections, json, re, sys
import numpy as np

rows, job = sys.argv[1], sys.argv[2]
blocks = [json.loads(l) for l in open(f"{job}/switch.jsonl")]
def block(t):
    return next((b for b in blocks if b["start"] <= t <= b["end"]), None)
# SC1: the access log's protocol and TLS version by peer, inside blocks
c = collections.Counter()
for l in open(f"{job}/access.log"):
    f = l.split()
    b = block(float(f[0]) * 1000)
    c[(b["profile"] if b else "outside", f[1], f[2], f[3])] += 1
print("SC1 access log (segment, peer, protocol, TLS):")
for k, v in sorted(c.items()):
    print("   ", k, v)
# SC3: the runner's TCP sockets' controller by block, and W's flag
cc = collections.defaultdict(collections.Counter)
for l in open(f"{job}/ss.jsonl"):
    e = json.loads(l)
    b = block(e["utc_ms"])
    for s in e["sockets"]:
        if s.get("peer") == "runner":
            cc[(b["profile"], b["block"], b["kind"]) if b else ("outside",)][s["cc"]] += 1
print("SC3 runner sockets' cc by block (samples):")
for b in blocks:
    k = (b["profile"], b["block"], b["kind"])
    print(f"    {k} {dict(cc.get(k, {}))} W {b['w']} available '{b['available']}'")
# SC4: netem's drop share per segment
for f in sorted(__import__("glob").glob(f"{job}/seg-*-qdisc.txt")):
    q = open(f).read()
    m = re.search(r"qdisc netem .*?\n\s*Sent \d+ bytes (\d+) pkt \(dropped (\d+)", q)
    lim = re.search(r"qdisc netem \S+ \S+ (.*)", q)[1]
    print(f"SC4 {f.split('/')[-1]}: netem '{lim.strip()}' dropped {int(m[2])} of {int(m[1]) + int(m[2])} = {100 * int(m[2]) / (int(m[1]) + int(m[2])):.2f} %")
# SC4 K3 goodput, SC6 settings
bytes_k3, k3 = None, collections.defaultdict(list)
for l in open(rows):
    if l.startswith("h3 settings "):
        s = json.loads(l[12:])
        bytes_k3 = s["bytes"]["dbts_b1"]
        print("SC6 h2Session", s["h2Session"]["initialWindow"], s["h2Session"]["recvWindow"], "tcpRmem", repr(s["tcpRmem"]), "rmemMax", s["rmemMax"])
    elif l.startswith("h3 {"):
        d = json.loads(l[3:])
        b = block(d["t0"])
        if d.get("cell") == "K3" and "void" not in d and b and block(d["t1"]) is b:
            k3[(b["kind"], d["arm"])].append(d["K3"]["ms"])
for (kind, arm), v in sorted(k3.items()):
    print(f"SC4 K3 {kind} {arm}: median {np.median(v):.0f} ms, {bytes_k3 * 8 / np.median(v) / 1000:.1f} Mbit/s (n {len(v)})")
for l in open(f"{job}/out.txt"):
    if l.startswith(("kernel ", "root qdisc", "S first flight", "W ")):
        print("   ", l.rstrip())
