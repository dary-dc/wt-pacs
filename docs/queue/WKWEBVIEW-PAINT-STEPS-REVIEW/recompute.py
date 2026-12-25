"""Review's own reading of WKWEBVIEW-PAINT-STEPS rows: recompute.py RUNDIR"""
import gzip, json, random, re, sys
from datetime import datetime
d = sys.argv[1]
rows = [json.loads(l) for l in gzip.open(f"{d}/held.jsonl.gz", "rt") if l.strip()]
asks = []
for line in open(f"{d}/server.log", errors="replace"):
    line = re.sub(r"\x1b\[[0-9;]*m", "", line)
    m = re.search(r"ask written frame=(\d+)", line)
    if m:
        asks.append((datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp() * 1000, int(m[1])))
loads = [f"{r}:{a}" for r in ("I-app", "I-net", "safari") for a in ("500ms", "after-restore")]
want = []
for rnd in (1, 2, 3):
    c = loads[:]; random.Random(1224 + rnd).shuffle(c); want += [(x, rnd) for x in c]
by_order = {r["order"]: r for r in rows}
print("rows", len(rows), "orders", sorted(by_order))
for o, (load, rnd) in enumerate(want):
    r = by_order.get(o)
    if r is None or "error" in r:
        print(o, load, "MISSING/ERR", r and r.get("error")); continue
    ok = f'{r["browser"]}:{r["arm"]}' == load and r["round"] == rnd
    w = r["page"]; fs = r["firstStepAt"]; t0 = r.get("restepAt") or fs
    steps = [s for s in w["steps"] if s["at"] >= t0]
    lat, unshown = [], []
    for k, s in enumerate(steps):
        num = s["number"].split(" · ")[0]
        nxt = steps[k + 1]["at"] if k + 1 < len(steps) else r["closedAt"]
        hit = [x["at"] for x in w["log"] if x["at"] >= s["at"] and x["number"] == num]
        if hit and hit[0] <= nxt: lat.append(hit[0] - s["at"])
        else: unshown.append((num, (hit[0] - s["at"]) if hit else None))
    def gaps(field, start, who="view-worker"):
        b = sorted(x[field] for x in w["beats"] if x["who"].startswith(who) and "call" not in x and x[field] >= start)
        e = [start, *b, r["closedAt"]]
        return max(y - x for x, y in zip(e, e[1:])) / 1000
    others = max(gaps("got", fs, wk) for wk in ("decoder", "downloader"))
    lost = any("lost" in x["status"] for x in w["log"])
    slow = max([x["ms"] for x in w["beats"] if "call" in x and x["who"].startswith("view-worker")] or [0])
    na = [f for t, f in asks if r["openedAt"] - 5000 <= t <= r["closedAt"]]
    draws = [x["draws"] for x in w["beats"] if x["who"].startswith("view-worker") and "call" not in x]
    dsteps = max(draws) - max([x["draws"] for x in w["beats"] if x["who"].startswith("view-worker") and "call" not in x and x["got"] < t0] or [0])
    print(f'{o:2} {load:20} r{rnd} {"ok" if ok else "ORDER?"} steps {len(steps)} shown-in-slot {len(lat)}/7 '
          f'max {max(lat or [0])/1000:.2f}s unshown {unshown} | view silence got {gaps("got", t0):.2f} at {gaps("at", t0):.2f} '
          f'from-first {gaps("got", fs):.2f} | others {others:.2f} | lost {lost} | slow {slow} | '
          f'restep+{(t0-fs)/1000:.1f}s | last {(r["paintedAt"]-r["lastStepAt"])/1000 if r["paintedAt"] else None} | draws after t0 {dsteps} | asks(-5s) {len(na)} {sorted(set(na))}')
