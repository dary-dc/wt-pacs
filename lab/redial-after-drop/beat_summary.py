"""held_asks.py's rows with beat.js loaded, per round: each worker's longest silence from the first step, as the page
received its beats, and the slow calls each worker posted; for `after-restore`, the same from its second steps. docs/client/evidence/where-safari-holds-the-asks.md §8"""
import json
import sys
from collections import defaultdict
from pathlib import Path

s = lambda ms: f"{ms / 1000:.2f}"
for row in sorted(map(json.loads, (Path(sys.argv[1]) / "held.jsonl").read_text().splitlines()), key=lambda r: (r["arm"], r["order"])):
    head = f"{row['arm']} order {row['order']} {row.get('browser')} {row.get('version')}"
    beats = row.get("page", {}).get("beats")
    if not beats:
        print(f"{head}: {row.get('error', 'no beats')[:200]}")
        continue
    t0 = row["firstStepAt"]
    by = defaultdict(list)
    for b in beats:
        by[b["who"]].append(b)
    print(head)
    for who, bs in sorted(by.items()):
        got = [t0] + [b["got"] for b in bs if "call" not in b and b["got"] >= t0] + [row["closedAt"]]
        gap, at = max((b - a, a) for a, b in zip(got, got[1:]))
        lost = next((r["at"] for r in row["page"]["log"] if r["at"] >= t0 and "context was lost" in r["status"]), None)
        counts = [b for b in bs if "draws" in b]
        before = next((b["draws"] for b in reversed(counts) if lost and b["got"] <= lost), 0)
        drawn = next((b["got"] for b in counts if lost and b["got"] > lost and b["draws"] > before), None)
        print(f"  {who}: longest silence {s(gap)} s from {s(at - t0)}"
              + (f"; lost at {s(lost - t0)}, draws after it: {'yes, by ' + s(drawn - t0) if drawn else 'none'}" if lost and who.startswith("view") else ""))
        if "restepAt" in row:
            again = [row["restepAt"]] + [b["got"] for b in bs if "call" not in b and b["got"] >= row["restepAt"]] + [row["closedAt"]]
            gap, at = max((b - a, a) for a, b in zip(again, again[1:]))
            print(f"    after the restore: steps again from {s(row['restepAt'] - t0)}, longest silence {s(gap)} s from {s(at - t0)}")
        slow = [b for b in bs if "call" in b and b["from"] + b["ms"] >= t0]
        for b in sorted(slow, key=lambda b: -b["ms"])[:12]:
            print(f"    {b['call']} {b['ms']} ms from {s(b['from'] - t0)}")
