"""ios-paint-steps.sh's rows against probe.md §Protocol 4's bound, a line a round: steps_table.py held.jsonl server.log"""
import json
import re
import sys
from datetime import datetime

rows_path, log_path = sys.argv[1:]
asks = []
for line in open(log_path, errors="replace"):
    line = re.sub(r"\x1b\[[0-9;]*m", "", line)
    if "ask written" in line:
        asks.append(datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp() * 1000)

rows = [json.loads(l) for l in open(rows_path) if l.strip()]
for r in sorted(rows, key=lambda r: (r.get("browser", ""), r.get("arm", ""), r.get("order", 0))):
    head = f'{r.get("browser", "?"):6} {r.get("arm", "?"):13} order {r.get("order", "?"):>2}'
    if "error" in r:
        print(f"{head}: VOID {r['error'][:200]}")
        continue
    w = r["page"]
    t0 = r.get("restepAt") or r["firstStepAt"]
    steps = [s for s in w["steps"] if s["at"] >= t0]
    painted = sum(any(x["at"] >= t0 and x["number"] == s["number"].split(" · ")[0] for x in w["log"]) for s in steps)
    view = [b["got"] for b in w["beats"] if b["who"].startswith("view-worker") and "call" not in b and b["got"] >= t0]
    edges = [t0, *view, r["closedAt"]]
    silence = max(b - a for a, b in zip(edges, edges[1:]))
    lost = any("context was lost" in x["status"] for x in w["log"])
    written = sum(r["openedAt"] <= a <= r["closedAt"] for a in asks)
    received = re.search(r"received (\d+)", r["status"])
    last = "never" if r["paintedAt"] is None else f"{(r['paintedAt'] - r['lastStepAt']) / 1000:.2f} s after the last step"
    print(f"{head}: loss shown {'yes' if lost else 'no'}; steps painted {painted}/{len(steps)}; view worker's longest silence "
          f"{silence / 1000:.2f} s; last frame {last}; "
          f"asks written {written}; received {received[1] if received else '?'}")
