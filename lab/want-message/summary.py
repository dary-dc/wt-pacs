"""Each link and cell, each arm: waits, messages and bytes up during the gestures, bytes written for each byte taken.

    python3 lab/want-message/summary.py ROWS.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict


def median(v):
    return statistics.median(v) if v else float("nan")


def measures(r):
    steps = r["steps"]
    written = sum(w["bytes"] for w in r["written"])
    twice = sum(w["bytesTwice"] for w in r["written"])
    taken = r["telemetry"]["arrivals"]["bytes"]
    up = {k: r["telemetry"]["sent"][k] - r["before"]["sent"][k] for k in ("messages", "bytes")}
    wait = steps[-1] if r["cell"] == "JUMP" else sum(steps)
    # x over the distinct frames written: frames still on their way when the downloader was read count as needed.
    ahead = sum(w.get("aheadUnwritten") or 0 for w in r["written"])
    return {"wait": wait, "last": steps[-1], "slowest": max(steps), "over 3 s": sum(s > 3000 for s in steps),
            "messages": up["messages"], "bytes up": up["bytes"],
            "x": written / (written - twice), "x taken": written / taken,
            "first": r["fillMs"], "ahead MB": ahead / 1e6, "skipped": len(r.get("skipped") or []),
            "drops k": sum(b[2] for b in r.get("drops") or []) / 1e3}


rows = [json.loads(line) for line in open(sys.argv[1])]
cells = defaultdict(lambda: defaultdict(list))
bad, failed = defaultdict(int), defaultdict(int)
for r in rows:
    # A tally of fewer bytes than the downloader took is another session's.
    if r.get("error") or r.get("void") or not r.get("written") or len(r["written"]) > 1 \
            or r["written"][0]["bytes"] < r["telemetry"]["arrivals"]["bytes"]:
        bad[(r.get("fixture", "dbts_b1"), r["link"], r["cell"], r["arm"])] += 1
        failed[(r.get("fixture", "dbts_b1"), r["link"], r["cell"], r["arm"])] += bool(r.get("error"))
        continue
    cells[(r.get("fixture", "dbts_b1"), r["link"], r["cell"])][r["arm"]].append(measures(r))

print("wait: JUMP the jump, RETURN and SCROLL the sum of their steps; last: the last step (RETURN's turn back); in ms; medians")
print("drops k: the relay's server->client datagrams dropped, thousands a visit")
print("first: the opening's fill time; ahead MB: frames named to the reader ahead and never written; skipped: frames a want passed over as open")
print(f"{'fixture':9} {'link':6} {'cell':7} {'arm':4} {'n':>2} {'wait':>7} {'last':>5} {'slowest':>7} {'>3 s':>4} {'msgs up':>7} {'B up':>6} {'x':>6} {'x taken':>7} {'first':>6} {'ahead MB':>8} {'skipped':>7} {'drops k':>7}")
for (fixture, link, cell), arms in sorted(cells.items()):
    for arm, ms in sorted(arms.items()):
        m = {k: median([v[k] for v in ms]) for k in ms[0]}
        print(f"{fixture:9} {link:6} {cell:7} {arm:4} {len(ms):>2} {m['wait']:>7.0f} {m['last']:>5.0f} {m['slowest']:>7.0f} {m['over 3 s']:>4.0f} {m['messages']:>7.0f} "
              f"{m['bytes up']:>6.0f} {m['x']:>6.3f} {m['x taken']:>7.3f} {m['first']:>6.0f} {m['ahead MB']:>8.2f} {m['skipped']:>7.0f} {m['drops k']:>7.1f}"
              f"  x {min(v['x'] for v in ms):.3f}-{max(v['x'] for v in ms):.3f} wait {min(v['wait'] for v in ms):.0f}-{max(v['wait'] for v in ms):.0f}")
    med = {k: {q: median([v[q] for v in ms]) for q in ("wait", "slowest")} for k, ms in arms.items()}
    for num, den in (("C", "A"), ("A+", "A"), ("C+", "A+"), ("C+", "C"), ("I", "A*"), ("I", "A"), ("I", "A*+"), ("A*", "A")):
        if num in med and den in med:
            print(f"{'':10} {num}/{den} wait {med[num]['wait'] / med[den]['wait']:.3f} slowest {med[num]['slowest'] / med[den]['slowest']:.3f}")
    if "I" in arms and "A*" in arms:
        m = {k: {q: median([v[q] for v in ms]) for q in ms[0]} for k, ms in arms.items()}
        others = [k for k in m if k != "I"]
        best = min(others, key=lambda k: m[k]["slowest"])
        refuted = [why for why, hit in (
            ("x over 1.05", m["I"]["x"] > 1.05),
            (f"slowest over {best}'s by 10 %", m["I"]["slowest"] > 1.1 * m[best]["slowest"]),
            (f"a step over 3 s where {best} has none", m["I"]["over 3 s"] > 0 and m[best]["over 3 s"] == 0),
            ("the sum over A*'s by 10 %", m["I"]["wait"] > 1.1 * m["A*"]["wait"]),
            ("messages up over A's", cell == "RETURN" and "A" in m and m["I"]["messages"] > m["A"]["messages"]),
            ("a visit failed", failed[(fixture, link, cell, "I")] > 0),
        ) if hit]
        print(f"{'':10} I: {'refuted: ' + '; '.join(refuted) if refuted else 'not refuted'}")
for k, n in sorted((k, n) for k, n in bad.items() if n):
    print("left out (error, VOID or no tally):", *k, n)
