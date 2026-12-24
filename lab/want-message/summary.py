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
    wait = {"JUMP": steps[-1], "RETURN": steps[-1], "SCROLL": sum(steps)}[r["cell"]]
    return {"wait": wait, "slowest": max(steps), "messages": up["messages"], "bytes up": up["bytes"],
            "x": written / taken, "twice": twice / taken}


rows = [json.loads(line) for line in open(sys.argv[1])]
cells = defaultdict(lambda: defaultdict(list))
bad = defaultdict(int)
for r in rows:
    # A tally of fewer bytes than the downloader took is another session's.
    if r.get("error") or r.get("void") or not r.get("written") or len(r["written"]) > 1 \
            or r["written"][0]["bytes"] < r["telemetry"]["arrivals"]["bytes"]:
        bad[(r["link"], r["cell"], r["arm"])] += 1
        continue
    cells[(r["link"], r["cell"])][r["arm"]].append(measures(r))

print("wait: JUMP the jump, RETURN the turn back, SCROLL the sum of its steps, in ms; medians over the visits")
print(f"{'link':6} {'cell':7} {'arm':3} {'n':>2} {'wait':>7} {'slowest':>7} {'msgs up':>7} {'B up':>6} {'x':>6} {'twice':>6}")
for (link, cell), arms in sorted(cells.items()):
    for arm, ms in sorted(arms.items()):
        m = {k: median([v[k] for v in ms]) for k in ms[0]}
        print(f"{link:6} {cell:7} {arm:3} {len(ms):>2} {m['wait']:>7.0f} {m['slowest']:>7.0f} {m['messages']:>7.0f} "
              f"{m['bytes up']:>6.0f} {m['x']:>6.3f} {m['twice']:>6.3f}  x range {min(v['x'] for v in ms):.3f}-{max(v['x'] for v in ms):.3f}")
    if {"A", "C"} <= arms.keys():
        a, c = (median([v["wait"] for v in arms[k]]) for k in "AC")
        print(f"{'':10} C/A wait {c / a:.3f}")
for k, n in sorted(bad.items()):
    print("left out (error, VOID or no tally):", *k, n)
