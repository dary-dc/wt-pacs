"""Each slow session read against relay.log, server.out and cpu.log: the W/S/R outcome and P3's sample gaps."""
import datetime, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slow_sessions as ss

host = sys.argv[1]
relay = []
for line in open(f"{host}/relay.log"):
    t, _, sid, *rest = line.split(" ", 3)
    relay.append((float(t), int(sid), line.split(" ", 3)[3].strip()))
opens = [(t, sid) for t, sid, m in relay if m.startswith("opened")]
written = []
for line in open(f"{host}/server.out"):
    m = re.match(r"(\S+)Z DEBUG .*ask written frame=(\d+)", line)
    if m:
        written.append((datetime.datetime.fromisoformat(m[1]).replace(tzinfo=datetime.timezone.utc).timestamp(), int(m[2])))
cpu = []
for line in open(f"{host}/cpu.log"):
    p = line.split()
    if len(p) > 2 and p[1] == "total":
        srv = re.search(r"([0-9.]+) series-server", line)
        cpu.append((int(p[0]), float(p[2].rstrip(";")), float(srv[1]) if srv else None))

for sid, s in ss.sessions(f"{host}/path.jsonl", 0).items():
    w = ss.slowest(s)
    if not w:
        continue
    dt, rate, i, j = w
    a, b = i["unix_ms"] / 1000, j["unix_ms"] / 1000
    start = (s[0]["unix_ms"] - s[0]["t_ms"]) / 1000
    rs = min(opens, key=lambda o: abs(o[0] - start))[1]
    ev = [(t, m) for t, x, m in relay if x == rs and a - 1 <= t <= b + 0.5]
    asks = [(t, int(re.search(r'"frame":(\d+)', m)[1])) for t, x, m in relay if x == rs and "request_frame" in m and t <= b]
    lag = []
    for t, f in asks:
        wt = next((u for u, g in written if g == f and t - 0.05 <= u <= t + 10), None)
        if a - 3 <= t <= b:
            lag.append((f, round(wt - t, 2) if wt else None))
    inside = [y["t_ms"] - x["t_ms"] for x, y in zip(s, s[1:]) if i["t_ms"] <= x["t_ms"] < j["t_ms"]]
    outside = sorted(y["t_ms"] - x["t_ms"] for x, y in zip(s, s[1:]) if not (i["t_ms"] <= x["t_ms"] < j["t_ms"]))
    cw = max(x["cwnd"] / (x["rtt_us"] / 1e6) for x in s if i["t_ms"] <= x["t_ms"] <= j["t_ms"]) / 1e6
    c = [(t, tot, srv) for t, tot, srv in cpu if a - 3 <= t <= b + 3]
    print(f"path {sid} = relay {rs}: {rate / 1e6:.2f} MB/s for {dt / 1000:.1f} s [{a:.3f}, {b:.3f}]; max cwnd/rtt {cw:.1f} MB/s;"
          f" gaps inside {inside}, outside median {outside[len(outside) // 2] if outside else None}; asks in or 3 s before (frame, written after s) {lag};"
          f" cpu {c}")
    for t, m in ev:
        print(f"   {t:.3f} {m[:70]}")
