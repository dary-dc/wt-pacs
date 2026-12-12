"""SLOW-LOAD-CAUSE: the two crawling sessions of HOST-OUTAGE-LONG run 2 against every other session the host's
server rows hold. Run from the repository root of claude/work-ledger, with lab-host/results extracted to $1:
python3 -I docs/queue/SLOW-LOAD-CAUSE/read.py <dir holding results/>"""
import collections, glob, json, statistics as st, sys

def sessions(paths):
    s = collections.defaultdict(dict)
    for f in paths:
        for line in open(f):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if "session_id" in r and "cwnd" in r:
                s[r["session_id"]][r["unix_ms"]] = r
    return {k: [d[t] for t in sorted(d)] for k, d in s.items()}

def windows(rs, step_ms=60_000):
    prev = rs[0]
    for r in rs[1:]:
        if r["t_ms"] - prev["t_ms"] >= step_ms or r is rs[-1]:
            w = [x for x in rs if prev["t_ms"] < x["t_ms"] <= r["t_ms"]]
            dp, dl = r["sent_packets"] - prev["sent_packets"], r["lost_packets"] - prev["lost_packets"]
            dt = (r["t_ms"] - prev["t_ms"]) / 1000
            yield (prev["t_ms"] // 1000, r["t_ms"] // 1000, (r["sent_bytes"] - prev["sent_bytes"]) / dt / 1000,
                   dl, dp, r["congestion_events"] - prev["congestion_events"], min(x["cwnd"] for x in w),
                   max(x["cwnd"] for x in w), min(x["rtt_us"] for x in w) // 1000, max(x["rtt_us"] for x in w) // 1000)
            prev = r

root = sys.argv[1]
hol = sessions(glob.glob(root + "/results/20261211-05*-hol-c*/files/**/server.jsonl", recursive=True))
for sid in (279, 334):
    rs = hol[sid]
    first, last = rs[0], rs[-1]
    print(f"session {sid}: first row {first['unix_ms']} (t_ms {first['t_ms']}), last {last['unix_ms']} closed={last['closed']}")
    print(f"  first row: cwnd {first['cwnd']} B, lost {first['lost_packets']} of {first['sent_packets']} packets")
    print(f"  total: {last['sent_bytes']} B in {last['t_ms']/1000:.1f} s, lost {last['lost_packets']} of {last['sent_packets']}"
          f" ({100*last['lost_packets']/last['sent_packets']:.1f} %), congestion events {last['congestion_events']}"
          f" ({100*last['congestion_events']/last['sent_packets']:.1f} % of packets), median cwnd {st.median(r['cwnd'] for r in rs):.0f} B,"
          f" black holes {last['black_holes_detected']}, mtu {last['current_mtu']}")
    for w in windows(rs):
        print("  {:4d}-{:4d} s  {:5.1f} kB/s  lost {}/{}  events {}  cwnd {}-{} B  rtt {}-{} ms".format(*w))

others = [rs for sid, rs in hol.items() if sid not in (279, 334)]
full = [rs for rs in others if rs[-1]["sent_bytes"] > 30e6]
print(f"other sessions of jobs c1-c6 that sent over 30 MB: {len(full)}; their median cwnd's median "
      f"{st.median(st.median(r['cwnd'] for r in rs) for rs in full):.0f} B, loss "
      f"{min(rs[-1]['lost_packets']/rs[-1]['sent_packets'] for rs in full)*100:.1f}-"
      f"{max(rs[-1]['lost_packets']/rs[-1]['sent_packets'] for rs in full)*100:.1f} %, rtt min "
      f"{min(rs[0]['min_rtt_us'] for rs in full)//1000}-{max(rs[0]['min_rtt_us'] for rs in full)//1000} ms")

print("every host job with server rows: sessions that sent, and those with median cwnd < 30 kB over > 30 s")
for job in sorted(glob.glob(root + "/results/*/")):
    s = sessions(glob.glob(job + "**/server.jsonl", recursive=True))
    n, crawl = 0, []
    for sid, rs in s.items():
        act = [r for i, r in enumerate(rs) if i and r["sent_bytes"] > rs[i - 1]["sent_bytes"]]
        if len(act) < 5:
            continue
        n += 1
        span = (act[-1]["t_ms"] - act[0]["t_ms"]) / 1000
        if st.median(r["cwnd"] for r in act) < 30_000 and span > 30:
            crawl.append(sid)
    if s:
        print(f"  {job.split('/')[-2]}: {n} sessions, crawling {crawl}")
