# The review's own reading of HOST-CEILING's rule, written without read.py; rows{i}.jsonl are the JSON lines of each run's job log.
import json, sys, statistics as st
runs = {}
for i in range(1,5):
    runs[i] = [json.loads(l) for l in open(f"rows{i}.jsonl")]
def loss(r):
    if r["test"]=="udp_down": return 1-r["datagrams_unique"]/r["host_sent_datagrams"]
    return 1-r["datagrams_unique"]/r["client_sent_datagrams"]
def rate(r):
    return (r["client_received"] if r["test"]=="udp_down" else r["host_received"])["mbps_mean"]
ceil={"udp_down":[], "udp_up":[]}
for i,rows in runs.items():
    print(f"run {i}")
    for d in ("udp_down","udp_up"):
        rs=[r for r in rows if r["test"]==d]
        c=max(rate(r) for r in rs); ceil[d].append(c)
        ok=[o for o in sorted({r["mbps_offered"] for r in rs}) if all(loss(r)<=0.01 for r in rs if r["mbps_offered"]==o)]
        print(f"  {d} ceiling {c:.2f} highest<=1%both {max(ok) if ok else None}")
        for r in sorted(rs,key=lambda r:(r["mbps_offered"],r["round"])):
            print(f"    r{r['round']} off {r['mbps_offered']:6} recv {rate(r):6.2f} loss {100*loss(r):6.2f}% hostErr {r['host_udp_errors']} cliErr {r['client_udp_errors']['RcvbufErrors']} hcpu {r['host_cpu_busy_pct']} ccpu {r['client_cpu_busy_pct']} fail {r.get('host_send_failed',r.get('client_send_failed'))}")
    e=[r for r in rows if r["test"]=="echo"]
    for r in e: print(f"  echo r{r['round']} {r['probes']} {r['echoed']} min {r['rtt_ms_min']} med {r['rtt_ms_median']} p95 {r['rtt_ms_p95']}")
for d in ceil: print(d, "median", st.median(ceil[d]), "min", min(ceil[d]), "max", max(ceil[d]))
for d,k in (("tcp_down","client_received"),("tcp_up","host_received")):
    v=[r[k]["mbps_steady_median"] for rows in runs.values() for r in rows if r["test"]==d]
    print(d, sorted(v), "median", st.median(v))
