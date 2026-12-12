#!/usr/bin/env python3
"""§8.1.1's SC1-SC4 and SC6 re-read from H2-ARM-EXT's job files and rows; usage: setup_checks.py DIR."""
import json, re, sys, statistics as st
DIR = sys.argv[1]
SEGS = [("c1", "C1", "burst1-40"), ("e2", "E2", "burst1-40"), ("d1", "D1", "policer-10"), ("d2", "D2", "policer-10"), ("c2", "C2", "burst1-40")]
for f, J, prof in SEGS:
    sw = [s for s in map(json.loads, open(f"{DIR}/job-{J}/switch.jsonl")) if s["profile"] == prof]
    lo, hi = sw[0]["start"], sw[-1]["end"]
    rows = [json.loads(l[3:]) for l in open(f"{DIR}/{f}.txt") if l.startswith("h3 {")]
    inb = [(r, next(s for s in sw if s["start"] <= r["t0"] and r["t1"] <= s["end"])) for r in rows if any(s["start"] <= r["t0"] and r["t1"] <= s["end"] for s in sw)]
    acc = [l.split() for l in open(f"{DIR}/job-{J}/access.log")]
    seg_acc = [a for a in acc if a[1] == "runner" and lo <= float(a[0]) * 1000 <= hi]
    protos = sorted({(a[2], a[3]) for a in seg_acc})
    ss = [json.loads(l) for l in open(f"{DIR}/job-{J}/ss.jsonl")]
    rtt = st.median(k["minrtt_ms"] for x in ss if lo <= x["utc_ms"] <= hi for k in x["sockets"] if k["peer"] == "runner")
    cc_bad = [(b["kind"], k["cc"]) for x in ss for b in sw if b["start"] <= x["utc_ms"] <= b["end"] for k in x["sockets"]
              if k["peer"] == "runner" and k["cc"] != b["kind"]]
    flags_ok = all(("bbr" in s["w"][0]) == (s["kind"] == "bbr") and "bbr" in s["available"] for s in sw)
    k0 = lambda arm: st.median(r["K0"]["connectMs"] for r, b in inb if r["cell"] == "K0" and r["arm"] == arm and "K0" in r)
    s_c, h_c = k0("S") / rtt, k0("H") / rtt
    q = open(f"{DIR}/job-{J}/seg-{0 if J != 'C1' or prof == 'burst1-40' else 1}-{prof}-qdisc.txt").read()
    sent, drop = map(int, re.search(r"netem.*?\n Sent \d+ bytes (\d+) pkt \(dropped (\d+)", q, re.S).groups())
    k1 = [r["K1"]["ms"] for r, b in inb if r["cell"] == "K1" and r["arm"] in ("S", "H", "HH", "W") and "K1" in r]
    good = 466786 * 8 / (min(k1) / 1000) / 1e6
    settings = next(json.loads(l[12:]) for l in open(f"{DIR}/{f}.txt") if l.startswith("h3 settings"))
    out = open(f"{DIR}/job-{J}/out.txt").read()
    wmem = int(re.search(r"tcp_wmem\s+\d+\s+\d+\s+(\d+)", out).group(1))
    nossth = re.search(r"tcp_no_ssthresh_metrics_save (\d)", out).group(1)
    print(f"{J} {prof}: rtt {rtt:.1f} ms")
    print(f"  SC1 runner requests in the segment: {protos}")
    print(f"  SC2 K0 connect S {s_c:.2f} RTT (0.5-1.5), H {h_c:.2f} RTT (1.5-2.5), H-S {h_c - s_c:.2f} RTT (0.5-1.5)")
    print(f"  SC3 H sockets off their block's controller: {len(cc_bad)}; W flag per block and bbr available: {flags_ok}")
    print(f"  SC4 netem dropped {drop} of {sent + drop} = {100 * drop / (sent + drop):.2f} %; fastest K1 goodput {good:.1f} Mbit/s")
    print(f"  SC6 initialWindow {settings['h2Session']['initialWindow']} recvWindow {settings['h2Session']['recvWindow']} tcp_wmem max {wmem} runner tcp_rmem {settings['tcpRmem'].split()[-1]} no_ssthresh_metrics_save {nossth}")
