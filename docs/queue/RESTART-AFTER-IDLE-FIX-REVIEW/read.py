#!/usr/bin/env python3
"""The review's own reader of the restart after idle, written without read.py: per tree, arm and loss on r40, the restart
found as the longest silence in the 3 s before the gesture (the gesture placed on the relay's clock from the row's pageAt
and gesturesAt), the overflow drops in 400 ms and 2 s from it, packets queued in the 400 ms, and the stop (steps[-1]).

  python3 read.py ROWS_DIR   (ROWS_DIR holds m-par.jsonl, m-fix.jsonl and raw/ as run.sh writes them)
"""
import gzip, json, os, sys, statistics as st
R = sys.argv[1]
out = {}
for v in ("m-par", "m-fix"):
    for line in open(f"{R}/{v}.jsonl"):
        r = json.loads(line)
        loss = "3" if "--loss 3" in (r["loss"] or "") else "0"
        d = f"{R}/raw/{r['cell']}-{r['link']}-{loss}-{r['round']}-{r['arm']}-{v}"
        if r["link"] != "r40" or not os.path.exists(d + "/queue.log.gz"):
            continue
        q = [tuple(map(int, l.split()[:2])) for l in gzip.open(d + "/queue.log.gz", "rt")]
        drops = [int(l.split()[0]) for l in open(d + "/drops.log") if l.strip()]
        # expected gesture on the relay clock: first queue entry + (gesturesAt - pageAt)
        exp = q[0][0] + (r["gesturesAt"] - r["pageAt"]) * 1_000_000
        # restart: first enqueue after the longest silence within 3 s before exp + 1 s
        gaps = [(q[i][0] - q[i-1][0], i) for i in range(1, len(q)) if exp - 3e9 < q[i][0] < exp + 1e9]
        g, i = max(gaps)
        t0 = q[i][0]
        ov = sum(t0 <= x < t0 + 4e8 for x in drops); ov2 = sum(t0 <= x < t0 + 2e9 for x in drops)
        n400 = sum(t0 <= t < t0 + 4e8 for t, _ in q)
        peak = max(b for t, b in q if t0 <= t < t0 + 4e8)
        stop = r["steps"][-1] if r.get("steps") and not r.get("stepError") and not r.get("error") else None
        out.setdefault((v, r["arm"], loss), []).append(dict(k=r["round"], gap=g/1e9, off=(t0-exp)/1e6, ov=ov, ov2=ov2, n=n400, peak=peak, stop=stop))
for key in sorted(out):
    xs = out[key]; stops = [x["stop"] for x in xs if x["stop"]]
    print(*key, len(xs), "ov400", sum(x["ov"] > 0 for x in xs), "drop2s", sum(x["ov2"] > 0 for x in xs),
          "late", sum(s > 1590 for s in stops), "p50", round(st.median(stops)), "gap min", round(min(x["gap"] for x in xs), 2),
          "off ms", round(min(x["off"] for x in xs)), round(max(x["off"] for x in xs)))
slow = [(k, x) for k, xs in out.items() for x in xs if k[0] == "m-fix" and x["stop"] and x["stop"] > 2000]
print("fix stops >2000:", len(slow), sorted((x["n"], x["stop"], k[1], k[2], x["k"]) for k, x in slow))
fast = [x["n"] for k, xs in out.items() for x in xs if k[0] == "m-par"]
print("par n400 range", min(fast), max(fast), "fix n400 range", min(x["n"] for k, xs in out.items() for x in xs if k[0]=="m-fix"))
