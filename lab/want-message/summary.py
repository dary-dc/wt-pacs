"""Each link and cell, each arm: waits, messages and bytes up during the gestures, bytes written for each byte taken.

    python3 lab/want-message/summary.py ROWS.jsonl [--all]   # --all keeps the relay's VOID rows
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
    wait = steps[-1] if r["cell"] in ("JUMP", "SCROLL-JUMP") else sum(steps)
    # x over the distinct frames written: frames still on their way when the downloader was read count as needed.
    return {"wait": wait, "last": steps[-1], "slowest": max(steps), "over 3 s": sum(s > 3000 for s in steps),
            "messages": up["messages"], "bytes up": up["bytes"],
            "x": written / (written - twice), "x taken": written / taken}


rows = [json.loads(line) for line in open(sys.argv[1])]
cells = defaultdict(lambda: defaultdict(list))
bad = defaultdict(int)
for r in rows:
    # A tally of fewer bytes than the downloader took is another session's.
    if r.get("error") or (r.get("void") and "--all" not in sys.argv) or not r.get("written") or len(r["written"]) > 1 \
            or r["written"][0]["bytes"] < r["telemetry"]["arrivals"]["bytes"]:
        bad[(r["link"], r["cell"], r["arm"])] += 1
        continue
    cells[(r["link"], r["cell"])][r["arm"]].append(measures(r))

print("wait: JUMP and SCROLL-JUMP the jump, RETURN and SCROLL the sum of their steps; last: the last step (RETURN's turn back); in ms; medians")
print(f"{'link':6} {'cell':11} {'arm':3} {'n':>2} {'wait':>7} {'last':>5} {'slowest':>7} {'>3 s':>4} {'msgs up':>7} {'B up':>6} {'x':>6} {'x taken':>7}")
for (link, cell), arms in sorted(cells.items()):
    for arm, ms in sorted(arms.items()):
        m = {k: median([v[k] for v in ms]) for k in ms[0]}
        print(f"{link:6} {cell:11} {arm:3} {len(ms):>2} {m['wait']:>7.0f} {m['last']:>5.0f} {m['slowest']:>7.0f} {m['over 3 s']:>4.0f} {m['messages']:>7.0f} "
              f"{m['bytes up']:>6.0f} {m['x']:>6.3f} {m['x taken']:>7.3f}  x range {min(v['x'] for v in ms):.3f}-{max(v['x'] for v in ms):.3f}")
    wait = {k: median([v["wait"] for v in ms]) for k, ms in arms.items()}
    for num, den in (("C", "A"), ("A+", "A"), ("C+", "A+"), ("C+", "C"), ("L", "A4"), ("F2", "F4"), ("F1", "F4"), ("F1", "F2")):
        if num in wait and den in wait:
            print(f"{'':14} {num}/{den} wait {wait[num] / wait[den]:.3f}")
for k, n in sorted(bad.items()):
    print("left out (error, VOID or no tally):", *k, n)
