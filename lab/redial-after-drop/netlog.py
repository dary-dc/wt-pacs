"""Each dial in one round's Chrome net-log, on the host's clock from the restore: its events, runs of packets collapsed.
Usage: netlog.py RUN ORDER. docs/transport/evidence/redial-after-a-drop.md §4"""
import json
import sys
from collections import defaultdict
from pathlib import Path

KINDS = ("QUIC", "UDP", "CERT", "WEB_TRANSPORT", "HTTP3", "SSL")
NOISY = ("PACKET_SENT", "PACKET_RECEIVED", "FRAME_RECEIVED", "FRAME_SENT", "BYTES_SENT", "BYTES_RECEIVED", "HEADER_RECEIVED")

run, order = Path(sys.argv[1]), int(sys.argv[2])
row = next(r for r in map(json.loads, (run / "rows.jsonl").read_text().splitlines()) if r["order"] == order)
text = (run / f"netlog-{order}.json").read_text()
log = json.loads(text if text.rstrip().endswith("}") else text.rstrip().rstrip(",") + "]}")
c = log["constants"]
types = {v: k for k, v in c["logEventTypes"].items()}
sources = {v: k for k, v in c["logSourceType"].items()}
phases = {v: k for k, v in c["logEventPhase"].items()}
offset = int(c["timeTickOffset"])
restored = row["restoredAt"]
print(f"order {order} {row['browser']} {row['cut']}: cut R{(row['cutAt'] - restored) / 1000:+.2f}s")

by_source = defaultdict(list)
for e in log["events"]:
    kind = sources.get(e["source"]["type"], "?")
    if kind.startswith(KINDS):
        by_source[(e["source"]["id"], kind)].append(e)
for (sid, kind), events in sorted(by_source.items(), key=lambda kv: int(kv[1][0]["time"])):
    print(f"source {sid} {kind}")
    run_name, run_n, run_from = None, 0, 0.0
    for e in events + [None]:
        name = e and types.get(e["type"], str(e["type"]))
        at = e and (int(e["time"]) + offset - restored) / 1000
        if run_name and name != run_name:
            print(f"  R{run_from:+.3f}s {run_name} x{run_n}" + (f" to R{last:+.3f}s" if run_n > 1 else ""))
            run_name = None
        if e is None:
            break
        if name.endswith(NOISY):
            if run_name != name:
                run_name, run_n, run_from = name, 0, at
            run_n, last = run_n + 1, at
            continue
        params = json.dumps(e.get("params", {}))[:300]
        print(f"  R{at:+.3f}s {name} {phases.get(e['phase'], '')} {params if params != '{}' else ''}")
