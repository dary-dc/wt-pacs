"""Per cut round, sorted by the loss: the owed frame's paint from the restore (R) against the dial in flight at R, its
age, its packets after R, whether one was answered, and how it ended. Usage: crossing.py RUN
docs/transport/evidence/redial-after-a-drop.md §5"""
import gzip
import json
import sys
from pathlib import Path


def read(path):
    text = gzip.decompress(path.read_bytes()).decode() if path.suffix == ".gz" else path.read_text()
    return json.loads(text if text.rstrip().endswith("}") else text.rstrip().rstrip(",") + "]}")


run = Path(sys.argv[1])
lines = []
for row in map(json.loads, (run / "rows.jsonl").read_text().splitlines()):
    if row["cut"] == "none" or "error" in row or not list(run.glob(f"netlog-{row['order']}.json*")):
        continue
    log = read(next(run.glob(f"netlog-{row['order']}.json*")))
    c = log["constants"]
    types = {v: k for k, v in c["logEventTypes"].items()}
    at = lambda e: (int(e["time"]) + int(c["timeTickOffset"]) - row["restoredAt"]) / 1000
    by_dial = {}
    for e in log["events"]:
        if e["source"]["type"] == c["logSourceType"]["WEB_TRANSPORT_CLIENT"]:
            by_dial.setdefault(e["source"]["id"], []).append(e)
    crossing = None
    for events in by_dial.values():
        if at(events[0]) <= 0 < at(events[-1]) and not any(types.get(e["type"]) == "QUIC_SESSION_PACKET_RECEIVED" and at(e) < 0 for e in events):
            crossing = events
    paint = "never" if row.get("paintedAt") is None else f"{(row['paintedAt'] - row['restoredAt']) / 1000:.2f}"
    loss = (row["restoredAt"] - row["cutAt"]) / 1000
    if crossing is None:
        lines.append((loss, f"{loss:5.2f}  {paint:>5}  no dial in flight at R"))
        continue
    named = [(types.get(e["type"], "?"), e) for e in crossing]
    after = [f"{at(e):+.2f}" for n, e in named if n == "QUIC_SESSION_PACKET_SENT" and at(e) > 0]
    heard = next((at(e) for n, e in named if n == "QUIC_SESSION_PACKET_RECEIVED"), None)
    end = next((f"{at(e):+.2f} {e.get('params', {}).get('next_state', '')}" for n, e in named if n.endswith("WEBTRANSPORT_CLIENT_STATE_CHANGED")
                and e.get("params", {}).get("next_state") in ("FAILED", "CONNECTED")), "none")
    lines.append((loss, f"{loss:5.2f}  {paint:>5}  age {-at(crossing[0]):.2f}; sent after R {' '.join(after) or 'none'}; "
                        f"answered {'no' if heard is None else f'R{heard:+.3f}'}; ended {end}"))
print("loss_s paint_R_s  the dial in flight at the restore (times from R, s)")
for _, line in sorted(lines):
    print(line)
