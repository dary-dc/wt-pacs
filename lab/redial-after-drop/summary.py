"""The rows read per browser and cut: the owed frame's paint from the restore, the failures shown, the server's sessions.
docs/transport/evidence/redial-after-a-drop.md §3"""
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

run = Path(sys.argv[1])
ansi = re.compile(r"\x1b\[[0-9;]*m")
sessions = []
for line in (run / "server.log").read_text(errors="replace").splitlines():
    line = ansi.sub("", line)
    if "session path" in line:
        sessions.append(datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp() * 1000)

cells = defaultdict(list)
for row in map(json.loads, (run / "rows.jsonl").read_text().splitlines()):
    key = (row["browser"], row["cut"])
    if "error" in row:
        cells[key].append(f"  order {row['order']}: VOID {row['error'][:200]}")
        continue
    cut, restored, page = row["cutAt"], row["restoredAt"], row["page"]
    painted = row["paintedAt"]
    shown = [r for r in page["log"] if r["at"] >= cut]
    errors = [f"{(r['at'] - cut) / 1000:.2f}s {r['error'][7:90]}" for r in shown if r["error"]]
    first_error = errors[0] if errors else "none"
    during = sum(1 for r in shown if r["at"] < restored and "…" not in r["number"])
    served = sum(1 for t in sessions if row["openedAt"] <= t <= row["closedAt"] + 2000)
    wait = "NOT painted in 60 s" if painted is None else f"R{(painted - restored) / 1000:+.2f}s"
    cells[key].append(f"  order {row['order']} {row['version']}: owed {row['owed']} painted {wait}; steps {len(page['steps'])}, "
                      f"paints before the restore {during}; first error {first_error}; errors shown {len(errors)}; "
                      f"server sessions ended in the round {served}")
for (browser, cut), lines in sorted(cells.items()):
    print(f"{browser} {cut}")
    print("\n".join(lines))
