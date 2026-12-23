"""held_asks.py's rows read per arm: each step's paint, the probe's longest gap, the first error, the asks the server wrote.
docs/client/evidence/where-safari-holds-the-asks.md §3"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

run = Path(sys.argv[1])
ansi = re.compile(r"\x1b\[[0-9;]*m")
asks = []
for line in (run / "server.log").read_text(errors="replace").splitlines():
    line = ansi.sub("", line)
    if "ask written" in line:
        asks.append(datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp() * 1000)

s = lambda ms: f"{ms / 1000:.2f}"
for row in sorted(map(json.loads, (run / "held.jsonl").read_text().splitlines()), key=lambda r: (r["arm"], r["order"])):
    head = f"{row['arm']} order {row['order']} {row.get('version')}"
    if "error" in row:
        print(f"{head}: VOID {row['error'][:200]}")
        continue
    page = row["page"]
    t0 = row.get("firstStepAt") or row["cutAt"]
    log = [r for r in page["log"] if r["at"] >= t0]
    paints = []
    for st in page["steps"]:
        want = st["number"].split(" · ")[0]
        at = next((r["at"] for r in log if r["number"] == want), None)
        paints.append("-" if at is None else s(at - t0))
    status = lambda r: r.get("status") or r.get("error") or ""
    errors = [(r["at"], status(r).split("error: ", 1)[1][:70]) for r in log if "error: " in status(r)]
    probe = [t for t in page.get("probe", []) if t >= t0]
    edges = [t0, *probe, row["closedAt"]]
    gap = max(((b - a), a) for a, b in zip(edges, edges[1:]))
    written = [s(t - t0) for t in asks if t0 <= t <= row["closedAt"]]
    received = re.search(r"received (\d+)", row["status"])
    print(f"{head}: steps painted at {paints}; probe {len(probe)} answers, longest gap {s(gap[0])} s from {s(gap[1] - t0)}; "
          f"first error {s(errors[0][0] - t0) + ' ' + errors[0][1] if errors else 'none'}; "
          f"asks written {written[:12]}; received {received.group(1) if received else '?'}")
