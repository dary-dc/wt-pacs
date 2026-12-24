"""The rows read per browser and cut: the owed frame's paint from the restore, the failures shown, the owed ask on the server's clock.
docs/transport/evidence/redial-after-a-drop.md §3"""
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

run = Path(sys.argv[1])
ansi = re.compile(r"\x1b\[[0-9;]*m")
asks = []
for line in (run / "server.log").read_text(errors="replace").splitlines():
    line = ansi.sub("", line)
    if "ask written" in line:
        frame = int(re.search(r"frame=(\d+)", line).group(1))
        asks.append((datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp() * 1000, frame))

cells = defaultdict(list)
for row in map(json.loads, (run / "rows.jsonl").read_text().splitlines()):
    key = (row["browser"], row.get("arm", "current"), row["cut"])
    if "error" in row:
        cells[key].append(f"  order {row['order']}: VOID {row['error'][:200]}")
        continue
    cut, restored, page = row["cutAt"], row["restoredAt"], row["page"]
    painted = row["paintedAt"]
    shown = [r for r in page["log"] if r["at"] >= cut]
    errors = [f"{(r['at'] - cut) / 1000:.2f}s {r['error'][7:90]}" for r in shown if r["error"]]
    first_error = errors[0] if errors else "none"
    during = sum(1 for r in shown if r["at"] < restored and "…" not in r["number"])
    owed = int(row["owed"].split(" / ")[0]) - 1
    written = next((t for t, f in asks if f == owed and cut <= t <= row["closedAt"]), None)
    served = "never" if written is None else f"R{(written - restored) / 1000:+.2f}s"
    first = min((t for t, f in asks if restored <= t <= row["closedAt"]), default=None)
    ahead = "" if written is None or first is None else f", {(written - first) / 1000:.2f}s after the first ask written since the restore"
    wait = "NOT painted in 60 s" if painted is None else f"R{(painted - restored) / 1000:+.2f}s"
    cells[key].append(f"  order {row['order']} {row['version']}: owed {row['owed']} painted {wait}; steps {len(page['steps'])}, "
                      f"paints before the restore {during}; first error {first_error}; errors shown {len(errors)}; "
                      f"the owed ask written by the server {served}{ahead}")
for (browser, arm, cut), lines in sorted(cells.items()):
    print(f"{browser} {arm} {cut}")
    print("\n".join(lines))
