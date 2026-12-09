#!/usr/bin/env python3
"""HOST-CEILING's rule (its status file, §Protocol) applied to the runs' rows: read.py run*.txt"""
import json, statistics, sys

def loss(r, down):
    sent = r["host_sent_datagrams"] if down else r["client_sent_datagrams"]
    return 1 - r["datagrams_unique"] / sent if sent else None

def bound(r, down):
    rx_err, rx_cpu = ("client_udp_errors", "client_cpu_busy_pct") if down else ("host_udp_errors", "host_cpu_busy_pct")
    tx_err, tx_cpu = ("host_udp_errors", "host_cpu_busy_pct") if down else ("client_udp_errors", "client_cpu_busy_pct")
    why = []
    if r[rx_err]["RcvbufErrors"] or r[rx_cpu] > 80: why.append("receiver")
    if r[tx_err]["SndbufErrors"] or r[tx_cpu] > 80: why.append("sender")
    return "+".join(why) or "link"

ceil = {"down": [], "up": []}; tcp = {"down": [], "up": []}; carried = {"down": [], "up": []}
for path in sys.argv[1:]:
    lines = open(path).read().splitlines()
    region = lines[0]; rtt = [l for l in lines if l.startswith("tcp_connect")]
    rows = [json.loads(l) for l in lines if l.startswith("{")]
    print(f"== {path}: {region}; {rtt[0] if rtt else ''}")
    for e in (r for r in rows if r["test"] == "echo"):
        print(f"   echo r{e['round']}: {e['echoed']}/{e['probes']} echoed, rtt min {e['rtt_ms_min']} median {e['rtt_ms_median']} p95 {e['rtt_ms_p95']} ms")
    for d in ("down", "up"):
        ok_rates, best = {}, (0, None)
        for r in (r for r in rows if r["test"] == f"udp_{d}"):
            rx = r["client_received" if d == "down" else "host_received"]
            l = loss(r, d == "down")
            ok_rates.setdefault(r["mbps_offered"], []).append(l <= 0.01)
            if rx["mbps_mean"] and rx["mbps_mean"] > best[0]: best = (rx["mbps_mean"], r)
            print(f"   udp_{d} r{r['round']} {r['mbps_offered']:>5}: rx {rx['mbps_mean']} Mbit/s, loss {100*l:.1f} %, host cpu {r['host_cpu_busy_pct']} %, client cpu {r['client_cpu_busy_pct']} %, bound {bound(r, d == "down")}, host sndbuf {r['host_udp_errors']['SndbufErrors']}, client rcvbuf {r['client_udp_errors']['RcvbufErrors']}")
        c = max([k for k, v in ok_rates.items() if all(v)], default=None)
        ceil[d].append(best[0]); carried[d].append(c)
        print(f"   UDP {d}: ceiling {best[0]} Mbit/s (at offered {best[1]['mbps_offered']}, bound {bound(best[1], d == "down")}); highest carried at <=1 % loss both rounds: {c}")
        for r in (r for r in rows if r["test"] == f"tcp_{d}"):
            rx = r["client_received" if d == "down" else "host_received"]
            tcp[d].append(rx["mbps_steady_median"])
            print(f"   tcp_{d} r{r['round']}: steady median {rx['mbps_steady_median']} (min {rx['mbps_steady_min']}, max {rx['mbps_steady_max']}), mean {rx['mbps_mean']} Mbit/s, host cpu {r['host_cpu_busy_pct']} %")
print("== stated")
for d in ("down", "up"):
    print(f"UDP {d}: median {statistics.median(ceil[d])} Mbit/s, spread {min(ceil[d])}-{max(ceil[d])} over {len(ceil[d])} runs; carried at <=1 %: {carried[d]}")
    print(f"TCP {d}: median {statistics.median(tcp[d])} Mbit/s, spread {min(tcp[d])}-{max(tcp[d])} over {len(tcp[d])} tests")
