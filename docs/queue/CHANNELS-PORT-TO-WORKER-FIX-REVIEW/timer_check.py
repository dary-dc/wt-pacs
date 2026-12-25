"""Per block of the channels visit, the worst lateness of the worker's own 5 ms timer, by load: is our worker itself slowed by the held main thread?"""
import json, statistics as st, sys
for path in sys.argv[1:]:
    r = json.load(open(path))
    n = r["plan"]["pings"]
    a = min((p for p in r["pings"][:n] if p[0] is not None), key=lambda p: p[2] - p[0])
    off = a[1] - (a[0] + a[2]) / 2
    sent = {}
    for b, s, t in r["sends"]:
        sent.setdefault(b, []).append(t + off)
    late = r["page"].get("late", [])
    worst = {"idle": [], "held": []}
    for b in r["plan"]["blocks"]:
        lo, hi = min(sent[b["block"]]), max(sent[b["block"]]) + r["plan"]["gapMs"]
        worst[b["load"]].append(max([l for t, l in late if lo <= t <= hi], default=0.0))
    print(path.split("/")[-1], f"timer lates >= 2 ms: {len(late)}")
    for load, xs in worst.items():
        print(f"  {load}: blocks {len(xs)}, worst lateness a block p50 {st.median(xs):.1f} ms, max {max(xs):.1f} ms, blocks with >= 20 ms: {sum(x >= 20 for x in xs)}")
